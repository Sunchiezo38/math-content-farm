from __future__ import annotations
import json,os,shutil,subprocess
from datetime import datetime
from pathlib import Path
from app.audio.chatterbox import ChatterboxTTSProvider
from app.audio.kokoro import KokoroTTSProvider
from app.audio.mock import MockTTSProvider
from app.audio.qwen import QwenTTSProvider
from app.audio.qwen_clone import QwenCloneTTSProvider
from app.audio.mastering import concatenate_and_master
from app.compositor.ffmpeg import compose,ffprobe
from app.content.catalog import get_claims,get_concept
from app.content.schemas import write_contract
from app.hooks.generator import generate_hooks,selected_hook
from app.manim_engine.renderer import render
from app.math.registry import verify_claims
from app.pipeline.manifests import artifact_hashes,base_manifest,sha256_file
from app.qa.audio_qa import run_audio_qa
from app.qa.lineage_qa import run_lineage_qa
from app.qa.storyboard_qa import run_storyboard_qa
from app.qa.video_qa import run_video_qa
from app.qa.rendered_visual_qa import run_rendered_visual_qa
from app.qa.creative_qa import run_creative_qa
from app.scripting.planner import plan_script
from app.manim_engine.recipes import get_recipe
from app.storyboard.timing import resolve_timing

ROOT=Path(__file__).resolve().parents[2]
FINAL_STATUSES={"SUCCESS_REVIEW","FAIL_MATH","FAIL_RENDER","FAIL_AUDIO","FAIL_VISUAL_QA","FAIL_LINEAGE"}
def provider(name):
    return {"mock":MockTTSProvider,"kokoro":KokoroTTSProvider,"chatterbox":ChatterboxTTSProvider,"qwen":QwenTTSProvider,"qwen_clone":QwenCloneTTSProvider}[name]()
