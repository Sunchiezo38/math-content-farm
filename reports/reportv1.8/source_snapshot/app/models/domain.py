from __future__ import annotations

from enum import StrEnum
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field, model_validator


class ContentType(StrEnum):
    MATH = "math"
    PROGRAMMING = "programming"
    COMPUTER_SCIENCE = "computer_science"
    SECURITY = "security"
    PRIVACY = "privacy"


class Idea(BaseModel):
    title: str
    premise: str
    content_type: ContentType = ContentType.MATH


class ScriptLine(BaseModel):
    text: str
    estimated_duration: float = Field(gt=0)


class Script(BaseModel):
    title: str
    lines: list[ScriptLine]


class DirectorPlan(BaseModel):
    hook_visual: str
    hook_voice: str
    viewer_question: str
    curiosity_gap: str
    visual_metaphor: str
    pace: str
    payoff: str
    emotion_curve: list[str]
    camera_strategy: str
    transition_strategy: str


class Animation(BaseModel):
    component: str
    params: dict[str, Any] = Field(default_factory=dict)


class StoryboardScene(BaseModel):
    id: str
    start_time: float = Field(ge=0)
    duration: float = Field(gt=0)
    voice_text: str
    visual_type: str
    objects: list[str] = Field(default_factory=list)
    animations: list[Animation] = Field(default_factory=list)
    camera: str = "static"
    caption: str
    importance: str = "normal"


class Storyboard(BaseModel):
    scenes: list[StoryboardScene]

    @model_validator(mode="after")
    def chronological(self):
        if any(b.start_time < a.start_time + a.duration - 0.01 for a, b in zip(self.scenes, self.scenes[1:])):
            raise ValueError("storyboard scenes overlap")
        return self

    @property
    def duration(self) -> float:
        return max((s.start_time + s.duration for s in self.scenes), default=0)


class VoiceResult(BaseModel):
    audio_path: Path
    total_duration: float
    alignment: list[dict[str, Any]] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)


class SponsorPlacement(StrEnum):
    NONE = "none"
    END_CARD = "end_card"
    NATIVE_TRANSITION = "native_transition"
    NATIVE_JOKE = "native_joke"
    DESCRIPTION_ONLY = "description_only"
    PINNED_COMMENT = "pinned_comment"


class SponsorConfig(BaseModel):
    enabled: bool = False
    product: str = "vpn"
    placement: SponsorPlacement = SponsorPlacement.NONE
    max_duration: float = Field(default=3.5, ge=0, le=5)
    context: str | None = None
    cta: str | None = None

    @model_validator(mode="after")
    def disabled_has_no_placement(self):
        if not self.enabled and self.placement != SponsorPlacement.NONE:
            raise ValueError("disabled sponsor must use NONE placement")
        return self

