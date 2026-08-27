from pathlib import Path

from app.manim_engine.recipes.registry import register
from app.content.schemas import Action, Entity, StoryboardBeat, StoryboardIR
from app.storyboard.compiler import validate_vocabulary

@register("odd_squares_v1")
class OddSquaresRecipe:
    recipe_id = "odd_squares_v1"

    def scene_file(self) -> Path:
        return Path(__file__).resolve().parents[1] / "scenes" / "odd_squares_short.py"

    def scene_name(self) -> str:
        return "OddSquaresShort"

    def hook_scene_file(self) -> Path:
        return Path(__file__).resolve().parents[1] / "scenes" / "hook_preview.py"

    def hook_scene_name(self) -> str:
        return "HookPreview"

    def plan_script(self, concept, hook):
        from app.scripting.planner import plan_script
        return plan_script(concept, hook)

    def hook_visual_spec(self, hook):
        return {"archetype": hook.archetype, "mode": hook.opening_visual_action}

    def build_storyboard(self, concept, hook, script, timings, render_profile):
        entities = [
            Entity(entity_id="square_grid", primitive_type="HeroGeometry", initial_properties={"max_stage": 4, "safe_bbox": [-.72,-.42,.72,.42]}, layer="geometry", semantic_role="primary proof object"),
            Entity(entity_id="grid_guides", primitive_type="FixedGuides", initial_properties={}, layer="guides", semantic_role="cell boundaries"),
            Entity(entity_id="equation", primitive_type="MathLabel", initial_properties={"safe_bbox": [-.9,-.78,.9,-.55]}, layer="labels", semantic_role="displayed equality"),
            Entity(entity_id="active_layer", primitive_type="ProofHighlight", initial_properties={}, layer="proof", semantic_role="new odd layer"),]
        stages=[1,2,3,4,4]; beats=[]
        for plan,timing,stage in zip(script.beats,timings,stages):
            actions=[Action(action_type="create" if stage==1 else "reveal",entity_id="square_grid",start_offset=0,duration=min(.65,timing.duration*.4),params={"stage":stage}),Action(action_type="highlight",entity_id="active_layer",start_offset=min(.55,timing.duration*.25),duration=min(.65,timing.duration*.35),params={"stage":stage})]
            beats.append(StoryboardBeat(beat_id=plan.beat_id,start_seconds=timing.start,end_seconds=timing.end+timing.gap_after,narration_chunk_id=timing.chunk_id,actions=actions,overlays=[{"stage":stage,"equality":f"1 + 3 + 5 + 7 = 4²" if stage==4 else f"Σ нечётных = {stage}²"}],math_claim_ids=plan.math_claim_ids))
        board=StoryboardIR(storyboard_id=f"storyboard.{script.script_id}.v1",concept_id=concept.concept_id,hook_id=hook.hook_id,script_id=script.script_id,recipe_id=self.recipe_id,width=render_profile["width"],height=render_profile["height"],fps=render_profile["fps"],background="#07090D",safe_area={"left":.07,"right":.93,"top":.08,"bottom":.90},entities=entities,beats=beats,audio_plan={"lead_seconds":.15,"chunks":[t.__dict__ for t in timings]},loop_plan={"strategy":concept.loop_strategy,"tail_seconds":.35})
        validate_vocabulary(board); return board

    def run_math_visual_qa(self, board, run_context):
        from app.qa.odd_squares_qa import run_odd_squares_qa
        return {"recipe_id":self.recipe_id,**run_odd_squares_qa()}

    @staticmethod
    def stage_state(n:int)->dict:
        if n<1: raise ValueError("stage must be positive")
        return {"stage":n,"total_cells":n*n,"new_cells":2*n-1,"side_length":n,"equality":f"1 + 3 + 5 + 7 = 4²" if n==4 else f"Σ нечётных = {n}²"}
