from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

from app.lectures.models import block_dir, get_block


ROOT = Path(__file__).resolve().parents[2]


def render_block(*, lesson_id: str, block_id: str, preview: bool) -> Path:
    """Render one isolated lesson block; no other block is invalidated."""
    spec = get_block(lesson_id, block_id)
    output_dir = block_dir(ROOT, spec)
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "script.json").write_text(
        json.dumps(spec.to_dict(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    width, height, fps, quality = (1280, 720, 30, "l") if preview else (1920, 1080, 60, "h")
    artifact_name = "preview" if preview else "final"
    scene_file = ROOT / "app" / "lectures" / "scenes" / "la00_intro.py"
    media_dir = output_dir / "media"
    command = [
        sys.executable, "-m", "manim", f"-q{quality}", "-r", f"{width},{height}",
        "--fps", str(fps), "--format=mp4", "--media_dir", str(media_dir),
        "-o", artifact_name, str(scene_file), spec.scene_class,
    ]
    completed = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    (output_dir / f"{artifact_name}.log").write_text(
        "COMMAND\n" + " ".join(command) + "\n\nSTDOUT\n" + completed.stdout + "\nSTDERR\n" + completed.stderr,
        encoding="utf-8",
    )
    if completed.returncode:
        raise RuntimeError(f"Manim failed for {block_id}; see {output_dir / f'{artifact_name}.log'}")
    candidates = list(media_dir.rglob(f"{artifact_name}.mp4"))
    if not candidates:
        raise RuntimeError("Manim finished without an MP4 artifact")
    destination = output_dir / f"{artifact_name}.mp4"
    shutil.copy2(candidates[0], destination)
    return destination
