"""Generate the bounded Task009 Chatterbox Multilingual V3 audition set."""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import time
from pathlib import Path

import numpy as np
import pyloudnorm as pyln
import soundfile as sf
import torch
from chatterbox.mtl_tts import ChatterboxMultilingualTTS


TEXT = (
    "Это не круг, но он вращается между неподвижными прямыми. "
    "Каждая дуга построена из противоположной вершины одним радиусом. "
    "При повороте активная вершина меняется, а расстояние между опорами "
    "всегда остаётся тем же радиусом."
)

VARIANTS = (
    ("chatterbox_v3_neutral.wav", 0.40, 0.45, 1009),
    ("chatterbox_v3_curious.wav", 0.55, 0.40, 2009),
    ("chatterbox_v3_documentary.wav", 0.30, 0.50, 3009),
)


def metrics(path: Path, elapsed: float, exaggeration: float, cfg_weight: float) -> dict:
    audio, sr = sf.read(path, always_2d=True)
    mono = audio.mean(axis=1)
    duration = len(mono) / sr
    meter = pyln.Meter(sr)
    return {
        "candidate_id": path.stem,
        "engine": "Chatterbox Multilingual V3",
        "model": "ResembleAI/chatterbox; t3_model=v3",
        "model_revision": "5bb1f6ee58e50c3b8d408bc82a6d3740c2db6e18",
        "code_revision": "5de7a54aa4e5e2baadb0182dde554908b48b85c2",
        "voice": "upstream built-in conditionals",
        "settings": {
            "language_id": "ru",
            "exaggeration": exaggeration,
            "cfg_weight": cfg_weight,
            "temperature": 0.8,
            "repetition_penalty": 1.2,
            "min_p": 0.05,
            "top_p": 1.0,
        },
        "device": "cpu",
        "torch": torch.__version__,
        "python": platform.python_version(),
        "generation_wall_seconds": elapsed,
        "audio_duration_seconds": duration,
        "realtime_factor": elapsed / duration,
        "sample_rate_hz": sr,
        "channels": audio.shape[1],
        "peak_dbfs": 20 * np.log10(max(float(np.abs(audio).max()), 1e-12)),
        "integrated_lufs": float(meter.integrated_loudness(mono)),
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "punctuation_changed": False,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("output_dir", type=Path)
    parser.add_argument("metrics_path", type=Path)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    args.metrics_path.parent.mkdir(parents=True, exist_ok=True)

    started = time.perf_counter()
    model = ChatterboxMultilingualTTS.from_pretrained(device="cpu", t3_model="v3")
    load_seconds = time.perf_counter() - started
    results = []
    for filename, exaggeration, cfg_weight, seed in VARIANTS:
        torch.manual_seed(seed)
        started = time.perf_counter()
        wav = model.generate(
            TEXT,
            language_id="ru",
            exaggeration=exaggeration,
            cfg_weight=cfg_weight,
        )
        elapsed = time.perf_counter() - started
        path = args.output_dir / filename
        sf.write(path, wav.squeeze().cpu().numpy(), model.sr, subtype="PCM_16")
        results.append(metrics(path, elapsed, exaggeration, cfg_weight))
        print(f"generated {filename}: {elapsed:.2f}s", flush=True)

    args.metrics_path.write_text(
        json.dumps({"model_load_seconds": load_seconds, "auditions": results}, indent=2),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
