import json
from pathlib import Path
import pytest
from pydantic import ValidationError
from app.content.catalog import get_concept
from app.creative.director import DEFAULT_POLICY,redundancy_score,semantic_event_timeline,validate_creative_plan
from app.creative.schemas import CreativeCameraAction,CreativeDirectionPlan,CreativeVisualEvent,MEANINGFUL_EVENT_TYPES,SUPPORTED_CAMERA_ACTIONS,SUPPORTED_VISUAL_STRATEGIES
from app.hooks.generator import generate_hooks,selected_hook
from app.manim_engine.recipes import get_recipe
from app.storyboard.timing import resolve_timing

def bundle(slug):
    concept=get_concept(slug);recipe=get_recipe(concept.recipe_id);hook=selected_hook(generate_hooks(concept,42));script=recipe.plan_script(concept,hook);plan=recipe.plan_creative_direction(concept,hook,script);return concept,recipe,hook,script,plan
def test_creative_plan_roundtrip_and_hash():
    plan=bundle("sum_odd_numbers_square")[-1];copy=CreativeDirectionPlan.model_validate_json(plan.model_dump_json());assert copy==plan and copy.canonical_hash()==plan.canonical_hash()
def test_creative_plans_are_deterministic():
    assert bundle("geometric_series_half")[-1]==bundle("geometric_series_half")[-1]
def test_exact_controlled_strategy_vocabulary():
    assert len(SUPPORTED_VISUAL_STRATEGIES)==12 and {"ASSEMBLE","ZOOM_INTO_PATTERN","PAYOFF_TRANSFORM"}<=SUPPORTED_VISUAL_STRATEGIES
def test_unsupported_strategy_fails_fast():
    plan=bundle("sum_odd_numbers_square")[-1].model_dump();plan["beats"][0]["visual_strategy"]="SHIMMER_FOREVER"
    with pytest.raises(ValidationError):CreativeDirectionPlan.model_validate(plan)
def test_camera_vocabulary_and_validation():
    assert len(SUPPORTED_CAMERA_ACTIONS)==5
    with pytest.raises(ValidationError):CreativeCameraAction(action_type="ORBIT_3D",target="hero",relative_start=0,duration_hint=1)
def test_meaningful_event_taxonomy_rejects_micro_motion():
    assert "PIXEL_DRIFT" not in MEANINGFUL_EVENT_TYPES
    with pytest.raises(ValidationError):CreativeVisualEvent(event_id="x",event_type="SHIMMER",target_entities=["x"],purpose="decorative",relative_start=0,duration_hint=.2,must_be_visible_without_audio=False,semantic_importance=1)
def test_formula_timing_has_visual_preconditions():
    plan=bundle("geometric_series_half")[-1];bad=plan.model_copy(deep=True);bad.formula_policy[0]=bad.formula_policy[0].model_copy(update={"visual_precondition":""})
    with pytest.raises(ValueError,match="visual precondition"):validate_creative_plan(bad)
def test_russian_redundancy_heuristic():
    assert redundancy_score("остаток каждый раз уменьшается вдвое","остаток каждый раз уменьшается вдвое")>0.9
    assert redundancy_score("почему это происходит","rₙ = 1/2ⁿ")<.3
def test_hardened_static_policy():
    assert DEFAULT_POLICY["static_fail_seconds"]==2.2 and DEFAULT_POLICY["static_warning_seconds"]==1.5
def test_first_events_and_strong_events_are_early():
    for slug in ("sum_odd_numbers_square","geometric_series_half"):
        _,recipe,hook,script,plan=bundle(slug);times=resolve_timing(script,{b.beat_id:2 for b in script.beats});timeline=semantic_event_timeline(plan,{t.chunk_id:(t.start,t.end) for t in times});assert timeline[0]["time"]<.8 and min(x["time"] for x in timeline if x["importance"]==5)<5
def test_creative_event_changes_compiled_storyboard():
    concept,recipe,hook,script,plan=bundle("sum_odd_numbers_square");timings=resolve_timing(script,{b.beat_id:2 for b in script.beats});a=recipe.build_storyboard(concept,hook,script,timings,{"width":540,"height":960,"fps":30},plan);changed=plan.model_copy(deep=True);changed.beats[0].visual_events[1].params["scale"]=1.7;b=recipe.build_storyboard(concept,hook,script,timings,{"width":540,"height":960,"fps":30},changed);assert a.canonical_hash()!=b.canonical_hash()
def test_both_benchmark_creative_compiles_and_camera_actions_enter_ir():
    for slug in ("sum_odd_numbers_square","geometric_series_half"):
        concept,recipe,hook,script,plan=bundle(slug);timings=resolve_timing(script,{b.beat_id:2 for b in script.beats});board=recipe.build_storyboard(concept,hook,script,timings,{"width":540,"height":960,"fps":30},plan);assert any(a.action_type.startswith("CAMERA_") for b in board.beats for a in b.actions)
def test_generic_creative_modules_contain_no_benchmark_copy():
    text="".join(p.read_text(encoding="utf-8").casefold() for p in Path("app/creative").glob("*.py"));assert "odd_squares" not in text and "geometric_series_half" not in text and "нечётн" not in text
def test_trace_and_lineage_when_report_exists():
    report=Path("reports/reportv1.2")
    if (report/"BRANCH_HEAD_SHA.txt").exists():
        assert (report/"BRANCH_HEAD_SHA.txt").read_text().strip()==json.loads((report/"qa/lineage_check.txt").read_text())["actual_head"]
        for slug in ("odd_squares","geometric_series_half"):
            trace=json.loads((report/f"qa/{slug}/creative_direction_trace.json").read_text());assert trace["status"]=="PASS" and all(x["trace_complete"] for x in trace["mappings"])
