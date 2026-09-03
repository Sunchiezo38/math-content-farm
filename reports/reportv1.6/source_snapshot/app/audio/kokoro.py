from __future__ import annotations
import hashlib
import json
import os
import subprocess
from pathlib import Path
from app.audio.base import TTSProvider, TTSResult

class KokoroTTSProvider(TTSProvider):
    def __init__(self, python_executable: str | None = None, model_dir: str | None = None):
        self.python = python_executable or os.getenv("MCF_KOKORO_PYTHON", r"F:\tts-envs\kokoro-ru-py312\Scripts\python.exe")
        self.model_dir = Path(model_dir or os.getenv("MCF_KOKORO_MODEL_DIR", r"F:\tts-model-cache\kokoro-ru"))

    def synthesize(self, text: str, output: Path, *, seed: int) -> TTSResult:
        if not Path(self.python).exists() or not self.model_dir.exists():
            raise RuntimeError("Kokoro-RU local runtime unavailable; set MCF_KOKORO_PYTHON and MCF_KOKORO_MODEL_DIR")
        output.parent.mkdir(parents=True, exist_ok=True)
        text_path = output.with_suffix(".txt")
        text_path.write_text(text, encoding="utf-8")
        command = [self.python, str(Path(__file__).resolve().parents[2] / "tools" / "synthesize_kokoro_ru.py"), "--model-dir", str(self.model_dir), "--text-file", str(text_path), "--output", str(output)]
        env = os.environ.copy(); env.setdefault("PHONEMIZER_ESPEAK_LIBRARY", r"C:\Program Files\eSpeak NG\libespeak-ng.dll")
        result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
        if result.returncode or not output.exists():
            raise RuntimeError("Kokoro-RU synthesis failed: " + (result.stderr or result.stdout)[-2000:])
        payload = json.loads(result.stdout[result.stdout.find("{"):])
        metadata = {"provider": "kokoro-ru", "model": "zaakirio/kokoro-ru-v2-dima", "voice": "dima", "seed": seed,
                    "settings": {"speed": 1.0, "language": "ru"}, "text_sha256": hashlib.sha256(text.encode()).hexdigest(), "review_status": "REVIEW_ONLY", "engine_output": payload}
        return TTSResult(output, float(payload["duration_seconds"]), metadata)
