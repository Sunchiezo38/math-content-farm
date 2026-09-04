from __future__ import annotations
import argparse,json
from pathlib import Path
from app.content.catalog import get_concept
from app.content.schemas import write_contract
from app.hooks.generator import generate_hooks,selected_hook
from app.hooks.preview import render_hook_previews
from app.pipeline.build import ROOT,build
from app.manim_engine.recipes import get_recipe

def main(argv=None):
    parser=argparse.ArgumentParser(prog="python -m app.cli");sub=parser.add_subparsers(dest="command",required=True)
    concept=sub.add_parser("concept");csub=concept.add_subparsers(dest="concept_command",required=True);validate=csub.add_parser("validate");validate.add_argument("--concept",required=True)
    hooklab=sub.add_parser("hooklab");hooklab.add_argument("--concept",required=True);hooklab.add_argument("--seed",type=int,default=42);hooklab.add_argument("--output",type=Path)
    buildp=sub.add_parser("build");buildp.add_argument("--concept",required=True);buildp.add_argument("--hook");buildp.add_argument("--seed",type=int,default=42);buildp.add_argument("--quality",choices=["preview","production"],default="preview");buildp.add_argument("--tts-provider",choices=["kokoro","chatterbox","qwen","qwen_clone","mock"],default="kokoro");buildp.add_argument("--run-id");buildp.add_argument("--dry-run",action="store_true")
    voice=sub.add_parser("voice");voice.add_argument("action",choices=["test"])
    youtube=sub.add_parser("youtube");youtube.add_argument("action",choices=["auth","upload"]);youtube.add_argument("--job",type=Path)
    launchp=sub.add_parser("launch");launchp.add_argument("--count",type=int,default=2);launchp.add_argument("--quality",choices=["preview","production"],default="production");launchp.add_argument("--tts-provider",default="qwen_clone");launchp.add_argument("--upload",action="store_true")
    topiclab=sub.add_parser("topiclab");topiclab.add_argument("--benchmark",choices=["content_director_v1"],required=True);topiclab.add_argument("--seed",type=int,default=42);topiclab.add_argument("--run-id",default="content-director-v1")
    miner=sub.add_parser("ideaminer");miner.add_argument("--mode",choices=["live","replay"],required=True);miner.add_argument("--profile",default="math_v1");miner.add_argument("--seed",type=int,default=42);miner.add_argument("--max-source-docs",type=int,default=120);miner.add_argument("--max-phenomena",type=int,default=60);miner.add_argument("--run-id")
    bridge=sub.add_parser("mathbridge");bridge.add_argument("--input",type=Path,required=True);bridge.add_argument("--output",type=Path,required=True)
    structured=sub.add_parser("structuredmath");structured.add_argument("--input",type=Path,required=True);structured.add_argument("--output",type=Path,required=True)
    args=parser.parse_args(argv)
    if args.command=="concept":
        value=get_concept(args.concept);print(f"VALID {value.concept_id} {value.canonical_hash()}");return 0
    if args.command=="voice":
        from app.production import voice_test
        print(json.dumps(voice_test(),ensure_ascii=False,indent=2));return 0
    if args.command=="youtube":
        from app.publish.youtube import YouTubePublisher
        publisher=YouTubePublisher()
        if args.action=="auth": publisher.auth();print("AUTH OK")
        else: print(json.dumps(publisher.upload(args.job),ensure_ascii=False,indent=2))
        return 0
    if args.command=="launch":
        from app.production import launch
        rows=launch(args.count,args.quality,args.tts_provider,args.upload);print("CONCEPT\tQA\tVIDEO\tYOUTUBE")
        for row in rows: print(f"{row['concept']}\t{row['qa']}\t{row['video'] or '-'}\t{row['youtube']}")
        return 0
    if args.command=="hooklab":
        value=get_concept(args.concept);recipe=get_recipe(value.recipe_id);hooks=generate_hooks(value,args.seed);out=args.output or ROOT/"jobs"/f"hooklab-{value.slug}-{args.seed}";write_contract(out/"hook_candidates.json",hooks);write_contract(out/"hooks.json",hooks);selected=selected_hook(hooks);write_contract(out/"selected_hook.json",selected);media=render_hook_previews(hooks,out/"hook_previews",scene=recipe.hook_scene_file(),scene_name=recipe.hook_scene_name());manifest={"concept_id":value.concept_id,"recipe_id":recipe.recipe_id,"visual_specs":[recipe.hook_visual_spec(h) for h in hooks],"seed":args.seed,"selected_hook_id":selected.hook_id,"selection_mode":"AUTO_SELECTED_BY_HEURISTIC","heuristics_disclaimer":"Engineering heuristics; not retention prediction.",**media};(out/"hook_lab_manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8");print(json.dumps(manifest,ensure_ascii=False,indent=2));return 0
    if args.command=="topiclab":
        from app.director.topic_lab import run_topic_lab
        result=run_topic_lab(ROOT/"jobs"/f"topiclab-{args.run_id}",args.seed);print(json.dumps({**result,"output":str(result["output"])},ensure_ascii=False,indent=2));return 0
    if args.command=="ideaminer":
        from app.idea_miner.pipeline import run_idea_miner
        requested = Path(args.run_id) if args.run_id else Path(f"idea-miner-{args.mode}-v1-{args.seed}")
        out = requested if requested.is_absolute() else (ROOT / requested if str(requested).startswith("jobs") else ROOT / "jobs" / requested)
        result = run_idea_miner(mode=args.mode, output=out, seed=args.seed, max_source_docs=args.max_source_docs, max_phenomena=args.max_phenomena, profile=args.profile)
        print(json.dumps({**result,"output":str(result["output"])},ensure_ascii=False,indent=2)); return 0
    if args.command=="mathbridge":
        from app.math.backfill import backfill
        result = backfill(args.input if args.input.is_absolute() else ROOT / args.input, args.output if args.output.is_absolute() else ROOT / args.output)
        print(json.dumps(result, ensure_ascii=False, indent=2)); return 0
    if args.command=="structuredmath":
        from app.math.structured_run import run_structured_extraction
        result = run_structured_extraction(args.input if args.input.is_absolute() else ROOT / args.input, args.output if args.output.is_absolute() else ROOT / args.output)
        print(json.dumps(result, ensure_ascii=False, indent=2)); return 0
    result=build(concept_slug=args.concept,hook_id=args.hook,seed=args.seed,quality=args.quality,tts_provider=args.tts_provider,run_id=args.run_id,dry_run=args.dry_run)
    print(f"STATUS: {result['status']}\nFINAL: {result.get('final','not rendered')}\nRUN MANIFEST: {result.get('manifest','not rendered')}\nQA: {result.get('qa','not run')}");return 0
