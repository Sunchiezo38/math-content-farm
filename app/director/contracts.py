from __future__ import annotations
from typing import Any,Literal
from pydantic import Field
from app.content.schemas import Contract

class TopicSeed(Contract):
    topic_id:str;slug:str;language:str;title:str;domain:str;subdomain:str;audience_floor:str;difficulty_ceiling:str;tags:list[str];desired_content_pillars:list[str];seed:int;status:Literal["curated","draft"]
class SourceRef(Contract):
    source_id:str;title:str;source_type:str;locator:str;license_or_usage_note:str;accessed_or_snapshot_date:str;notes:str=""
class VerifiedFact(Contract):
    fact_id:str;statement:str;source_ref_ids:list[str];confidence:float=Field(ge=0,le=1);verification_type:str
class ResearchPacket(Contract):
    research_id:str;topic_id:str;canonical_name:str;plain_language_summary:str;verified_facts:list[VerifiedFact];candidate_math_claims:list[dict];definitions:list[str];prerequisites:list[str];misconceptions:list[str];surprising_observations:list[str];visual_affordances:list[str];possible_proofs:list[str];source_refs:list[SourceRef];copyright_notes:list[str];uncertainty_notes:list[str];status:Literal["verified","partial"]
class PhenomenonCard(Contract):
    phenomenon_id:str;topic_id:str;research_id:str;one_sentence_phenomenon:str;familiar_anchor:str;surprising_observation:str;central_question:str;visual_mechanism:str;causal_mechanism:str;payoff:str;prerequisite_floor:str;mathematical_depth:str;visualizability:float=Field(ge=0,le=1);silent_explainability:float=Field(ge=0,le=1);proof_compactness:float=Field(ge=0,le=1);novelty_notes:str;source_fact_ids:list[str];candidate_claim_ids:list[str];capability_tags:list[str];risk_flags:list[str];seed:int
class ConceptCandidate(Contract):
    candidate_id:str;phenomenon_id:str;story_archetype:str;working_title:str;hook_promise:str;audience:str;target_duration_seconds:float=Field(gt=5,le=60);knowledge_floor:str;explanation_goal:str;proof_goal:str;visual_strategy_sequence:list[str];suggested_hook_archetypes:list[str];formula_load:float=Field(ge=0,le=1);narration_load:float=Field(ge=0,le=1);visual_complexity:float=Field(ge=0,le=1);capability_requirements:list[str];math_claim_ids:list[str];source_fact_ids:list[str];scores:dict[str,float];reject_reasons:list[str];status:Literal["generated","rejected","plan_ready","hooklab_ready","full_render_ready"];seed:int
class RenderCapability(Contract):
    capability_id:str;supported_primitives:list[str];supported_actions:list[str];supported_visual_strategies:list[str];complexity_score:int=Field(ge=1,le=10);preview_supported:bool;full_render_supported:bool;limitations:list[str]

EntityType=Literal["RECT","SQUARE","CELL","GRID","BAR","POINT","SEGMENT","POLYLINE","TEXT","MATH_TEXT","GUIDE","GROUP"]
class DeclarativeEntitySpec(Contract):
    entity_id:str;type:EntityType;geometry:dict[str,Any];position:list[float]=Field(min_length=2,max_length=3);scale:float=Field(default=1,gt=0,le=5);style:dict[str,Any];semantic_role:str;group_ids:list[str]=Field(default_factory=list);initial_visibility:bool=True;intended_bounds:list[float]=Field(min_length=4,max_length=4);states:dict[str,dict[str,Any]]=Field(default_factory=dict)
class DeclarativeActionSpec(Contract):
    beat:int=Field(ge=0,le=8);action_type:Literal["create","reveal","fade_in","fade_out","move","scale","transform","highlight","set_value","pulse","recolor","assemble","decompose","CAMERA_FOCUS","CAMERA_ZOOM_IN","CAMERA_ZOOM_OUT","CAMERA_PAN","CAMERA_RESET"];entity_id:str;relative_start:float=Field(ge=0,le=1);duration:float=Field(gt=0,le=2.2);params:dict[str,Any]=Field(default_factory=dict)
class DeclarativeSceneSpec(Contract):
    scene_spec_id:str;concept_id:str;entities:list[DeclarativeEntitySpec]=Field(max_length=64);groups:dict[str,list[str]]=Field(default_factory=dict);initial_camera:dict[str,Any];constraints:dict[str,Any];formulas:list[dict[str,Any]];actions:list[DeclarativeActionSpec];metadata:dict[str,Any]=Field(default_factory=dict)
