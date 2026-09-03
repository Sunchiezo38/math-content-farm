import json
from fractions import Fraction
from pathlib import Path

import pytest

from app.content.catalog import get_claims,get_concept
from app.content.schemas import ConceptCard
from app.hooks.generator import generate_hooks,selected_hook
from app.math.registry import REGISTRY,verify_claims
from app.manim_engine.recipes import get_recipe
from app.pipeline.build import build


def geometric(): return get_concept("geometric_series_half")

def test_registry_resolves_geometric_series_half():
    assert get_recipe(geometric().recipe_id).scene_name()=="GeometricSeriesHalfShort"

def test_generic_build_imports_no_geometric_recipe():
    source=Path("app/pipeline/build.py").read_text(encoding="utf-8")
    assert "GeometricSeriesHalfRecipe" not in source and "geometric_series_half" not in source

def test_concept_roundtrip_and_deterministic_hooks():
    concept=geometric();assert ConceptCard.model_validate_json(concept.model_dump_json())==concept
    assert len(generate_hooks(concept,42))==5 and generate_hooks(concept,42)==generate_hooks(concept,42)

def test_exact_fraction_partial_sum_and_remainder():
    for n in range(1,65):
        assert sum((Fraction(1,2**k) for k in range(1,n+1)),Fraction())==1-Fraction(1,2**n)
        assert get_recipe(geometric().recipe_id).stage_state(n)["remaining_area"]==Fraction(1,2**n)

def test_limit_evidence_is_monotone_and_honest():
    records=verify_claims(get_claims(geometric().concept_id));limit=next(x for x in records if x["claim_id"]=="geometric_half_limit")
    assert limit["evidence"]["strictly_decreasing"] and "theorem" in limit["evidence"] and "sanity only" in limit["sample_domain"]

def test_forced_blocking_failure_prevents_build():
    old=REGISTRY["verify_geometric_half_sum"];REGISTRY["verify_geometric_half_sum"]=lambda c:{"status":"FAIL","sample_domain":"forced","expected":"exact","actual":"failure","max_error":1,"evidence":[]}
    try:
        with pytest.raises(RuntimeError,match="blocking"): build(concept_slug="geometric_series_half",tts_provider="mock",run_id="pytest-geometric-blocked",dry_run=True)
    finally:REGISTRY["verify_geometric_half_sum"]=old

def test_storyboard_ir_actions_and_recipe_qa():
    concept=geometric();recipe=get_recipe(concept.recipe_id);hook=selected_hook(generate_hooks(concept,42));script=recipe.plan_script(concept,hook)
    from app.storyboard.timing import resolve_timing
    board=recipe.build_storyboard(concept,hook,script,resolve_timing(script,{b.beat_id:1.5 for b in script.beats}),{"width":540,"height":960,"fps":30})
    assert board.recipe_id==concept.recipe_id and recipe.run_math_visual_qa(board,{})["status"]=="PASS"
    assert {"create","reveal","fade_in","fade_out","highlight","set_value","transform","pulse"}<={a.action_type for b in board.beats for a in b.actions}

def test_geometric_preview_artifacts_when_checkpoint_exists():
    job=Path("jobs/geometric-series-half-checkpoint")
    if job.exists():
        trace=json.loads((job/"qa/storyboard_render_trace.json").read_text(encoding="utf-8"))
        assert trace["actions"] and all(x["status"]=="EXECUTED" for x in trace["actions"])
        assert (job/"render/final.mp4").stat().st_size>0

def test_hook_previews_materially_differ_when_checkpoint_exists():
    metrics=Path("jobs/hooklab-geometric-series-half-checkpoint/hook_previews/hook_preview_difference_metrics.json")
    if metrics.exists():
        data=json.loads(metrics.read_text(encoding="utf-8"));assert data["all_distinct"] and sum(x["mean_absolute_difference"]>1 for x in data["pairs"])>=4

def test_odd_squares_preview_regression_when_checkpoint_exists():
    final=Path("jobs/odd-squares-genericity-checkpoint/render/final.mp4")
    if final.exists():assert final.stat().st_size>0
