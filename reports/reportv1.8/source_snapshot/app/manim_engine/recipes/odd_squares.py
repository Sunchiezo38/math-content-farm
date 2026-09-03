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

    def plan_creative_direction(self,concept,hook,script):
        from app.manim_engine.recipes.creative_plans import odd_squares_plan
        return odd_squares_plan(concept,hook,script)

    def hook_visual_spec(self, hook):
        return {"archetype": hook.archetype, "mode": hook.opening_visual_action}

    def build_storyboard(self, concept, hook, script, timings, render_profile, creative=None):
        entities = [
            Entity(entity_id="square_grid", primitive_type="HeroGeometry", initial_properties={"max_stage": 4, "safe_bbox": [-.72,-.42,.72,.42], "semantic_bbox":[.20,.25,.80,.70], "width_fraction":.60}, layer="geometry", semantic_role="primary proof object"),
            Entity(entity_id="grid_guides", primitive_type="FixedGuides", initial_properties={}, layer="guides", semantic_role="cell boundaries"),
            Entity(entity_id="equation", primitive_type="MathLabel", initial_properties={"safe_bbox": [-.9,-.78,.9,-.55], "semantic_bbox":[.08,.76,.92,.86]}, layer="labels", semantic_role="displayed equality"),
            Entity(entity_id="active_layer", primitive_type="ProofHighlight", initial_properties={"semantic_bbox":[.18,.23,.82,.72]}, layer="proof", semantic_role="new odd layer"),
            Entity(entity_id="hook_title", primitive_type="MathLabel", initial_properties={"semantic_bbox":[.10,.08,.90,.14]}, layer="labels", semantic_role="temporary hook title"),
            Entity(entity_id="layer_count", primitive_type="MathLabel", initial_properties={"semantic_bbox":[.73,.29,.88,.62]}, layer="labels", semantic_role="active L-layer count"),]
        stages=[1,2,3,4,4]; beats=[]
        for plan,timing,stage in zip(script.beats,timings,stages):
            actions=[Action(action_type="create" if stage==1 else "reveal",entity_id="square_grid",start_offset=0,duration=min(.65,timing.duration*.4),params={"stage":stage}),Action(action_type="highlight",entity_id="active_layer",start_offset=min(.55,timing.duration*.25),duration=min(.65,timing.duration*.35),params={"stage":stage})]
            if stage>1: actions.append(Action(action_type="set_value",entity_id="layer_count",start_offset=min(.75,timing.duration*.35),duration=min(.35,timing.duration*.2),params={"value":2*stage-1}))
            if plan.role=="setup": actions.append(Action(action_type="fade_out",entity_id="hook_title",start_offset=0,duration=min(.3,timing.duration*.2)))
            cb=next((x for x in creative.beats if x.beat_id==plan.beat_id),None) if creative else None
            if cb:
                from app.creative.director import compile_creative_actions
                actions.extend(compile_creative_actions(cb,timing))
            beats.append(StoryboardBeat(beat_id=plan.beat_id,start_seconds=timing.start,end_seconds=timing.end+timing.gap_after,narration_chunk_id=timing.chunk_id,actions=actions,overlays=[{"stage":stage,"equality":f"1 + 3 + 5 + 7 = 4²" if stage==4 else f"Σ нечётных = {stage}²","creative_strategy":cb.visual_strategy if cb else None,"creative_events":[e.event_id for e in cb.visual_events] if cb else []}],math_claim_ids=plan.math_claim_ids))
        board=StoryboardIR(storyboard_id=f"storyboard.{script.script_id}.v1",concept_id=concept.concept_id,hook_id=hook.hook_id,script_id=script.script_id,recipe_id=self.recipe_id,width=render_profile["width"],height=render_profile["height"],fps=render_profile["fps"],background="#07090D",safe_area={"left":.07,"right":.93,"top":.08,"bottom":.90},entities=entities,beats=beats,audio_plan={"lead_seconds":.15,"chunks":[t.__dict__ for t in timings]},loop_plan={"strategy":concept.loop_strategy,"tail_seconds":.35})
        validate_vocabulary(board); return board

    def run_math_visual_qa(self, board, run_context):
        from app.qa.odd_squares_qa import run_odd_squares_qa
        result=run_odd_squares_qa();actions=[a for b in board.beats for a in b.actions]
        result["checks"].update({"hero_width":next(e for e in board.entities if e.entity_id=="square_grid").initial_properties["width_fraction"]>=.45,
                                 "temporary_title":any(a.entity_id=="hook_title" and a.action_type=="fade_out" for a in actions),
                                 "layer_counts":{a.params.get("value") for a in actions if a.entity_id=="layer_count"}>={3,5,7}})
        result["status"]="PASS" if all(result["checks"].values()) else "FAIL";return {"recipe_id":self.recipe_id,**result}

    @staticmethod
    def stage_state(n:int)->dict:
        if n<1: raise ValueError("stage must be positive")
        return {"stage":n,"total_cells":n*n,"new_cells":2*n-1,"side_length":n,"equality":f"1 + 3 + 5 + 7 = 4²" if n==4 else f"Σ нечётных = {n}²"}
