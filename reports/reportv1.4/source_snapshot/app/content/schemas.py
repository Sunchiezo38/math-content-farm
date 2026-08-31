from __future__ import annotations

import hashlib
import json
from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid")
    schema_version: str = "1.0"

    def canonical_dict(self) -> dict[str, Any]:
        return self.model_dump(mode="json", exclude_none=False)

    def canonical_json(self) -> str:
        return json.dumps(self.canonical_dict(), ensure_ascii=False, sort_keys=True, separators=(",", ":"))

    def canonical_hash(self) -> str:
        return hashlib.sha256(self.canonical_json().encode("utf-8")).hexdigest()


class HookMaterial(Contract):
    familiar_object: str
    surprising_claim: str
    central_question: str
    mechanism_hint: str
    visual_payoff: str
    pattern_sequence: str
    forbidden_phrases: list[str] = Field(default_factory=list)


class ConceptCard(Contract):
    concept_id: str
    slug: str
    language: str
    title: str
    one_sentence_idea: str
    audience: str
    difficulty: str
    target_duration_seconds: float = Field(gt=0)
    topic_tags: list[str]
    visual_affordances: list[str]
    hook_archetypes_allowed: list[str]
    canonical_claim_ids: list[str]
    math_verifier_ids: list[str]
    preferred_primitive_tags: list[str]
    recipe_id: str
    loop_strategy: str
    narration_style: str
    source_notes: str
    status: Literal["draft", "verified", "production"]
    seed: int
    hook_material: HookMaterial


class HookCandidate(Contract):
    hook_id: str
    concept_id: str
    archetype: str
    spoken_hook: str
    on_screen_text: str
    opening_visual_action: str
    visual_question: str
    payoff_promise: str
    first_frame_description: str
    target_hook_duration_seconds: float = Field(gt=0)
    required_entities: list[str]
    required_actions: list[str]
    heuristic_scores: dict[str, float]
    rejection_reasons: list[str] = Field(default_factory=list)
    seed: int


class ScriptBeat(Contract):
    beat_id: str
    role: Literal["hook", "setup", "mechanism", "proof", "payoff", "loop"]
    narration_text: str
    math_claim_ids: list[str]
    visual_intents: list[str]
    target_min_seconds: float = Field(gt=0)
    target_max_seconds: float = Field(gt=0)
    emphasis_words: list[str]
    optional_pause_after_seconds: float = Field(default=0.16, ge=0)

    @model_validator(mode="after")
    def duration_order(self):
        if self.target_max_seconds < self.target_min_seconds:
            raise ValueError("target_max_seconds precedes target_min_seconds")
        return self


class ScriptPlan(Contract):
    script_id: str
    concept_id: str
    hook_id: str
    language: str
    target_duration_seconds: float = Field(gt=0)
    narration_style: str
    beats: list[ScriptBeat]


class MathClaim(Contract):
    claim_id: str
    concept_id: str
    statement: str
    claim_type: Literal["identity", "invariant", "construction", "inequality", "counting", "equivalence", "limit"]
    symbols: dict[str, str]
    assumptions: list[str]
    verifier_id: str
    severity: Literal["blocking", "warning"]
    tolerance: float | None = None
    sample_count: int = Field(gt=0)
    expected_result: str
    explanatory_note: str


class Entity(Contract):
    entity_id: str
    primitive_type: str
    initial_properties: dict[str, Any]
    layer: str
    semantic_role: str


class Action(Contract):
    action_type: str
    entity_id: str
    start_offset: float = Field(ge=0)
    duration: float = Field(gt=0)
    params: dict[str, Any] = Field(default_factory=dict)
    easing: str = "smooth"


class StoryboardBeat(Contract):
    beat_id: str
    start_seconds: float = Field(ge=0)
    end_seconds: float = Field(gt=0)
    narration_chunk_id: str
    actions: list[Action]
    overlays: list[dict[str, Any]]
    math_claim_ids: list[str]

    @model_validator(mode="after")
    def ordered(self):
        if self.end_seconds <= self.start_seconds:
            raise ValueError("storyboard beat has invalid range")
        return self


class StoryboardIR(Contract):
    storyboard_id: str
    concept_id: str
    hook_id: str
    script_id: str
    recipe_id: str
    width: int = Field(gt=0)
    height: int = Field(gt=0)
    fps: int = Field(gt=0)
    background: str
    safe_area: dict[str, float]
    entities: list[Entity]
    beats: list[StoryboardBeat]
    audio_plan: dict[str, Any]
    loop_plan: dict[str, Any]

    @model_validator(mode="after")
    def chronological(self):
        if any(b.start_seconds < a.end_seconds - 1e-6 for a, b in zip(self.beats, self.beats[1:])):
            raise ValueError("storyboard beats overlap")
        return self


class PerformanceRecord(Contract):
    performance_id: str
    concept_id: str
    hook_id: str
    script_id: str
    storyboard_id: str
    render_run_id: str
    platform: str
    platform_post_id: str | None = None
    published_at: datetime | None = None
    observation_window_hours: float | None = None
    views: int | None = None
    unique_viewers: int | None = None
    avg_view_duration_seconds: float | None = None
    avg_percentage_viewed: float | None = None
    completion_rate: float | None = None
    rewatch_rate: float | None = None
    likes: int | None = None
    comments: int | None = None
    shares: int | None = None
    saves: int | None = None
    follows: int | None = None
    notes: str = ""
    imported_at: datetime | None = None
    source: str


def write_contract(path, value: Contract | list[Contract] | dict[str, Any]) -> None:
    if isinstance(value, Contract):
        payload = value.model_dump(mode="json")
    elif isinstance(value, list):
        payload = [v.model_dump(mode="json") if isinstance(v, Contract) else v for v in value]
    else:
        payload = value
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
