from __future__ import annotations
import json, subprocess
from pathlib import Path

def duration(path: Path) -> float:
    r=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",str(path)],check=True,capture_output=True,text=True)
    return float(r.stdout.strip())

def concatenate_and_master(chunks: list[Path], gaps: list[float], output: Path) -> dict:
    inputs=[]
    for p in chunks: inputs += ["-i",str(p)]
    filters=[]; labels=[]
    for i,(p,gap) in enumerate(zip(chunks,gaps)):
        labels.append(f"[{i}:a]")
        if gap>0:
            idx=len(chunks)+len(filters); filters.append(f"anullsrc=r=48000:cl=mono:d={gap}[g{i}]"); labels.append(f"[g{i}]")
    filtergraph=";".join(filters + ["".join(labels)+f"concat=n={len(labels)}:v=0:a=1,loudnorm=I=-16:TP=-1.5:LRA=7[a]"])
    cmd=["ffmpeg","-y",*inputs,"-filter_complex",filtergraph,"-map","[a]","-ar","48000","-ac","1","-c:a","pcm_s16le",str(output)]
    r=subprocess.run(cmd,capture_output=True,text=True,encoding="utf-8",errors="replace")
    if r.returncode: raise RuntimeError(r.stderr[-3000:])
    return {"command":cmd,"duration_seconds":duration(output),"target_lufs":-16.0,"target_true_peak_dbtp":-1.5}
