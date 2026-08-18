import json
import subprocess
from pathlib import Path


def final_command(raw: Path, captions: Path, output: Path, voice: Path | None = None, burn_captions: bool = True) -> list[str]:
    escaped = str(captions.resolve()).replace("\\", "/").replace(":", "\\:").replace("'", "\\'")
    command = ["ffmpeg", "-y", "-i", str(raw)]
    if voice:
        command += ["-i", str(voice)]
    if burn_captions:
        command += ["-vf", f"ass='{escaped}'"]
    command += ["-c:v", "libx264", "-pix_fmt", "yuv420p"]
    if voice:
        command += ["-c:a", "aac", "-b:a", "192k", "-af", "apad=pad_dur=1.4", "-shortest"]
    else:
        command += ["-an"]
    return command + [str(output)]


def run(command: list[str], log_path: Path) -> None:
    result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace")
    log_path.write_text("COMMAND\n" + subprocess.list2cmdline(command) + "\n\nSTDERR\n" + result.stderr, encoding="utf-8")
    if result.returncode:
        raise RuntimeError(result.stderr[-3000:])


def probe(video: Path) -> dict:
    result = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(video)], check=True, capture_output=True, text=True)
    return json.loads(result.stdout)


def extract_review_frames(video: Path, output_dir: Path, count: int = 10) -> list[Path]:
    duration = float(probe(video)["format"]["duration"])
    outputs = []
    for i in range(count):
        target = output_dir / f"frame_{i+1:03}.jpg"
        at = duration * (i + 0.5) / count
        subprocess.run(["ffmpeg", "-y", "-ss", str(at), "-i", str(video), "-frames:v", "1", "-q:v", "2", str(target)], check=True, capture_output=True)
        outputs.append(target)
    return outputs
