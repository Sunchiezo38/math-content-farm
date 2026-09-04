from __future__ import annotations

import hashlib
import re
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from .bridge import NormalizedMathClaim
from .extraction import FormulaCandidate, StructuredMathEvidence

# This is a project-level novelty catalogue, deliberately separate from the
# formula parser and verifier.  A live OEIS record can still be a valuable
# source-backed validation even when it rediscovers one of these concepts.
BENCHMARK_CONCEPTS = {
    "odd_squares",
    "square_numbers",
    "squares",
    "geometric_series_half",
    "triangular_numbers",
    "powers_of_two",
    "difference_of_squares",
    "reuleaux",
}


class FormulaSourceCandidate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    source_candidate_id: str
    provider_id: str
    canonical_url: str
    title: str
    source_type: str
    authority_role: str
    formula_richness_hint: float = Field(ge=0, le=1)
    elementary_math_hint: float = Field(ge=0, le=1)
    claim_likelihood: float = Field(ge=0, le=1)
    visual_math_hint: float = Field(ge=0, le=1)
    discovery_query: str
    discovery_path: str
    source_revision_hint: str | None = None
    priority_score: float = Field(ge=0)
    score_reasons: list[str] = Field(default_factory=list)


def _hash(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()[:16]


def score_source_candidate(source: dict[str, Any], *, query: str = "", evidence: list[StructuredMathEvidence] | None = None) -> FormulaSourceCandidate:
    evidence = evidence or []
    title = source.get("title", ""); text = f"{title} {source.get('content_excerpt','')}".casefold()
    positive = ("identity", "formula", "sum", "series", "sequence", "proof", "property", "theorem", "recurrence", "closed form")
    elementary = ("elementary", "integer", "finite", "algebra", "combinator", "sequence", "sum", "identity")
    visual = ("visual", "geometric", "pattern", "square", "triangle", "tiling")
    reasons=[]; score=0.0
    if any(x in text for x in positive): score += .25; reasons.append("claim-bearing title/context token")
    if evidence: score += min(.35, .1 * len(evidence)); reasons.append("formula-bearing field")
    if any(x in text for x in elementary): score += .2; reasons.append("elementary-domain token")
    if any(x in text for x in visual): score += .1; reasons.append("visualization token")
    if source.get("provider_id") in {"crossref", "arxiv"}: score -= .1; reasons.append("metadata/discovery-only penalty")
    return FormulaSourceCandidate(source_candidate_id=f"sourcecandidate.{_hash(source.get('source_document_id', source.get('canonical_url','')))}", provider_id=source.get("provider_id",""), canonical_url=source.get("canonical_url",""), title=title, source_type=source.get("source_type",""), authority_role=source.get("authority_role","DISCOVERY_ONLY"), formula_richness_hint=min(1, len(evidence)/5), elementary_math_hint=min(1, sum(x in text for x in elementary)/3), claim_likelihood=min(1, max(0, score)), visual_math_hint=min(1, sum(x in text for x in visual)/2), discovery_query=query, discovery_path="bounded provider search", source_revision_hint=source.get("source_revision"), priority_score=round(max(0, score), 3), score_reasons=reasons)


def claim_likeness(candidate: FormulaCandidate, evidence: list[StructuredMathEvidence]) -> tuple[float, list[str]]:
    context = " ".join(x.nearby_context for x in evidence if x.evidence_id in candidate.structured_evidence_ids).casefold()
    reasons=[]; score=0
    if candidate.relation_type in {"=", "<", ">", "<=", ">="}: score += .5; reasons.append("explicit relation")
    if any(x in context for x in ("formula", "identity", "equals", "sum", "proof", "recurrence", "closed form")): score += .35; reasons.append("claim-like nearby context")
    if candidate.status == "READY_FOR_SAFE_PARSE": score += .15; reasons.append("parser-compatible shape")
    return min(1, score), reasons


def claim_signature(claim: NormalizedMathClaim) -> str:
    payload = claim.model_dump(mode="json")
    payload["source_fact_ids"] = []
    payload["normalized_claim_id"] = ""
    payload["raw_statement"] = ""
    # Safe alpha-normalization for the current single-variable grammar.
    text = str(payload).replace('"n"', '"v"').replace('"k"', '"i"')
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def benchmark_status(title: str, claim: NormalizedMathClaim | None = None) -> str:
    text = re.sub(r"\W+", "_", title.casefold()).strip("_")
    return "KNOWN_CONCEPT_REDISCOVERY" if any(x in text for x in BENCHMARK_CONCEPTS) else "NOVEL_CANDIDATE"
