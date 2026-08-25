"""Synthesize the fixed Reuleaux narration with Kokoro-RU Dima."""

from __future__ import annotations

import argparse
import json
import platform
import sys
from pathlib import Path

import soundfile as sf
import torch
from kokoro import KModel


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model-dir", required=True, type=Path)
    parser.add_argument("--text-file", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    sys.path.insert(0, str(args.model_dir))
    from ru_g2p import RuG2P

    text = args.text_file.read_text(encoding="utf-8").strip()
    g2p = RuG2P()
    ipa, oov = g2p(text)
    if oov:
        raise RuntimeError(f"Unexpected OOV tokens: {sorted(oov)}")

    model = KModel(
        repo_id="zaakirio/kokoro-ru",
        config=str(args.model_dir / "kokoro-config.json"),
        model=str(args.model_dir / "kokoro-ru-v2-dima.pth"),
    ).eval()
    pack = torch.load(
        args.model_dir / "voices" / "dima.pt",
        map_location="cpu",
        weights_only=False,
    )
    with torch.no_grad():
        result = model(ipa, pack[len(ipa) - 1], 1.0, return_output=True)
    audio = result.audio.cpu().numpy()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    sf.write(args.output, audio, 24000, subtype="PCM_16")

    print(json.dumps({
        "engine": "zaakirio/kokoro-ru",
        "voice": "dima",
        "python": platform.python_version(),
        "text_characters": len(text),
        "ipa_characters": len(ipa),
        "oov": sorted(oov),
        "samples": len(audio),
        "sample_rate": 24000,
        "duration_seconds": len(audio) / 24000,
        "output": str(args.output),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
