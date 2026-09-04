"""Local, consent-owned Qwen3 Base voice-clone provider.

Reference audio and prompt embeddings intentionally live below `.local/` and
are never serialized into job manifests.  Imports are deferred so that normal
test and render workflows do not require a multi-gigabyte model install.
"""
from __future__ import annotations

import hashlib
import os
import subprocess
from pathlib import Path
from typing import Any

from app.audio.base import TTSProvider, TTSResult


ROOT = Path(__file__).resolve().parents[2]
REFERENCE_WAV = ROOT / ".local/voice/alex_reference.wav"
REFERENCE_TEXT = ROOT / ".local/voice/alex_reference.txt"
PROMPT_PATH = ROOT / ".local/voice/alex_voice_prompt.pt"
MODEL_ID = "Qwen/Qwen3-TTS-12Hz-1.7B-Base"


class VoiceCloneBlocked(RuntimeError):
    code = "USER_VOICE_REFERENCE_REQUIRED"


def clone_config() -> dict[str, str | bool]:
    return {"provider": "qwen_clone", "model": MODEL_ID, "reference_wav": str(REFERENCE_WAV),
            "reference_transcript": str(REFERENCE_TEXT), "prompt": str(PROMPT_PATH), "x_vector_only_mode": False}


def _duration(path: Path) -> float:
    completed = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)], capture_output=True, text=True, check=True)
    return float(completed.stdout.strip())


class QwenCloneTTSProvider(TTSProvider):
    """ICL clone using exact owner-provided transcript; never CustomVoice."""
    def __init__(self, *, device: str | None = None):
        self.device = device
        self._model: Any | None = None
        self._prompt: Any | None = None

    @property
    def configured(self) -> bool:
        return REFERENCE_WAV.is_file() and REFERENCE_TEXT.is_file() and bool(REFERENCE_TEXT.read_text(encoding="utf-8").strip())

    def _load(self):
        if not self.configured:
            raise VoiceCloneBlocked("USER_VOICE_REFERENCE_REQUIRED: add .local/voice/alex_reference.wav and exact alex_reference.txt")
        try:
            import torch
            from qwen_tts import Qwen3TTSModel
        except ImportError as exc:
            raise RuntimeError("Qwen3-TTS is not installed; install the official qwen-tts package") from exc
        device = self.device or ("cuda" if torch.cuda.is_available() else "cpu")
        # fp32 is conservative on CPU and unsupported/older CUDA hardware.
        dtype = torch.bfloat16 if device == "cuda" and torch.cuda.is_bf16_supported() else torch.float16 if device == "cuda" else torch.float32
        self._model = Qwen3TTSModel.from_pretrained(MODEL_ID, device_map=device, dtype=dtype)
        transcript = REFERENCE_TEXT.read_text(encoding="utf-8").strip()
        if PROMPT_PATH.exists():
            self._prompt = torch.load(PROMPT_PATH, map_location="cpu", weights_only=False)
        else:
            self._prompt = self._model.create_voice_clone_prompt(ref_audio=str(REFERENCE_WAV), ref_text=transcript, x_vector_only_mode=False)
            PROMPT_PATH.parent.mkdir(parents=True, exist_ok=True)
            torch.save(self._prompt, PROMPT_PATH)
        return torch

    def synthesize(self, text: str, output: Path, *, seed: int) -> TTSResult:
        torch = self._load() if self._model is None else __import__("torch")
        try:
            import soundfile as sf
        except ImportError as exc:
            raise RuntimeError("soundfile is required for PCM WAV output") from exc
        torch.manual_seed(seed)
        transcript = REFERENCE_TEXT.read_text(encoding="utf-8").strip()
        try:
            wavs, sample_rate = self._model.generate_voice_clone(text=text, voice_clone_prompt=self._prompt, language="Russian", non_streaming_mode=True)
            mode = "icl"
        except Exception as exc:
            # A narrow fallback: only if the official ICL call itself fails.
            wavs, sample_rate = self._model.generate_voice_clone(text=text, ref_audio=str(REFERENCE_WAV), ref_text=transcript, x_vector_only_mode=True, language="Russian", non_streaming_mode=True)
            mode = "x_vector_only_fallback"
        samples = wavs[0]
        output.parent.mkdir(parents=True, exist_ok=True)
        sf.write(output, samples, sample_rate, subtype="PCM_16")
        return TTSResult(output, len(samples) / sample_rate, {"provider": "qwen_clone", "model": MODEL_ID, "mode": mode, "seed": seed, "reference_transcript_sha256": hashlib.sha256(transcript.encode()).hexdigest()})
