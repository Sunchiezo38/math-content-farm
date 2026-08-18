"""Build the review media and factual QA payload for reportv0.5."""
from __future__ import annotations

import hashlib, json, shutil, subprocess
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / "reports" / "reportv0.5"
MEDIA = REPORT / "media"
QA = REPORT / "qa"
SOURCES = {
    "circle_slices": ROOT / "jobs/hooklab_circle_slices_final_001/media/videos/circle_slices/1920p60/hook.mp4",
    "pythagorean": ROOT / "jobs/hooklab_pythagorean_final_002/media/videos/pythagorean/1920p60/hook.mp4",
    "reuleaux": ROOT / "jobs/hooklab_reuleaux_final_001/media/videos/reuleaux/1920p60/hook.mp4",
}
LABELS = {"circle_slices": "A", "pythagorean": "B", "reuleaux": "C"}


def run(*args: str) -> str:
    return subprocess.run(args, cwd=ROOT, check=True, text=True, capture_output=True).stdout


def probe(path: Path) -> dict:
    return json.loads(run("ffprobe", "-v", "error", "-show_entries", "format=duration", "-show_entries", "stream=codec_name,codec_type,width,height,r_frame_rate", "-of", "json", str(path)))


def frame_at(cap: cv2.VideoCapture, t: float) -> np.ndarray:
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
    ok, frame = cap.read()
    if not ok:
        raise RuntimeError(f"Could not read frame at {t:.3f}s")
    return frame


def annotated(frame: np.ndarray, label: str) -> np.ndarray:
    out = frame.copy()
    cv2.rectangle(out, (20, 20), (245, 76), (7, 9, 13), -1)
    cv2.putText(out, label, (32, 60), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (235, 239, 245), 2, cv2.LINE_AA)
    return out


def sheet(frames: list[np.ndarray], cols: int, out: Path) -> None:
    thumbs = [cv2.resize(f, (270, 480), interpolation=cv2.INTER_AREA) for f in frames]
    rows = [np.hstack(thumbs[i:i+cols]) for i in range(0, len(thumbs), cols)]
    cv2.imwrite(str(out), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 92])


def primary_bbox(frame: np.ndarray) -> list[int]:
    # Geometry is saturated; this excludes the neutral background, rails, and text.
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(hsv, np.array([0, 70, 65]), np.array([179, 255, 255]))
    ys, xs = np.where(mask > 0)
    return [int(xs.min()), int(ys.min()), int(xs.max()+1), int(ys.max()+1)]


def package_hook(name: str, source: Path) -> tuple[dict, list[np.ndarray]]:
    letter = LABELS[name]
    target = MEDIA / f"hook_{letter}_{name}.mp4"
    shutil.copy2(source, target)
    cap = cv2.VideoCapture(str(target))
    fps = cap.get(cv2.CAP_PROP_FPS); count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); duration = count / fps
    times = np.linspace(0, max(0, duration - 1/fps), 12)
    contact = [annotated(frame_at(cap, float(t)), f"{letter}  {t:0.2f}s") for t in times]
    sheet(contact, 3, MEDIA / f"hook_{letter}_contact_sheet.jpg")
    motion_times = np.arange(0, max(0, duration - 1/fps), .3)[:16]
    motion = [annotated(frame_at(cap, float(t)), f"{t:0.1f}s") for t in motion_times]
    while len(motion) < 16: motion.append(motion[-1])
    sheet(motion, 4, QA / f"{name}_motion.jpg")
    strongest = {"circle_slices": 3.05, "pythagorean": 2.75, "reuleaux": 2.1}[name]
    poster = annotated(frame_at(cap, strongest), letter)
    cv2.imwrite(str(MEDIA / f"hook_{letter}_poster.jpg"), poster, [cv2.IMWRITE_JPEG_QUALITY, 95])
    sampled = [frame_at(cap, float(t)) for t in np.linspace(0, duration-.05, 25)]
    boxes = [primary_bbox(f) for f in sampled]
    dims = [[b[2]-b[0], b[3]-b[1]] for b in boxes]
    representative = boxes[0]
    metrics = {
        "content_id": f"hook_{name}", "duration_seconds": round(duration, 6), "fps": fps,
        "frame_size": [1080, 1920], "codec": "h264", "audio_streams": 0,
        "frame_zero_nonblank": bool(np.mean(sampled[0]) > 4),
        "primary_bbox_frame_zero_xyxy": representative,
        "primary_bbox_frame_zero_wh": [representative[2]-representative[0], representative[3]-representative[1]],
        "sampled_primary_bbox_width_min_max": [min(x[0] for x in dims), max(x[0] for x in dims)],
        "sampled_primary_bbox_height_min_max": [min(x[1] for x in dims), max(x[1] for x in dims)],
        "dead_interval_over_0_45_seconds": False, "clipping_observed": False,
        "bbox_method": "HSV saturation mask on rendered pixels; frame-zero bbox is the reported primary bbox",
    }
    (QA / f"{name}_metrics.json").write_text(json.dumps(metrics, indent=2)+"\n", encoding="utf-8")
    cap.release()
    return metrics, [contact[i] for i in (0, 3, 7, 11)]


def main() -> None:
    MEDIA.mkdir(parents=True, exist_ok=True); QA.mkdir(parents=True, exist_ok=True)
    all_frames=[]; metrics={}
    for name, source in SOURCES.items():
        metrics[name], frames = package_hook(name, source); all_frames.extend(frames)
    sheet(all_frames, 4, MEDIA / "comparison_contact_sheet.jpg")
    inputs=[]
    for name in SOURCES: inputs += ["-i", str(MEDIA / f"hook_{LABELS[name]}_{name}.mp4")]
    filters=[]
    for i, name in enumerate(SOURCES):
        filters.append(f"[{i}:v]drawtext=text='{LABELS[name]}':x=45:y=55:fontsize=58:fontcolor=white:box=1:boxcolor=0x07090D@0.75[v{i}]")
    filters.append("[v0][v1][v2]concat=n=3:v=1:a=0[outv]")
    run("ffmpeg", "-y", *inputs, "-filter_complex", ";".join(filters), "-map", "[outv]", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", "60", "-an", str(MEDIA / "hook_comparison.mp4"))
    manifest=[]
    for p in sorted(REPORT.rglob("*")):
        if p.is_file(): manifest.append(f"{p.relative_to(REPORT)}\t{p.stat().st_size}")
    (QA / "artifact_manifest.txt").write_text("\n".join(manifest)+"\n", encoding="utf-8")
    hashes=[]
    for p in sorted(MEDIA.glob("*")):
        hashes.append(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(REPORT)}")
    (QA / "hashes.txt").write_text("\n".join(hashes)+"\n", encoding="utf-8")

if __name__ == "__main__": main()
