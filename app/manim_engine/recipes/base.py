from __future__ import annotations

from pathlib import Path
from typing import Any, Protocol

from app.content.schemas import ConceptCard, HookCandidate, ScriptPlan, StoryboardIR
from app.storyboard.timing import ChunkTiming


class MathRecipe(Protocol):
    recipe_id: str

    def build_storyboard(
        self,
        concept: ConceptCard,
        hook: HookCandidate,
        script: ScriptPlan,
        timings: list[ChunkTiming],
        render_profile: dict[str, int],
    ) -> StoryboardIR: ...

    def scene_file(self) -> Path: ...

    def scene_name(self) -> str: ...

    def run_math_visual_qa(self, board: StoryboardIR, run_context: dict[str, Any]) -> dict[str, Any]: ...

    def hook_visual_spec(self, hook: HookCandidate) -> dict[str, Any]: ...

    def plan_script(self, concept: ConceptCard, hook: HookCandidate) -> ScriptPlan: ...

    def plan_creative_direction(self, concept: ConceptCard, hook: HookCandidate, script: ScriptPlan): ...

    def hook_scene_file(self) -> Path: ...

    def hook_scene_name(self) -> str: ...
