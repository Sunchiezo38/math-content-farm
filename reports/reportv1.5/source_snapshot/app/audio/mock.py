from __future__ import annotations
import hashlib
import math
import wave
from array import array
from pathlib import Path
from app.audio.base import TTSProvider, TTSResult

class MockTTSProvider(TTSProvider):
    def synthesize(self, text: str, output: Path, *, seed: int) -> TTSResult:
        rate = 48000
        duration = max(.4, len(text) / 18.0)
        samples = array("h", (int(1200 * math.sin(2*math.pi*(180+seed%80)*i/rate)) for i in range(int(rate*duration))))
        output.parent.mkdir(parents=True, exist_ok=True)
        with wave.open(str(output), "wb") as wav:
            wav.setparams((1, 2, rate, len(samples), "NONE", "")); wav.writeframes(samples.tobytes())
        return TTSResult(output, duration, {"provider": "mock", "model": "deterministic-sine-v1", "seed": seed, "text_sha256": hashlib.sha256(text.encode()).hexdigest(), "review_status": "DEV_ONLY"})
