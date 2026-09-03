from __future__ import annotations

import hashlib

from app.content.schemas import ConceptCard, HookCandidate
from app.hooks.scoring import engineering_score


ARCHETYPE_FIELDS = {
    "CONTRADICTION": ("surprising_claim", "surprising_claim", "scatter_then_resolve"),
    "IMPOSSIBLE_MOTION": ("central_question", "pattern_sequence", "assemble"),
    "QUESTION": ("central_question", "central_question", "deconstruct"),
    "HIDDEN_MECHANISM": ("mechanism_hint", "mechanism_hint", "isolate"),
    "PATTERN_PAYOFF": ("visual_payoff", "visual_payoff", "sequence"),
}


def generate_hooks(concept: ConceptCard, seed: int) -> list[HookCandidate]:
    material=concept.hook_material.model_dump()
    result=[]
    for index,archetype in enumerate(concept.hook_archetypes_allowed[:5]):
        spoken_field,text_field,mode=ARCHETYPE_FIELDS[archetype]
        spoken=str(material[spoken_field]).rstrip(".?!") + ("?" if archetype in {"QUESTION","IMPOSSIBLE_MOTION"} else ".")
        text=str(material[text_field])
        hook_id="hook."+hashlib.sha256(f"{concept.concept_id}:{seed}:{archetype}".encode()).hexdigest()[:12]
        scores={"immediacy":round(.90-index*.02,2),"visual_motion":round(.76+index*.035,2),"curiosity_or_contradiction":.92 if archetype in {"QUESTION","CONTRADICTION"} else .72,"silent_comprehensibility":.84,"payoff_clarity":.88 if archetype=="PATTERN_PAYOFF" else .78,"text_load":round(min(1,len(text)/70),3),"visual_complexity":round(.32+index*.055,3)}
        scores["engineering_score"]=engineering_score(scores)
        rejection=["forbidden_phrase"] if any(p.casefold() in spoken.casefold() for p in material["forbidden_phrases"]) else []
        result.append(HookCandidate(hook_id=hook_id,concept_id=concept.concept_id,archetype=archetype,spoken_hook=spoken,on_screen_text=text,opening_visual_action=mode,visual_question=material["central_question"],payoff_promise=material["visual_payoff"],first_frame_description=material["familiar_object"],target_hook_duration_seconds=2.5,required_entities=["hero","hook_text"],required_actions=["create","reveal"],heuristic_scores=scores,rejection_reasons=rejection,seed=seed))
    return result


def selected_hook(hooks: list[HookCandidate], hook_id: str | None = None) -> HookCandidate:
    if hook_id:
        found=next((h for h in hooks if h.hook_id==hook_id),None)
        if found is None: raise KeyError(f"unknown hook: {hook_id}")
        return found
    accepted=[h for h in hooks if not h.rejection_reasons]
    if not accepted: raise ValueError("all hook candidates were rejected")
    return sorted(accepted,key=lambda h:(-h.heuristic_scores["engineering_score"],h.hook_id))[0]
