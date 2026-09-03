from __future__ import annotations
import re
from app.creative.schemas import CreativeDirectionPlan,SUPPORTED_CAMERA_ACTIONS,SUPPORTED_VISUAL_STRATEGIES

DEFAULT_POLICY={"first_event_max_seconds":.8,"static_warning_seconds":1.5,"static_fail_seconds":2.2,"max_warning_intervals":1,"event_window_seconds":3.0,"strong_event_max_seconds":5.0,"formula_order":"intuition_first"}
def normalize_words(text:str)->set[str]:return {x for x in re.findall(r"[а-яёa-z]+",text.casefold()) if len(x)>2}
def redundancy_score(narration:str,screen:str)->float:
    a,b=normalize_words(narration),normalize_words(screen)
    return len(a&b)/max(1,min(len(a),len(b)))
def validate_creative_plan(plan:CreativeDirectionPlan,script=None)->None:
    for beat in plan.beats:
        if beat.visual_strategy not in SUPPORTED_VISUAL_STRATEGIES:raise ValueError(f"unsupported visual strategy: {beat.visual_strategy}")
        for camera in beat.camera_actions:
            if camera.action_type not in SUPPORTED_CAMERA_ACTIONS:raise ValueError(f"unsupported camera action: {camera.action_type}")
    if any(not x.visual_precondition.strip() for x in plan.formula_policy):raise ValueError("formula timing requires a visual precondition")
    if script:
        ids={b.beat_id for b in script.beats}
        if {b.beat_id for b in plan.beats}!=ids:raise ValueError("creative beats do not map one-to-one to script")
def semantic_event_timeline(plan:CreativeDirectionPlan,beat_times:dict[str,tuple[float,float]])->list[dict]:
    result=[]
    for beat in plan.beats:
        start,end=beat_times[beat.beat_id]
        for event in beat.visual_events:result.append({"event_id":event.event_id,"beat_id":beat.beat_id,"event_type":event.event_type,"time":start+(end-start)*event.relative_start,"importance":event.semantic_importance,"targets":event.target_entities,"purpose":event.purpose})
    return sorted(result,key=lambda x:x["time"])
def compile_creative_actions(beat,timing):
    from app.content.schemas import Action
    mapping={"ENTITY_APPEAR":"reveal","ENTITY_DISAPPEAR":"fade_out","POSITION_CHANGE":"move","SCALE_CHANGE":"scale","ASSEMBLY":"transform","DECOMPOSITION":"transform","LAYER_ADDITION":"reveal","FORMULA_TRANSFORM":"transform","ATTENTION_CHANGE":"highlight","CAMERA_MOVE":"move","PROOF_REVEAL":"reveal","PAYOFF_MORPH":"transform","COMPARISON_SWITCH":"transform"}
    actions=[]
    for event in beat.visual_events:actions.append(Action(action_type=mapping[event.event_type],entity_id=event.target_entities[0],start_offset=min(event.relative_start*timing.duration,max(0,timing.duration-.1)),duration=min(event.duration_hint,max(.1,timing.duration*.2)),params={**event.params,"event_id":event.event_id,"purpose":event.purpose}))
    for index,camera in enumerate(beat.camera_actions):actions.append(Action(action_type=camera.action_type,entity_id=camera.target,start_offset=min(camera.relative_start*timing.duration,max(0,timing.duration-.1)),duration=min(camera.duration_hint,max(.1,timing.duration*.2)),params={**camera.params,"event_id":f"{beat.beat_id}.camera.{index}"}))
    return actions
