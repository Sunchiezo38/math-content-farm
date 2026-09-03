from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class JobPaths:
    root: Path
    idea: Path
    script: Path
    director: Path
    storyboard: Path
    voice: Path
    alignment: Path
    scene: Path
    raw_video: Path
    captions: Path
    final_video: Path
    review_frames: Path
    logs: Path


def create_job(job_id: str | None = None) -> JobPaths:
    job_id = job_id or datetime.now().strftime("%Y%m%d_%H%M%S")
    root = ROOT / "jobs" / job_id
    root.mkdir(parents=True, exist_ok=False)
    review = root / "review_frames"
    review.mkdir()
    return JobPaths(root, root/"idea.json", root/"script.json", root/"director.json", root/"storyboard.json", root/"voice.mp3", root/"alignment.json", root/"generated_scene.py", root/"raw_manim.mp4", root/"captions.ass", root/"final.mp4", review, root/"logs.txt")

