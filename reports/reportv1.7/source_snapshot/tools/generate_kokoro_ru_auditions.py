"""Generate the bounded Task009 zaakirio/kokoro-ru audition set."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np
import pyloudnorm as pyln
import soundfile as sf
import torch
from kokoro import KModel


TEXT = (
    "Это не круг, но он вращается между неподвижными прямыми. "
    "Каждая дуга построена из противоположной вершины одним радиусом. "
    "При повороте активная вершина меняется, а расстояние между опорами "
    "всегда остаётся тем же радиусом."
)
REVISION = "27d078fe1c0cab919613a64e906919214385f21d"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("model_dir", type=Path)
    parser.add_argument("output_dir", type=Path)
    parser.add_argument("metrics_path", type=Path)
    args = parser.parse_args()
    sys.path.insert(0, str(args.model_dir))
    from ru_g2p import RuG2P

    started = time.perf_counter()
    g2p = RuG2P()
    ipa, oov = g2p(TEXT)
    g2p_seconds = time.perf_counter() - started
    if oov:
        raise RuntimeError(f"RuG2P returned OOV symbols: {sorted(oov)!r}")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    results = []
    model = None
    current_checkpoint = None
    for voice in ("dima", "masha", "sveta"):
        checkpoint = "kokoro-ru-v2-dima.pth" if voice == "dima" else "kokoro-ru-v2-base.pth"
        if checkpoint != current_checkpoint:
            started = time.perf_counter()
            model = KModel(
                config=str(args.model_dir / "kokoro-config.json"),
                model=str(args.model_dir / checkpoint),
            ).eval()
            load_seconds = time.perf_counter() - started
            current_checkpoint = checkpoint
        pack = torch.load(args.model_dir / "voices" / f"{voice}.pt", map_location="cpu", weights_only=False)
        started = time.perf_counter()
        with torch.no_grad():
            audio = model(ipa, pack[len(ipa) - 1], 1.0, return_output=True).audio
        elapsed = time.perf_counter() - started
        path = args.output_dir / f"kokoro_ru_{voice}.wav"
        sf.write(path, audio.cpu().numpy(), 24000, subtype="PCM_16")
        data, sr = sf.read(path, always_2d=True)
        mono = data.mean(axis=1)
        duration = len(mono) / sr
        results.append(
            {
                "candidate_id": path.stem,
                "engine": "kokoro-ru",
                "model": f"zaakirio/kokoro-ru/{checkpoint}",
                "upstream_revision": REVISION,
                "voice": voice,
                "settings": {"speed": 1.0, "frontend": "provided RuG2P", "oov": []},
                "device": "cpu",
                "torch": torch.__version__,
                "model_load_seconds": load_seconds,
                "g2p_initialization_and_first_pass_seconds": g2p_seconds,
                "generation_wall_seconds": elapsed,
                "audio_duration_seconds": duration,
                "realtime_factor": elapsed / duration,
                "sample_rate_hz": sr,
                "channels": data.shape[1],
                "peak_dbfs": 20 * np.log10(max(float(np.abs(data).max()), 1e-12)),
                "integrated_lufs": float(pyln.Meter(sr).integrated_loudness(mono)),
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                "punctuation_changed": False,
            }
        )
        print(f"generated {path.name}: {elapsed:.2f}s", flush=True)

    args.metrics_path.write_text(
        json.dumps({"ipa_length": len(ipa), "auditions": results}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
