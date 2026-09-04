"""Bounded production orchestration shared by the CLI and tests."""
from __future__ import annotations
import json
from pathlib import Path
from app.audio.qwen_clone import QwenCloneTTSProvider, VoiceCloneBlocked
from app.content.catalog import get_concept
from app.hooks.generator import generate_hooks
from app.hooks.preview import render_hook_previews
from app.manim_engine.recipes import get_recipe
from app.pipeline.build import ROOT, build
from app.publish.youtube import OAuthRequired, YouTubePublisher

VOICE_TEXTS=["Привет. Это проверка голоса: один, два, три.", "Квадрат числа n растёт слоями: один, три, пять.", "Половина плюс четверть плюс одна восьмая стремится к единице."]
def _write(path:Path, value): path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def voice_test() -> list[dict]:
    out=ROOT/"jobs/voice-test"; provider=QwenCloneTTSProvider(); rows=[]
    for i,text in enumerate(VOICE_TEXTS,1):
        path=out/f"sample_{i:02}.wav"; result=provider.synthesize(text,path,seed=i);rows.append({"path":str(path),"duration":result.duration,"metadata":result.metadata})
    _write(out/"manifest.json",{"provider":"qwen_clone","samples":rows}); return rows
def launch(count:int,quality:str,tts_provider:str,upload:bool) -> list[dict]:
    rows=[]
    for slug in ["sum_odd_numbers_square","geometric_series_half"][:count]:
        concept=get_concept(slug); recipe=get_recipe(concept.recipe_id); hooks=generate_hooks(concept,concept.seed)[:3]
        preview=render_hook_previews(hooks,ROOT/"jobs"/f"v30-{slug}-hooklab",scene=recipe.hook_scene_file(),scene_name=recipe.hook_scene_name())
        try:
            result=build(concept_slug=slug,quality=quality,tts_provider=tts_provider,run_id=f"v30-{slug}"); youtube="not requested"
            if upload and result["status"]=="SUCCESS_REVIEW":
                try: youtube=YouTubePublisher().upload(result["job"]).get("video_id","uploaded")
                except OAuthRequired as exc: youtube=exc.code
            rows.append({"concept":slug,"qa":result["status"],"video":str(result["final"]),"youtube":youtube,"hook_previews":preview["count"]})
        except VoiceCloneBlocked as exc: rows.append({"concept":slug,"qa":"BLOCKED","video":None,"youtube":exc.code,"hook_previews":preview["count"]})
    return rows
