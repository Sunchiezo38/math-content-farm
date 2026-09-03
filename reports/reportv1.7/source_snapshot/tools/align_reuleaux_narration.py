"""Align the locked Task010 narration with local faster-whisper."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from faster_whisper import WhisperModel


TEXT = (
    "Это не круг, но он вращается между неподвижными прямыми. "
    "Каждая дуга построена из противоположной вершины одним радиусом. "
    "При повороте активная вершина меняется, а расстояние между опорами "
    "всегда остаётся тем же радиусом."
)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("audio", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    model = WhisperModel("small", device="cpu", compute_type="int8")
    segments, info = model.transcribe(
        str(args.audio),
        language="ru",
        beam_size=5,
        word_timestamps=True,
        vad_filter=True,
        initial_prompt=TEXT,
        condition_on_previous_text=False,
    )
    rows = []
    for segment in segments:
        rows.append(
            {
                "start": segment.start,
                "end": segment.end,
                "text": segment.text.strip(),
                "avg_logprob": segment.avg_logprob,
                "no_speech_prob": segment.no_speech_prob,
                "words": [
                    {"word": word.word.strip(), "start": word.start, "end": word.end, "probability": word.probability}
                    for word in (segment.words or [])
                ],
            }
        )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(
            {
                "method": "faster-whisper small, CPU int8, Russian, VAD, word timestamps",
                "language": info.language,
                "language_probability": info.language_probability,
                "duration": info.duration,
                "duration_after_vad": info.duration_after_vad,
                "segments": rows,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
