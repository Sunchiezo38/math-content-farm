"""Generate the bounded Task009 official Qwen3-TTS 0.6B audition set."""

from __future__ import annotations

import argparse
import hashlib
import json
import time
from pathlib import Path

import numpy as np
import pyloudnorm as pyln
import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel


TEXT = (
    "Это не круг, но он вращается между неподвижными прямыми. "
    "Каждая дуга построена из противоположной вершины одним радиусом. "
    "При повороте активная вершина меняется, а расстояние между опорами "
    "всегда остаётся тем же радиусом."
)
MODEL_ID = "Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice"
VARIANTS = (
    ("qwen3_06b_ryan.wav", "Ryan"),
    ("qwen3_06b_aiden.wav", "Aiden"),
)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("output_dir", type=Path)
    parser.add_argument("metrics_path", type=Path)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    started = time.perf_counter()
    model = Qwen3TTSModel.from_pretrained(MODEL_ID, device_map="cpu", dtype=torch.float32)
    load_seconds = time.perf_counter() - started
    supported = model.get_supported_speakers()
    results = []
    for filename, speaker in VARIANTS:
        torch.manual_seed(9009)
        started = time.perf_counter()
        wavs, sr = model.generate_custom_voice(
            text=TEXT,
            language="Russian",
            speaker=speaker,
            non_streaming_mode=True,
        )
        elapsed = time.perf_counter() - started
        path = args.output_dir / filename
        sf.write(path, wavs[0], sr, subtype="PCM_16")
        audio, read_sr = sf.read(path, always_2d=True)
        mono = audio.mean(axis=1)
        duration = len(mono) / read_sr
        results.append(
            {
                "candidate_id": path.stem,
                "engine": "Qwen3-TTS",
                "model": MODEL_ID,
                "model_revision": "85e237c12c027371202489a0ec509ded67b5e4b5",
                "code_revision": "022e286b98fbec7e1e916cb940cdf532cd9f488e",
                "voice": speaker,
                "settings": {"language": "Russian", "instruct": None},
                "supported_speakers_discovered": supported,
                "device": "cpu",
                "torch": torch.__version__,
                "generation_wall_seconds": elapsed,
                "audio_duration_seconds": duration,
                "realtime_factor": elapsed / duration,
                "sample_rate_hz": read_sr,
                "channels": audio.shape[1],
                "peak_dbfs": 20 * np.log10(max(float(np.abs(audio).max()), 1e-12)),
                "integrated_lufs": float(pyln.Meter(read_sr).integrated_loudness(mono)),
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                "punctuation_changed": False,
            }
        )
        print(f"generated {filename}: {elapsed:.2f}s", flush=True)

    args.metrics_path.write_text(
        json.dumps({"model_load_seconds": load_seconds, "auditions": results}, indent=2),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
