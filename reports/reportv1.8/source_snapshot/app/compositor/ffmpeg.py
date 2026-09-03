from __future__ import annotations
import json, subprocess
from pathlib import Path

def composition_command(raw: Path, audio: Path, output: Path, *, offset=.15) -> list[str]:
    return ["ffmpeg","-y","-i",str(raw),"-itsoffset",str(offset),"-i",str(audio),"-map","0:v:0","-map","1:a:0","-c:v","libx264","-preset","medium","-crf","17","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-ar","48000","-ac","1","-shortest",str(output)]

def compose(raw: Path,audio: Path,output: Path,*,offset=.15) -> list[str]:
    cmd=composition_command(raw,audio,output,offset=offset); r=subprocess.run(cmd,capture_output=True,text=True,encoding="utf-8",errors="replace")
    if r.returncode: raise RuntimeError(r.stderr[-3000:])
    return cmd

def ffprobe(path: Path) -> dict:
    r=subprocess.run(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(path)],check=True,capture_output=True,text=True)
    return json.loads(r.stdout)

def audio_metrics(path: Path) -> dict:
    r=subprocess.run(["ffmpeg","-hide_banner","-i",str(path),"-af","loudnorm=I=-16:TP=-1.5:LRA=7:print_format=json","-f","null","NUL"],capture_output=True,text=True,encoding="utf-8",errors="replace")
    start=r.stderr.rfind("{"); return json.loads(r.stderr[start:r.stderr.rfind("}")+1]) if start>=0 else {"error":"metrics unavailable"}