def _write(path,payload): path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(payload,ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf-8")
def build(*,concept_slug="sum_odd_numbers_square",hook_id=None,seed=42,quality="preview",tts_provider="kokoro",run_id=None,dry_run=False):
    if quality=="production" and tts_provider=="mock":raise ValueError("MockTTS is forbidden in production")
    run_id=run_id or f"{concept_slug}-{datetime.now().strftime('%Y%m%d-%H%M%S')}"; job=ROOT/"jobs"/run_id
    for p in ("input","audio/chunks","render","qa","manifest"): (job/p).mkdir(parents=True,exist_ok=True)
    concept=get_concept(concept_slug).model_copy(update={"seed":seed});recipe=get_recipe(concept.recipe_id);hooks=generate_hooks(concept,seed);hook=selected_hook(hooks,hook_id);script=recipe.plan_script(concept,hook);creative=recipe.plan_creative_direction(concept,hook,script);claims=get_claims(concept.concept_id)
    write_contract(job/"input/concept.json",concept);write_contract(job/"input/hooks.json",hooks);write_contract(job/"input/hook.json",hook);write_contract(job/"input/selected_hook.json",hook);write_contract(job/"input/script.json",script);write_contract(job/"input/creative_direction_plan.json",creative);write_contract(job/"input/claims.json",claims)
    math_records=verify_claims(claims);_write(job/"qa/math_verification.json",{"status":"PASS","claims":math_records})
    if dry_run:return {"status":"DRY_RUN","job":job,"hook":hook,"script":script}
    tts=provider(tts_provider);durations={};chunk_records=[];chunks=[];gaps=[]
    for index,beat in enumerate(script.beats):
        path=job/"audio/chunks"/f"{index:02}_{beat.role}.wav";result=tts.synthesize(beat.narration_text,path,seed=seed+index);durations[beat.beat_id]=result.duration;chunks.append(path);gaps.append(beat.optional_pause_after_seconds)
        chunk_records.append({"chunk_id":beat.beat_id,"text":beat.narration_text,"text_hash":result.metadata.get("text_sha256"),"wav_hash":sha256_file(path),"duration_seconds":result.duration,"metadata":result.metadata})
    tts_manifest={"provider":tts_provider,"voice_status":"REVIEW_ONLY" if tts_provider!="mock" else "DEV_ONLY","chunks":chunk_records};_write(job/"audio/tts_manifest.json",tts_manifest)
    master_info=concatenate_and_master(chunks,gaps,job/"audio/narration_master.wav");tts_manifest["mastering"]=master_info;_write(job/"audio/tts_manifest.json",tts_manifest)
    timings=resolve_timing(script,durations);width,height,fps=(540,960,30) if quality=="preview" else (1080,1920,60);profile={"width":width,"height":height,"fps":fps};board=recipe.build_storyboard(concept,hook,script,timings,profile,creative)
    write_contract(job/"input/storyboard_unresolved.json",recipe.build_storyboard(concept,hook,script,resolve_timing(script,{b.beat_id:b.target_min_seconds for b in script.beats}),profile,creative));write_contract(job/"input/storyboard_resolved.json",board)
    storyboard_qa=run_storyboard_qa(board,script);recipe_qa=recipe.run_math_visual_qa(board,{"job":job});_write(job/"qa/storyboard_qa.json",{"generic":storyboard_qa,"recipe":recipe_qa,"status":"PASS" if storyboard_qa["status"]==recipe_qa["status"]=="PASS" else "FAIL"})
    render(recipe.scene_file(),job/"render/raw_manim.mp4",quality=="preview",False,job/"input/storyboard_resolved.json",scene_name=recipe.scene_name(),trace_path=job/"qa/storyboard_render_trace.json")
    compose(job/"render/raw_manim.mp4",job/"audio/narration_master.wav",job/"render/final.mp4",offset=0)
    visual_qa=run_rendered_visual_qa(job/"render/final.mp4",board,job/"qa",job/"render")
    trace=json.loads((job/"qa/storyboard_render_trace.json").read_text(encoding="utf-8"));motion=json.loads((job/"qa/visual_motion_metrics.json").read_text(encoding="utf-8"));creative_qa=run_creative_qa(creative,script,board,trace,motion,job/"qa/rendered_frames",job/"qa/creative_qa.json",job/"render")
    probe=ffprobe(job/"render/final.mp4");(job/"qa/ffprobe.txt").write_text(json.dumps(probe,indent=2),encoding="utf-8")
    audio_qa=run_audio_qa(job/"render/final.mp4",len(chunks));video_qa=run_video_qa(job/"render/final.mp4",width,height,fps);_write(job/"qa/audio_qa.json",audio_qa);_write(job/"qa/video_qa.json",video_qa)
    threshold=float(__import__("yaml").safe_load((ROOT/"config/production.yaml").read_text()).get("creative_threshold",.72))
    production_score=round(sum([hook.heuristic_scores["engineering_score"]/4.0, 1.0 if creative_qa["status"]=="PASS" else 0.0, 1.0 if creative_qa.get("checks",{}).get("strong_event_early") else 0.0])/3,3)
    creative_qa["production_score"]=production_score;creative_qa["production_threshold"]=threshold;creative_qa["production_eligible"]=production_score>=threshold
    _write(job/"qa/creative_qa.json",creative_qa)
    manifest=base_manifest(run_id,concept,hook,script,board,tts_manifest);manifest["creative_plan"]={"id":creative.creative_plan_id,"hash":creative.canonical_hash()};manifest["qa_summary"]={"math":"PASS","storyboard":storyboard_qa["status"],"recipe":recipe_qa["status"],"audio":audio_qa["status"],"video":video_qa["status"],"visual":visual_qa["status"],"creative":creative_qa["status"],"production_gate":"PASS" if production_score>=threshold else "FAIL"};manifest["artifacts"]={"final":"render/final.mp4","final_sha256":sha256_file(job/"render/final.mp4"),"poster":"render/poster.jpg","contact_sheet":"render/contact_sheet.jpg","motion_strip":"render/motion_strip.jpg","creative_event_strip":"render/creative_event_strip.jpg"};manifest["final_status"]=("SUCCESS_REVIEW" if quality=="production" else "SUCCESS") if all(v=="PASS" for v in manifest["qa_summary"].values()) else "FAIL_VISUAL_QA"
    lineage=run_lineage_qa(manifest);manifest["qa_summary"]["lineage"]=lineage["status"];_write(job/"qa/lineage_qa.json",lineage);_write(job/"manifest/run_manifest.json",manifest);_write(job/"manifest/artifact_hashes.json",artifact_hashes(job))
    if manifest["final_status"] not in {"SUCCESS","SUCCESS_REVIEW"}:raise RuntimeError(f"QA failed; preserved run at {job}")
    metadata={"title":concept.title,"description":concept.one_sentence_idea,"tags":concept.topic_tags,"category":"27","language":"ru","made_for_kids":False,"privacy_status":"private","concept_id":concept.concept_id,"hook_id":hook.hook_id,"run_id":run_id};_write(job/"metadata.json",metadata)
    return {"status":manifest["final_status"],"job":job,"final":job/"render/final.mp4","manifest":job/"manifest/run_manifest.json","qa":manifest["qa_summary"],"hook":hook}
