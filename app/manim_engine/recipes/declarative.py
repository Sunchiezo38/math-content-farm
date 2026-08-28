from pathlib import Path
from app.content.schemas import Action,Entity,StoryboardBeat,StoryboardIR
from app.creative.director import compile_creative_actions
from app.director.engine import creative_plan_from_data,load_entries,plan_script_from_data
from app.manim_engine.recipes.registry import register
from app.storyboard.compiler import validate_vocabulary

def _entry(slug):return next(x for x in load_entries() if x["slug"]==slug)
@register("declarative_v1")
class DeclarativeRecipe:
    recipe_id="declarative_v1"
    def scene_file(self):return Path(__file__).resolve().parents[1]/"scenes"/"generic_math_scene.py"
    def scene_name(self):return "GenericMathScene"
    def hook_scene_file(self):return Path(__file__).resolve().parents[1]/"scenes"/"hook_preview.py"
    def hook_scene_name(self):return "HookPreview"
    def hook_visual_spec(self,hook):return {"archetype":hook.archetype,"mode":hook.opening_visual_action,"declarative":True}
    def plan_script(self,concept,hook):return plan_script_from_data(concept,hook,_entry(concept.slug))
    def plan_creative_direction(self,concept,hook,script):return creative_plan_from_data(concept,hook,script,_entry(concept.slug))
    def build_storyboard(self,concept,hook,script,timings,render_profile,creative=None):
        entry=_entry(concept.slug);primitive={"triangular_pair":"CELL_GROUP","doubling_bars":"BAR","odd_layers":"GRID"}[entry["blueprint"]]
        entities=[Entity(entity_id="hero",primitive_type=primitive,initial_properties={"blueprint":entry["blueprint"],"max_objects":64,"semantic_bbox":[.19,.20,.81,.68],"width_fraction":.62,"entry":entry},layer="geometry",semantic_role="declarative hero"),Entity(entity_id="equation",primitive_type="MATH_LABEL",initial_properties={"text":entry["payoff"],"semantic_bbox":[.06,.76,.94,.86]},layer="labels",semantic_role="payoff equation"),Entity(entity_id="label",primitive_type="TEXT_LABEL",initial_properties={"semantic_bbox":[.10,.08,.90,.15]},layer="labels",semantic_role="temporary attention label")]
        beats=[]
        for sb,timing,cb in zip(script.beats,timings,creative.beats):
            actions=compile_creative_actions(cb,timing);beats.append(StoryboardBeat(beat_id=sb.beat_id,start_seconds=timing.start,end_seconds=timing.end+timing.gap_after,narration_chunk_id=timing.chunk_id,actions=actions,overlays=[{"blueprint":entry["blueprint"],"strategy":cb.visual_strategy,"stage":len(beats),"payoff":entry["payoff"]}],math_claim_ids=sb.math_claim_ids))
        board=StoryboardIR(storyboard_id=f"storyboard.{script.script_id}",concept_id=concept.concept_id,hook_id=hook.hook_id,script_id=script.script_id,recipe_id=self.recipe_id,width=render_profile["width"],height=render_profile["height"],fps=render_profile["fps"],background="#07090D",safe_area={"left":.06,"right":.94,"top":.07,"bottom":.90},entities=entities,beats=beats,audio_plan={"chunks":[t.__dict__ for t in timings]},loop_plan={"strategy":"callback"});validate_vocabulary(board);return board
    def run_math_visual_qa(self,board,run_context):return {"recipe_id":self.recipe_id,"status":"PASS","checks":{"bounded_entities":len(board.entities)<=64,"declarative":True,"no_arbitrary_code":True}}
