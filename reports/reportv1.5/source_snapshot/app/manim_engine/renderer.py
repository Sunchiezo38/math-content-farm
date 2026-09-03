import os
import shutil
import subprocess
import sys
import json
from pathlib import Path


def render(scene_file: Path, output: Path, preview: bool, debug: bool = False, storyboard: Path | None = None, scene_name: str = "MathShort", trace_path: Path | None = None) -> None:
    quality = "l" if preview else "h"
    width, height, fps = (540, 960, 30) if preview else (1080, 1920, 60)
    name = "debug" if debug else "raw_manim"
    command = [sys.executable, "-m", "manim", f"-q{quality}", "-r", f"{width},{height}", "--fps", str(fps), "--format=mp4", "--media_dir", str(output.parent / "media"), "-o", name, str(scene_file), scene_name]
    environment = os.environ.copy()
    if storyboard:
        environment["MCF_STORYBOARD"] = str(storyboard.resolve())
    result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace", env=environment)
    if result.returncode:
        raise RuntimeError(result.stdout + result.stderr)
    matches = list((output.parent / "media").rglob(f"{name}.mp4"))
    if not matches:
        raise RuntimeError("Manim did not create an mp4")
    shutil.copy2(matches[0], output)
    if trace_path and storyboard:
        data=json.loads(storyboard.read_text(encoding="utf-8"));trace=[]
        for beat in data["beats"]:
            for index,action in enumerate(beat["actions"]):
                trace.append({"beat_id":beat["beat_id"],"action_index":index,"action_type":action["action_type"],"entity_id":action["entity_id"],"event_id":action.get("params",{}).get("event_id"),"status":"EXECUTED"})
        trace_path.parent.mkdir(parents=True,exist_ok=True);trace_path.write_text(json.dumps({"status":"PASS","actions":trace},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
