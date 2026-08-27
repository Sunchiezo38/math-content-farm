from __future__ import annotations
import hashlib, json, os, shutil, subprocess, sys
from PIL import Image, ImageChops, ImageStat
from pathlib import Path
from app.content.schemas import HookCandidate, write_contract

def render_hook_previews(hooks: list[HookCandidate], output: Path, *, width=360, height=640, fps=30, scene=None, scene_name="HookPreview") -> dict:
    output.mkdir(parents=True,exist_ok=True); previews=[]; posters=[]
    scene=scene or Path(__file__).resolve().parents[1]/"manim_engine"/"scenes"/"hook_preview.py"
    for index,hook in enumerate(hooks):
        spec=output/f"{hook.hook_id}.json"; write_contract(spec,hook)
        media=output/f"media_{index}"; env=os.environ.copy(); env["MCF_HOOK"]=str(spec.resolve())
        cmd=[sys.executable,"-m","manim","-ql","-r",f"{width},{height}","--fps",str(fps),"--media_dir",str(media),"-o",hook.hook_id,str(scene),scene_name]
        r=subprocess.run(cmd,capture_output=True,text=True,encoding="utf-8",errors="replace",env=env)
        if r.returncode: raise RuntimeError(r.stderr[-3000:])
        found=next(media.rglob(f"{hook.hook_id}.mp4")); target=output/f"{hook.hook_id}.mp4"; shutil.copy2(found,target); previews.append(target)
        poster=output/f"{hook.hook_id}.jpg"; subprocess.run(["ffmpeg","-y","-ss","1","-i",str(target),"-frames:v","1",str(poster)],check=True,capture_output=True); posters.append(poster)
    metrics=[]
    for hook,poster in zip(hooks,posters):
        data=poster.read_bytes();metrics.append({"hook_id":hook.hook_id,"archetype":hook.archetype,"timestamp":1.0,"sha256":hashlib.sha256(data).hexdigest()})
    pairs=[]
    for i in range(len(posters)):
        for j in range(i+1,len(posters)):
            diff=ImageChops.difference(Image.open(posters[i]).convert("L"),Image.open(posters[j]).convert("L"));pairs.append({"a":hooks[i].hook_id,"b":hooks[j].hook_id,"mean_absolute_difference":round(ImageStat.Stat(diff).mean[0],4)})
    (output/"hook_preview_difference_metrics.json").write_text(json.dumps({"frames":metrics,"pairs":pairs,"all_distinct":len({x['sha256'] for x in metrics})==len(metrics)},indent=2),encoding="utf-8")
    contact=output/"hook_lab_contact_sheet.jpg"
    cmd=["ffmpeg","-y"]+sum((["-i",str(p)] for p in posters),[])+["-filter_complex",f"xstack=inputs={len(posters)}:layout=0_0|360_0|720_0|0_640|360_640:fill=black","-frames:v","1",str(contact)]
    subprocess.run(cmd,check=True,capture_output=True)
    return {"previews":[str(p) for p in previews],"contact_sheet":str(contact),"difference_metrics":str(output/"hook_preview_difference_metrics.json"),"count":len(previews)}
