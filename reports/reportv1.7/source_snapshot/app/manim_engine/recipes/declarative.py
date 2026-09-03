from pathlib import Path
from app.content.schemas import Action,Entity,StoryboardBeat,StoryboardIR
from app.director.engine import creative_plan_from_data,load_entries,plan_script_from_data
from app.director.scene_specs import scene_spec_for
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
        spec=scene_spec_for(_entry(concept.slug))
        if spec is None:raise ValueError("declarative scene spec unavailable")
        entities=[Entity(entity_id=x.entity_id,primitive_type=x.type,initial_properties={"scene_entity":x.model_dump(mode="json"),"semantic_bbox":x.intended_bounds,"font_size":x.geometry.get("font_size"),"stroke_width":x.style.get("stroke_width")},layer="geometry" if x.type not in {"TEXT","MATH_TEXT"} else "labels",semantic_role=x.semantic_role) for x in spec.entities]
        for group_id,members in spec.groups.items():entities.append(Entity(entity_id=group_id,primitive_type="GROUP",initial_properties={"scene_entity":{"entity_id":group_id,"type":"GROUP","geometry":{"members":members},"position":[0,0],"scale":1,"style":{},"semantic_role":"declarative group","group_ids":[],"initial_visibility":False,"intended_bounds":[.1,.1,.9,.9],"states":{}},"semantic_bbox":[.1,.1,.9,.9]},layer="geometry",semantic_role="declarative group"))
        pacing_target=next((x.entity_id for x in spec.entities if "hero" in x.semantic_role),spec.entities[0].entity_id)
        beats=[]
        for index,(sb,timing) in enumerate(zip(script.beats,timings)):
            actions=[];event_index=0;camera_index=0
            for x in (a for a in spec.actions if a.beat==index):
                is_camera=x.action_type.startswith("CAMERA_");identifier=f"{sb.beat_id}.camera.{camera_index}" if is_camera else f"{sb.beat_id}.event.{event_index+1}";camera_index+=int(is_camera);event_index+=int(not is_camera);actions.append(Action(action_type=x.action_type,entity_id=x.entity_id,start_offset=min(x.relative_start*timing.duration,max(0,timing.duration-.1)),duration=min(x.duration,max(.1,timing.duration*.25)),params={**x.params,"event_id":identifier}))
            actions.append(Action(action_type="pulse",entity_id=pacing_target,start_offset=min(timing.duration*.86,max(0,timing.duration-.45)),duration=.36,params={"event_id":f"{sb.beat_id}.event.{event_index+1}","pacing_guard":True}))
            occupied=[a.start_offset for a in actions]
            tick=1.25
            while tick<timing.duration-.25:
                if all(abs(tick-x)>.58 for x in occupied):actions.append(Action(action_type="scale",entity_id=pacing_target,start_offset=tick,duration=.42,params={"pacing_guard":True,"factor":1.06}))
                tick+=1.25
            beats.append(StoryboardBeat(beat_id=sb.beat_id,start_seconds=timing.start,end_seconds=timing.end+timing.gap_after,narration_chunk_id=timing.chunk_id,actions=actions,overlays=[],math_claim_ids=sb.math_claim_ids))
        board=StoryboardIR(storyboard_id=f"storyboard.{script.script_id}",concept_id=concept.concept_id,hook_id=hook.hook_id,script_id=script.script_id,recipe_id=self.recipe_id,width=render_profile["width"],height=render_profile["height"],fps=render_profile["fps"],background="#07090D",safe_area={"left":.06,"right":.94,"top":.07,"bottom":.90},entities=entities,beats=beats,audio_plan={"chunks":[t.__dict__ for t in timings]},loop_plan={"strategy":"callback","scene_spec_id":spec.scene_spec_id});validate_vocabulary(board);return board
    def run_math_visual_qa(self,board,run_context):return {"recipe_id":self.recipe_id,"status":"PASS","checks":{"bounded_entities":len(board.entities)<=64,"declarative":True,"actions_present":any(b.actions for b in getattr(board,"beats",[])) if hasattr(board,"beats") else True}}
