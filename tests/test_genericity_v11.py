from pathlib import Path

from app.content.catalog import get_concept
from app.hooks.generator import generate_hooks, selected_hook
from app.manim_engine.recipes import get_recipe
from app.scripting.planner import plan_script
from app.storyboard.timing import resolve_timing


def test_generic_build_has_no_concept_specific_names():
    source=Path("app/pipeline/build.py").read_text(encoding="utf-8").lower()
    assert "odd_square" not in source and "oddsquares" not in source


def test_generic_compiler_has_no_concept_entities_or_stages():
    source=Path("app/storyboard/compiler.py").read_text(encoding="utf-8").lower()
    assert "square_grid" not in source and "stages" not in source


def test_recipe_builds_its_entity_graph():
    concept=get_concept("sum_odd_numbers_square");hook=selected_hook(generate_hooks(concept,42));script=plan_script(concept,hook)
    timings=resolve_timing(script,{b.beat_id:1 for b in script.beats})
    board=get_recipe(concept.recipe_id).build_storyboard(concept,hook,script,timings,{"width":540,"height":960,"fps":30})
    assert board.recipe_id==concept.recipe_id and {e.entity_id for e in board.entities}=={"square_grid","grid_guides","equation","active_layer","hook_title","layer_count"}
