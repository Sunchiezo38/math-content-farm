from __future__ import annotations
from typing import Any,Literal
from pydantic import Field,model_validator
from app.content.schemas import Contract

VisualStrategy=Literal["ASSEMBLE","DECOMPOSE","ACCUMULATE","ZOOM_INTO_PATTERN","ZOOM_OUT_REVEAL","PREDICT_THEN_REVEAL","COMPARE","COUNTEREXAMPLE","TRACK_INVARIANT","TRANSFORM_PROOF","ESCALATE_SEQUENCE","PAYOFF_TRANSFORM"]
EventType=Literal["ENTITY_APPEAR","ENTITY_DISAPPEAR","POSITION_CHANGE","SCALE_CHANGE","ASSEMBLY","DECOMPOSITION","LAYER_ADDITION","FORMULA_TRANSFORM","ATTENTION_CHANGE","CAMERA_MOVE","PROOF_REVEAL","PAYOFF_MORPH","COMPARISON_SWITCH"]
CameraActionType=Literal["CAMERA_FOCUS","CAMERA_ZOOM_IN","CAMERA_ZOOM_OUT","CAMERA_PAN","CAMERA_RESET"]
NarrationRelationship=Literal["COMPLEMENT","EXPLAIN_CAUSE","LABEL_RESULT","ASK_PREDICTION","SILENCE_FOR_VISUAL","FORMALIZE","CALLBACK"]
FormulaRole=Literal["evidence","compression","generalization","payoff"]

class CreativeVisualEvent(Contract):
    event_id:str;event_type:EventType;target_entities:list[str];purpose:str;relative_start:float=Field(ge=0,le=1);duration_hint:float=Field(gt=0);params:dict[str,Any]=Field(default_factory=dict);must_be_visible_without_audio:bool;semantic_importance:int=Field(ge=1,le=5)
class CreativeCameraAction(Contract):
    action_type:CameraActionType;target:str;relative_start:float=Field(ge=0,le=1);duration_hint:float=Field(gt=0);params:dict[str,Any]=Field(default_factory=dict)
class FormulaDisplayRule(Contract):
    formula_id:str;spoken_or_silent:Literal["spoken","silent","complementary"];first_visible_time:float=Field(ge=0);explanation_time:float=Field(ge=0);visual_precondition:str;maximum_screen_duration:float=Field(gt=0);role:FormulaRole;formula_text:str
class CreativeBeat(Contract):
    beat_id:str;emotional_role:str;attention_target:str;visual_strategy:VisualStrategy;entry_state:str;visual_events:list[CreativeVisualEvent];camera_actions:list[CreativeCameraAction];narration_visual_relationship:NarrationRelationship;formula_strategy:str;silence_allowance_seconds:float=Field(ge=0);max_hold_seconds:float=Field(gt=0,le=2.2);minimum_meaningful_events:int=Field(gt=0);transition_out:str;payoff_dependency:str|None=None
    @model_validator(mode="after")
    def event_budget(self):
        if len(self.visual_events)<self.minimum_meaningful_events:raise ValueError("creative beat misses meaningful event budget")
        return self
class CreativeDirectionPlan(Contract):
    schema_version:str="1.0";creative_plan_id:str;concept_id:str;hook_id:str;script_id:str;creative_profile:str;global_rules:dict[str,Any];beats:list[CreativeBeat];pacing_metrics:dict[str,float];formula_policy:list[FormulaDisplayRule];camera_policy:dict[str,Any];payoff_policy:dict[str,Any];seed:int

SUPPORTED_VISUAL_STRATEGIES={"ASSEMBLE","DECOMPOSE","ACCUMULATE","ZOOM_INTO_PATTERN","ZOOM_OUT_REVEAL","PREDICT_THEN_REVEAL","COMPARE","COUNTEREXAMPLE","TRACK_INVARIANT","TRANSFORM_PROOF","ESCALATE_SEQUENCE","PAYOFF_TRANSFORM"}
SUPPORTED_CAMERA_ACTIONS={"CAMERA_FOCUS","CAMERA_ZOOM_IN","CAMERA_ZOOM_OUT","CAMERA_PAN","CAMERA_RESET"}
MEANINGFUL_EVENT_TYPES={"ENTITY_APPEAR","ENTITY_DISAPPEAR","POSITION_CHANGE","SCALE_CHANGE","ASSEMBLY","DECOMPOSITION","LAYER_ADDITION","FORMULA_TRANSFORM","ATTENTION_CHANGE","CAMERA_MOVE","PROOF_REVEAL","PAYOFF_MORPH","COMPARISON_SWITCH"}
