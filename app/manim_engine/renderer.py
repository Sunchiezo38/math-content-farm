import shutil
import subprocess
from pathlib import Path


def render(scene_file: Path, output: Path, preview: bool, debug: bool = False) -> None:
    quality = "l" if preview else "h"
    name = "debug" if debug else "raw_manim"
    command = ["python", "-m", "manim", f"-q{quality}", "--format=mp4", "--media_dir", str(output.parent / "media"), "-o", name, str(scene_file), "MathShort"]
    result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if result.returncode:
        raise RuntimeError(result.stdout + result.stderr)
    matches = list((output.parent / "media").rglob(f"{name}.mp4"))
    if not matches:
        raise RuntimeError("Manim did not create an mp4")
    shutil.copy2(matches[0], output)

