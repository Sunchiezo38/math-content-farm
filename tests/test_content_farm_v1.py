import json
from pathlib import Path
import pytest
from app.audio.mock import MockTTSProvider
from app.compositor.ffmpeg import composition_command
from app.content.catalog import get_claims,get_concept
from app.content.schemas import Action,ConceptCard,PerformanceRecord
from app.hooks.generator import generate_hooks,selected_hook
from app.math.registry import REGISTRY,verify_claims
from app.pipeline.build import build
from app.pipeline.manifests import artifact_hashes
from app.qa.odd_squares_qa import run_odd_squares_qa
from app.qa.storyboard_qa import run_storyboard_qa
from app.scripting.planner import plan_script
from app.storyboard.compiler import validate_vocabulary
from app.storyboard.timing import resolve_timing

def test_concept_roundtrip_and_hash():
    c=get_concept("sum_odd_numbers_square"); copy=ConceptCard.model_validate_json(c.model_dump_json());assert copy==c;assert copy.canonical_hash()==c.canonical_hash()
def test_hooks_and_script_are_deterministic():
    c=get_concept("sum_odd_numbers_square");a=generate_hooks(c,42);b=generate_hooks(c,42);assert a==b and len(a)==5;assert plan_script(c,selected_hook(a))==plan_script(c,selected_hook(b))
def test_exact_identity_registry():
    records=verify_claims(get_claims(get_concept("sum_odd_numbers_square").concept_id));assert all(x["status"]=="PASS" and x["max_error"]==0 for x in records)
def test_missing_verifier_and_blocking_failure_stop():
    claim=get_claims(get_concept("sum_odd_numbers_square").concept_id)[0].model_copy(update={"verifier_id":"missing"})
    with pytest.raises(RuntimeError,match="missing verifier"):verify_claims([claim])
    old=REGISTRY["verify_odd_sum"];REGISTRY["verify_odd_sum"]=lambda c:{"status":"FAIL","sample_domain":"x","expected":"x","actual":"y","max_error":1,"evidence":[]}
    try:
        with pytest.raises(RuntimeError,match="blocking"):verify_claims(get_claims(claim.concept_id)[:1])
    finally:REGISTRY["verify_odd_sum"]=old
def test_timing_storyboard_and_safe_area_qa():
    c=get_concept("sum_odd_numbers_square");h=selected_hook(generate_hooks(c,42));s=plan_script(c,h);d={b.beat_id:1.25 for b in s.beats};t=resolve_timing(s,d);assert t[1].start==pytest.approx(1.25+.15+s.beats[0].optional_pause_after_seconds)
    from app.manim_engine.recipes import get_recipe
    board=get_recipe(c.recipe_id).build_storyboard(c,h,s,t,{"width":540,"height":960,"fps":30});assert run_storyboard_qa(board,s)["status"]=="PASS"
def test_unsupported_action_fails_fast():
    from app.manim_engine.recipes import get_recipe
    c=get_concept("sum_odd_numbers_square");h=selected_hook(generate_hooks(c,42));s=plan_script(c,h);b=get_recipe(c.recipe_id).build_storyboard(c,h,s,resolve_timing(s,{x.beat_id:1 for x in s.beats}),{"width":540,"height":960,"fps":30});b.beats[0].actions.append(Action(action_type="teleport",entity_id="square_grid",start_offset=0,duration=1))
    with pytest.raises(ValueError,match="unsupported action"):validate_vocabulary(b)
def test_mock_tts_metadata_deterministic(tmp_path):
    p=MockTTSProvider();a=p.synthesize("тест",tmp_path/"a.wav",seed=2);b=p.synthesize("тест",tmp_path/"b.wav",seed=2);assert a.metadata==b.metadata;assert (tmp_path/"a.wav").read_bytes()==(tmp_path/"b.wav").read_bytes()
def test_performance_nullable():
    r=PerformanceRecord(performance_id="p1",concept_id="c",hook_id="h",script_id="s",storyboard_id="b",render_run_id="r",platform="youtube",source="manual");assert r.views is None
def test_recipe_specific_qa():assert run_odd_squares_qa()["status"]=="PASS"
def test_ffmpeg_command_and_artifact_hashes(tmp_path):
    cmd=composition_command(Path("raw.mp4"),Path("a.wav"),Path("out.mp4"));assert "libx264" in cmd and "aac" in cmd
    (tmp_path/"x").write_text("x");assert artifact_hashes(tmp_path)["x"]=="2d711642b726b04401627ca9fbac32f5c8530fb1903cc4db02258717921a4881"
def test_cli_dry_run_smoke():
    result=build(concept_slug="sum_odd_numbers_square",quality="preview",tts_provider="mock",run_id="pytest-dry-run",dry_run=True);assert result["status"]=="DRY_RUN"
def test_reuleaux_scene_import_regression():
    from app.manim_engine.scenes.reuleaux_short import ReuleauxShort
    from app.manim_engine.reuleaux_geometry import support_width
    assert ReuleauxShort and support_width(0)>0
