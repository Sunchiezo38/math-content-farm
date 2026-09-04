"""Source-backed Content Director bridge for exact sequence proof bundles.

The bridge intentionally does not turn a term match into a content claim.  It
only emits director-ready contracts after the recurrence verifier has returned
an exact result and the bundle identifies both source formulas.
"""
from __future__ import annotations

import hashlib
from typing import Any

from app.director.capabilities import route
from app.director.contracts import PhenomenonCard, ResearchPacket, SourceRef, VerifiedFact


def _digest(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()[:16]


def affordances(proof: dict[str, Any]) -> list[str]:
    raw = str(proof.get("bundle", {}).get("closed_form_claim", {}).get("raw_statement", "")).lower()
    rec = proof.get("bundle", {}).get("recurrence_spec", {})
    out = ["recurrence versus closed-form comparison", "sequence term timeline"]
    if "n" in raw and "^2" in raw:
        out += ["finite-difference layers", "staircase accumulation"]
    if int(rec.get("max_delay", 0) or 0) == 1:
        out += ["recurrence dependency arrows"]
    if "(-1)" in raw:
        out += ["parity split"]
    return list(dict.fromkeys(out))


def _provenance_blockers(proof: dict[str, Any]) -> list[str]:
    bundle = proof.get("bundle", {})
    needed = ("math_record_id", "recurrence_claim_id", "closed_form_claim_id")
    return [f"MISSING_{key.upper()}" for key in needed if not bundle.get(key)]


def capability_requirements(proof: dict[str, Any]) -> list[str]:
    """Map mathematical structure to existing capabilities without inventing a proof."""
    visual = affordances(proof)
    requirements = ["NUMBER_LABELS", "SEQUENCE_ESCALATION", "EQUATION_TRANSFORM"]
    if "finite-difference layers" in visual:
        requirements += ["GRID_CELLS", "LAYER_ASSEMBLY"]
    if "staircase accumulation" in visual:
        requirements += ["STACKED_BARS", "AREA_ACCUMULATION"]
    return list(dict.fromkeys(requirements))


def hook_eligible(proof: dict[str, Any], novelty: str, capability_decision: dict[str, Any] | None = None) -> bool:
    """Hook Lab is a narrow post-verification route, never a discovery route."""
    decision = capability_decision or route(capability_requirements(proof), True, False, False)
    return (
        proof.get("result", {}).get("status") == "VERIFIED_EXACT"
        and novelty == "NOVEL_CANDIDATE"
        and not _provenance_blockers(proof)
        and bool(affordances(proof))
        and decision.get("decision") in {"HOOKLAB_READY_ONLY", "FULL_RENDER_READY"}
    )


def content_director_route(proof: dict[str, Any], novelty: str) -> dict[str, Any]:
    """Produce deterministic director contracts and a conservative route decision.

    Known concepts receive a ResearchPacket for auditability, but are never
    Hook-Lab eligible merely because a live provider rediscovered them.
    """
    blockers = _provenance_blockers(proof)
    if proof.get("result", {}).get("status") != "VERIFIED_EXACT":
        blockers.insert(0, "EXACT_PROOF_REQUIRED")
    if blockers:
        return {"status": "REJECTED", "blockers": blockers, "hook_lab_eligible": False}

    bundle = proof["bundle"]
    record_id = bundle["math_record_id"]
    source_context = str(bundle.get("source_context") or record_id)
    closed = bundle.get("closed_form_claim", {})
    formula = str(closed.get("raw_statement") or "source-backed closed form")
    claim_id = f"claim.sequence.{_digest(record_id + bundle['closed_form_claim_id'])}"
    fact_id = f"fact.sequence.{_digest(record_id + bundle['recurrence_claim_id'])}"
    research_id = f"research.sequence.{_digest(record_id)}"
    source = SourceRef(
        source_id=f"source.{_digest(record_id)}",
        title=source_context,
        source_type="OEIS_SEQUENCE_RECORD",
        locator=record_id,
        license_or_usage_note="Formula provenance retained in the proof bundle; no external asset required.",
        accessed_or_snapshot_date="not-recorded-in-proof-bundle",
        notes="Both recurrence and closed-form claim identifiers are retained for review.",
    )
    fact = VerifiedFact(
        fact_id=fact_id,
        statement="A deterministic recurrence and the supplied initial values uniquely determine the source-backed closed form.",
        source_ref_ids=[source.source_id],
        confidence=1.0,
        verification_type="RECURRENCE_CLOSED_FORM_UNIQUENESS",
    )
    visual = affordances(proof)
    packet = ResearchPacket(
        research_id=research_id,
        topic_id=f"topic.sequence.{_digest(record_id)}",
        canonical_name=source_context,
        plain_language_summary="The recurrence generates the same sequence described by the closed form.",
        verified_facts=[fact],
        candidate_math_claims=[{"claim_id": claim_id, "statement": formula, "verifier_id": "recurrence_closed_form_uniqueness", "blocking": True}],
        definitions=["recurrence", "closed form", "initial values"],
        prerequisites=["substitution into a formula"],
        misconceptions=["matching a few terms alone is not a proof"],
        surprising_observations=["One local rule can determine an entire sequence when its initial values are fixed."],
        visual_affordances=visual,
        possible_proofs=["exact recurrence residual plus uniqueness"],
        source_refs=[source],
        copyright_notes=["No external copyrighted asset required."],
        uncertainty_notes=[] if novelty == "NOVEL_CANDIDATE" else ["Known project concept; not counted as a novel live claim."],
        status="verified",
    )
    requirements = capability_requirements(proof)
    decision = route(requirements, verifier_ready=True, declarative_spec=False, specialized_recipe=False)
    phenomenon = PhenomenonCard(
        phenomenon_id=f"phenomenon.sequence.{_digest(record_id)}",
        topic_id=packet.topic_id,
        research_id=packet.research_id,
        one_sentence_phenomenon=packet.plain_language_summary,
        familiar_anchor=source_context,
        surprising_observation=packet.surprising_observations[0],
        central_question="Why do the local recurrence and global formula agree for every valid index?",
        visual_mechanism=visual[0],
        causal_mechanism="The recurrence residual vanishes exactly and the initial values select one solution.",
        payoff="The visual follows the proof structure rather than a fitted pattern.",
        prerequisite_floor="introductory",
        mathematical_depth="recurrence uniqueness",
        visualizability=0.8 if len(visual) > 2 else 0.6,
        silent_explainability=0.75,
        proof_compactness=0.9,
        novelty_notes=novelty,
        source_fact_ids=[fact_id],
        candidate_claim_ids=[claim_id],
        capability_tags=requirements,
        risk_flags=[] if novelty == "NOVEL_CANDIDATE" else ["KNOWN_PROJECT_CONCEPT"],
        seed=0,
    )
    eligible = hook_eligible(proof, novelty, decision)
    return {
        "status": "CONTENT_DIRECTOR_READY",
        "research_packet": packet.model_dump(mode="json"),
        "phenomenon_card": phenomenon.model_dump(mode="json"),
        "capability_decision": decision,
        "hook_lab_eligible": eligible,
        "hook_lab_blocker": None if eligible else ("KNOWN_OR_NON_NOVEL" if novelty != "NOVEL_CANDIDATE" else "CAPABILITY_ROUTE_NOT_READY"),
    }
