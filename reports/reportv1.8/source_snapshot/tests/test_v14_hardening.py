import ast,json
from pathlib import Path

import pytest
from manim import Mobject

from app.content.schemas import Action,Entity,StoryboardBeat,StoryboardIR,write_contract
from app.director.capabilities import route
from app.director.contracts import DeclarativeSceneSpec
from app.director.engine import *
from app.director.scene_specs import load_scene_specs
from app.hooks.generator import generate_hooks,selected_hook
from app.manim_engine.renderer import render
from app.manim_engine.scenes.generic_math_scene import ENTITY_BUILDERS,build_entity
from app.qa.rendered_visual_qa import _measured_bounds
from app.qa.template_similarity import compare_signatures

KNOWN=("triangular_pair","doubling_bars","odd_layers","difference_of_squares")

def test_generic_sources_have_no_blueprint_or_topic_dispatch():
    for path in (Path("app/manim_engine/scenes/generic_math_scene.py"),Path("app/manim_engine/recipes/declarative.py")):
        source=path.read_text(encoding="utf-8").lower()
        assert not any(x in source for x in KNOWN)
        tree=ast.parse(source);assert not any(isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id in {"eval","exec","__import__"} for n in ast.walk(tree))

@pytest.mark.parametrize("kind",sorted(ENTITY_BUILDERS))
def test_entity_factory_builds_every_supported_type(kind):
    geometry={"RECT":{"width":2,"height":1},"SQUARE":{"side":1},"CELL":{"size":1},"GRID":{"rows":2,"columns":2,"cell_size":.5},"BAR":{"length":2,"height":.5},"POINT":{"radius":.1},"SEGMENT":{"start":[-1,0,0],"end":[1,0,0]},"POLYLINE":{"points":[[-1,0],[0,1],[1,0]]},"TEXT":{"text":"data","font_size":36},"MATH_TEXT":{"text":"x=1","font_size":36},"GUIDE":{"start":[-1,0,0],"end":[1,0,0]},"GROUP":{}}[kind]
    assert isinstance(build_entity({"type":kind,"geometry":geometry,"position":[0,0],"style":{}}),Mobject)

def test_unknown_entity_fails_closed():
    with pytest.raises(ValueError):build_entity({"type":"PYTHON_CALLBACK","geometry":{},"position":[0,0],"style":{}})

def test_scene_specs_validate_states_groups_and_actions():
    specs=load_scene_specs();assert len(specs)==4
    assert specs["scene.triangular.v2"].entities[0].states["left"]["position"]
    assert specs["scene.triangular.v2"].groups["proof"]==["stairs","mirror"]
    assert any(x.action_type=="CAMERA_PAN" for x in specs["scene.powers.v2"].actions)

def test_candidates_are_editorially_distinct_and_feature_scored():
    for entry in load_entries():
        ph=contracts(entry)[2];items=generate_candidates(ph,entry)
        assert len({x.hook_promise for x in items})==len({tuple(x.visual_strategy_sequence) for x in items})==3
        assert len({x.explanation_goal for x in items})==len({x.proof_goal for x in items})==3
        assert all("penalties" in x.scores for x in items)
    assert "*index" not in Path("app/director/engine.py").read_text(encoding="utf-8").replace(" ","")

def test_pairwise_tournament_has_every_comparison_and_reasons():
    entry=load_entries()[2];ph=contracts(entry)[2];items=generate_candidates(ph,entry);result=pairwise_tournament(items)
    assert len(result["comparisons"])==3 and sum(result["wins"].values())==3
    assert all(len(x["reasons"])==6 for x in result["comparisons"])

def test_candidate_selection_changes_script_and_creative_plan():
    entry=load_entries()[2];ph=contracts(entry)[2];a,b=generate_candidates(ph,entry)[:2]
    cards=[candidate_to_concept_card(x,ph,entry) for x in (a,b)];plans=[];scripts=[]
    for card in cards:
        hook=selected_hook(generate_hooks(card,42));script=plan_script_from_data(card,hook,entry);scripts.append(script);plans.append(creative_plan_from_data(card,hook,script,entry))
    assert scripts[0].canonical_hash()!=scripts[1].canonical_hash()
    assert plans[0].canonical_hash()!=plans[1].canonical_hash()

def test_router_is_input_derived_and_difference_is_full():
    entries=load_entries();assert all("render_mode" not in e for e in entries)
    diff=next(e for e in entries if e["slug"]=="difference_of_squares")
    assert route(diff["capabilities"],True,True,False)["decision"]=="FULL_RENDER_READY"
    assert route(["GRID_CELLS"],False,True,False)["decision"]=="PLAN_ONLY"
    assert route(["POINTS_AND_SEGMENTS"],True,True,False)["decision"]=="HOOKLAB_READY_ONLY"
    assert route(["UNKNOWN"],True,False,True)["render_path"]=="specialized"

def test_pixel_bounds_ignore_fake_semantic_metadata():
    from PIL import Image,ImageDraw
    image=Image.new("RGB",(200,400),(7,9,13));ImageDraw.Draw(image).rectangle((90,190,110,210),fill="white")
    measured=_measured_bounds(image);assert measured["measured_width_fraction"]<.15

def test_template_similarity_catches_clone_and_accepts_difference():
    a={"actions":["create","move"],"camera":["CAMERA_PAN"],"timing":[2,3],"labels":[1]};b=dict(a);c={"actions":["reveal","highlight","fade_out"],"camera":["CAMERA_ZOOM_IN","CAMERA_RESET"],"timing":[1,4,2],"labels":[]}
    assert compare_signatures("a",a,"b",b)["near_clone"]
    assert not compare_signatures("a",a,"c",c)["near_clone"]

def test_unseen_temporary_data_fixture_renders(tmp_path):
    slug="runtime_three_row_fixture";entity={"entity_id":"runtime_hero","type":"GRID","geometry":{"rows":3,"columns":4,"cell_size":.8,"row_lengths":[2,3,4]},"position":[0,0],"scale":1,"style":{"fill_color":"#53B8FF","fill_opacity":.9,"stroke_color":"#FFFFFF","stroke_width":4},"semantic_role":"hero","group_ids":[],"initial_visibility":False,"intended_bounds":[.2,.25,.8,.7],"states":{}}
    board=StoryboardIR(storyboard_id="storyboard.runtime",concept_id=f"concept.{slug}",hook_id="hook.runtime",script_id="script.runtime",recipe_id="declarative_v1",width=540,height=960,fps=30,background="#07090D",safe_area={"left":.06,"right":.94,"top":.07,"bottom":.9},entities=[Entity(entity_id="runtime_hero",primitive_type="GRID",initial_properties={"scene_entity":entity,"semantic_bbox":[.2,.25,.8,.7]},layer="geometry",semantic_role="hero")],beats=[StoryboardBeat(beat_id="00",start_seconds=0,end_seconds=1.2,narration_chunk_id="none",actions=[Action(action_type="create",entity_id="runtime_hero",start_offset=.05,duration=.7)],overlays=[],math_claim_ids=[])],audio_plan={},loop_plan={})
    storyboard=tmp_path/"storyboard.json";write_contract(storyboard,board);output=tmp_path/"final.mp4";render(Path("app/manim_engine/scenes/generic_math_scene.py"),output,True,storyboard=storyboard,scene_name="GenericMathScene")
    assert output.stat().st_size>1000 and slug not in Path("app/manim_engine/scenes/generic_math_scene.py").read_text(encoding="utf-8")
