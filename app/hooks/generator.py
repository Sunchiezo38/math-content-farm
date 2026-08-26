from __future__ import annotations

import hashlib
from app.content.schemas import ConceptCard, HookCandidate


COPY = {
    "CONTRADICTION": ("Нечётные числа не похожи на квадрат. Но они его строят.", "НЕЧЁТНЫЕ → КВАДРАТ?", "A square begins growing before the title lands."),
    "IMPOSSIBLE_MOTION": ("Как один, три, пять и семь складываются в идеальный квадрат?", "1 + 3 + 5 + 7", "Colored L-layers snap into a square."),
    "QUESTION": ("Почему сумма нечётных чисел всегда становится квадратом?", "ПОЧЕМУ КВАДРАТ?", "One cell immediately expands into a grid."),
    "HIDDEN_MECHANISM": ("В каждом квадрате спрятано следующее нечётное число.", "СПРЯТАННЫЙ СЛОЙ", "The newest L-layer pulses around the square."),
    "PATTERN_PAYOFF": ("Один. Плюс три. Плюс пять. Видишь, что растёт?", "1 → 4 → 9 → 16", "Squares grow through four stages."),
}


def generate_hooks(concept: ConceptCard, seed: int) -> list[HookCandidate]:
    result = []
    for index, archetype in enumerate(concept.hook_archetypes_allowed[:5]):
        spoken, text, action = COPY[archetype]
        digest = hashlib.sha256(f"{concept.concept_id}:{seed}:{archetype}".encode()).hexdigest()[:12]
        scores = {
            "immediacy": round(0.82 + index * .02, 2), "visual_motion": round(0.90 - index * .03, 2),
            "contradiction": 0.92 if archetype == "CONTRADICTION" else 0.45,
            "curiosity_gap": round(0.75 + (index % 3) * .06, 2), "text_load": round(len(text) / 30, 2),
            "visual_complexity": round(0.38 + index * .04, 2),
        }
        result.append(HookCandidate(
            hook_id=f"hook.{digest}", concept_id=concept.concept_id, archetype=archetype, spoken_hook=spoken,
            on_screen_text=text, opening_visual_action=action, visual_question="How do odd counts form exact square areas?",
            payoff_promise="The next L-layer visibly proves both identities.", first_frame_description="A bright seed cell already moving on a dark portrait frame.",
            target_hook_duration_seconds=2.5, required_entities=["grid", "cells", "hook_text"], required_actions=["create", "reveal", "pulse"],
            heuristic_scores=scores, seed=seed,
        ))
    return result


def selected_hook(hooks: list[HookCandidate], hook_id: str | None = None) -> HookCandidate:
    if hook_id:
        return next((h for h in hooks if h.hook_id == hook_id), None) or (_ for _ in ()).throw(KeyError(f"unknown hook: {hook_id}"))
    return next(h for h in hooks if h.archetype == "QUESTION")
