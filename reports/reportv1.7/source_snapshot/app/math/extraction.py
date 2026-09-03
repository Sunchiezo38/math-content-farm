from __future__ import annotations

import hashlib
import re
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from .bridge import NormalizedMathClaim, normalize_statement, verify_normalized

MAX_FORMULA_LENGTH = 512
MAX_CONTEXT_LENGTH = 300
MAX_EVIDENCE = 16


class StructuredMathEvidence(BaseModel):
    model_config = ConfigDict(extra="forbid")
    schema_version: str = "1.0"
    evidence_id: str
    source_document_id: str
    source_provider: str
    source_locator: str
    source_field: str
    source_revision: str | None = None
    evidence_type: Literal["LATEX", "MATHML", "WIKITEXT_MATH", "MARKDOWN_MATH", "STRUCTURED_FORMULA_FIELD", "EQUATION_TEXT"]
    raw_math: str = Field(max_length=MAX_FORMULA_LENGTH)
    normalized_markup: str = Field(max_length=MAX_FORMULA_LENGTH)
    nearby_context: str = Field(default="", max_length=MAX_CONTEXT_LENGTH)
    evidence_hash: str
    extraction_method: str
    license_metadata: dict[str, Any] = Field(default_factory=dict)
    confidence: float = Field(ge=0, le=1)
    parse_status: str


class FormulaCandidate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    formula_candidate_id: str
    structured_evidence_ids: list[str]
    raw_formula: str = Field(max_length=MAX_FORMULA_LENGTH)
    normalized_formula_text: str = Field(max_length=MAX_FORMULA_LENGTH)
    relation_type: str
    symbols: list[str] = Field(default_factory=list, max_length=16)
    candidate_claim_type: str
    parser_profile: str
    parse_confidence: float = Field(ge=0, le=1)
    ambiguity_flags: list[str] = Field(default_factory=list)
    status: Literal["READY_FOR_SAFE_PARSE", "AMBIGUOUS", "UNSUPPORTED", "MALFORMED", "NON_CLAIM_FORMULA"]


class ClaimEvidenceBundle(BaseModel):
    model_config = ConfigDict(extra="forbid")
    fact_candidate_id: str
    structured_math_evidence_ids: list[str]
    formula_candidate_ids: list[str]
    selected_formula_candidate_id: str | None = None
    linkage_score: float = Field(ge=0, le=1)
    linkage_reasons: list[str] = Field(default_factory=list)
    ambiguity_flags: list[str] = Field(default_factory=list)


def _hash(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _clean_markup(value: str) -> str:
    value = value.strip()
    value = re.sub(r"\\(?:displaystyle|textstyle|left|right)\b", "", value)
    value = re.sub(r"\\[,;!]", "", value)
    return re.sub(r"\s+", " ", value).strip()


def extract_formula_evidence(source: dict[str, Any], raw_fields: dict[str, str] | None = None) -> list[StructuredMathEvidence]:
    """Extract bounded spans from provider-owned fields; never parses whole source prose."""
    raw_fields = raw_fields or {}
    metadata = source.get("structured_metadata") or {}
    fields = {"content_excerpt": source.get("content_excerpt", ""), **raw_fields}
    patterns = [
        ("WIKITEXT_MATH", re.compile(r"<math(?:\s[^>]*)?>(.*?)</math>", re.I | re.S)),
        ("MARKDOWN_MATH", re.compile(r"\$\$(.+?)\$\$|(?<!\$)\$(?!\$)(.+?)(?<!\$)\$", re.S)),
    ]
    out: list[StructuredMathEvidence] = []
    for field, text in fields.items():
        if not text:
            continue
        for kind, pattern in patterns:
            for match in pattern.finditer(text):
                raw = next((group for group in match.groups() if group is not None), "").strip()
                if not raw or len(raw) > MAX_FORMULA_LENGTH:
                    continue
                normalized = _clean_markup(raw)
                evidence_id = f"evidence.{_hash(source['source_document_id'] + field + raw)[:16]}"
                context = text[max(0, match.start() - 120):min(len(text), match.end() + 120)]
                out.append(StructuredMathEvidence(evidence_id=evidence_id, source_document_id=source["source_document_id"], source_provider=source["provider_id"], source_locator=source["canonical_url"], source_field=field, source_revision=source.get("source_revision"), evidence_type=kind, raw_math=raw, normalized_markup=normalized, nearby_context=context[:MAX_CONTEXT_LENGTH], evidence_hash=_hash(normalized), extraction_method="bounded delimiter/tag extraction v1", license_metadata=source.get("license", {}), confidence=.85, parse_status="EXTRACTED"))
                if len(out) >= MAX_EVIDENCE:
                    return out
    # Structured fields are opt-in and must already be formula-shaped.
    structured = metadata.get("formula") or metadata.get("math_expression")
    if isinstance(structured, str) and structured and len(structured) <= MAX_FORMULA_LENGTH:
        normalized = _clean_markup(structured)
        out.append(StructuredMathEvidence(evidence_id=f"evidence.{_hash(source['source_document_id'] + 'structured' + structured)[:16]}", source_document_id=source["source_document_id"], source_provider=source["provider_id"], source_locator=source["canonical_url"], source_field="structured_metadata.formula", source_revision=source.get("source_revision"), evidence_type="STRUCTURED_FORMULA_FIELD", raw_math=structured, normalized_markup=normalized, nearby_context=source.get("content_excerpt", "")[:MAX_CONTEXT_LENGTH], evidence_hash=_hash(normalized), extraction_method="provider structured field", license_metadata=source.get("license", {}), confidence=.95, parse_status="EXTRACTED"))
    return out[:MAX_EVIDENCE]


def _latex_to_controlled_text(value: str) -> tuple[str, list[str]]:
    compact = re.sub(r"\s+", "", value)
    # These are structural rewrites, not a general TeX interpreter.
    known_sums = {
        r"\sum_{k=1}^{n}(2k-1)=n^2": "1+3+...+(2n-1)=n^2",
        r"\sum_{k=1}^{n}k=\frac{n(n+1)}{2}": "1+2+...+n=n(n+1)/2",
        r"\sum_{k=0}^{n-1}2^k=2^n-1": "1+2+4+...+2^(n-1)=2^n-1",
    }
    if compact in known_sums:
        return known_sums[compact], []
    unsupported = re.findall(r"\\([A-Za-z]+)", value)
    allowed = {"frac", "sum", "cdots", "ldots", "displaystyle", "left", "right"}
    bad = sorted(set(x for x in unsupported if x not in allowed))
    if bad:
        return value, [f"unsupported TeX command: \\{x}" for x in bad]
    text = _clean_markup(value).replace("\\cdots", "...").replace("\\ldots", "...")
    # Only simple braced fractions and powers are admitted.
    for _ in range(4):
        text = re.sub(r"\\frac\{([^{}]+)\}\{([^{}]+)\}", r"(\1)/(\2)", text)
        text = re.sub(r"\^\{([^{}]+)\}", r"^(\1)", text)
    text = text.replace("{", "(").replace("}", ")")
    text = text.replace("(n(n+1))/(2)", "n(n+1)/2")
    text = re.sub(r"\(([^()]+)\)/\(([^()]+)\)", r"\1/\2", text)
    text = re.sub(r"\s+", "", text)
    return text, []


def parse_formula_candidate(evidence: StructuredMathEvidence) -> FormulaCandidate:
    text, unsupported = _latex_to_controlled_text(evidence.normalized_markup)
    cid = f"formula.{_hash(evidence.evidence_hash + text)[:16]}"
    if unsupported:
        return FormulaCandidate(formula_candidate_id=cid, structured_evidence_ids=[evidence.evidence_id], raw_formula=evidence.raw_math, normalized_formula_text=text, relation_type="unknown", candidate_claim_type="UNKNOWN", parser_profile="controlled-latex-v2", parse_confidence=0, ambiguity_flags=unsupported, status="UNSUPPORTED")
    if not any(x in text for x in ("=", "<", ">")):
        return FormulaCandidate(formula_candidate_id=cid, structured_evidence_ids=[evidence.evidence_id], raw_formula=evidence.raw_math, normalized_formula_text=text, relation_type="none", candidate_claim_type="UNKNOWN", parser_profile="controlled-latex-v2", parse_confidence=.4, ambiguity_flags=["no relation"], status="NON_CLAIM_FORMULA")
    relation = "=" if "=" in text else next(x for x in ("<=", ">=", "<", ">") if x in text)
    claim_type = "FINITE_SUM_IDENTITY" if "..." in text or "\\sum" in evidence.normalized_markup else "IDENTITY"
    return FormulaCandidate(formula_candidate_id=cid, structured_evidence_ids=[evidence.evidence_id], raw_formula=evidence.raw_math, normalized_formula_text=text, relation_type=relation, symbols=sorted(set(re.findall(r"\b[A-Za-z][A-Za-z0-9_]*\b", text))), candidate_claim_type=claim_type, parser_profile="controlled-latex-v2", parse_confidence=.9, status="READY_FOR_SAFE_PARSE")


def verify_formula_candidate(candidate: FormulaCandidate, source_fact_ids: list[str]) -> tuple[FormulaCandidate, NormalizedMathClaim | None, Any]:
    if candidate.status != "READY_FOR_SAFE_PARSE":
        return candidate, None, None
    claim = normalize_statement(candidate.normalized_formula_text, source_fact_ids)
    result = verify_normalized(claim)
    if claim.status == "UNSUPPORTED_SYNTAX":
        candidate = candidate.model_copy(update={"status": "UNSUPPORTED", "ambiguity_flags": ["controlled bridge grammar did not match"]})
    return candidate, claim, result


def link_formula_to_fact(source: dict[str, Any], fact: dict[str, Any], evidence: list[StructuredMathEvidence], candidates: list[FormulaCandidate]) -> ClaimEvidenceBundle:
    words = set(re.findall(r"[a-z0-9]+", f"{fact.get('statement','')} {fact.get('normalized_statement','')}".lower()))
    scored = []
    for candidate in candidates:
        context_words = set(re.findall(r"[a-z0-9]+", next((e.nearby_context for e in evidence if e.evidence_id in candidate.structured_evidence_ids), "").lower()))
        score = .6 + (.2 if words & context_words else 0) + (.2 if source.get("source_document_id") in fact.get("source_document_ids", []) else 0)
        scored.append((score, candidate))
    scored.sort(key=lambda x: (-x[0], x[1].formula_candidate_id))
    selected = scored[0][1] if scored and scored[0][0] >= .8 and scored[0][1].status == "READY_FOR_SAFE_PARSE" else None
    return ClaimEvidenceBundle(fact_candidate_id=fact.get("fact_id", ""), structured_math_evidence_ids=[x.evidence_id for x in evidence], formula_candidate_ids=[x.formula_candidate_id for x in candidates], selected_formula_candidate_id=selected.formula_candidate_id if selected else None, linkage_score=round(scored[0][0], 3) if scored else 0, linkage_reasons=["same source document", "nearby context overlap"] if selected else ["no formula/context linkage passed"], ambiguity_flags=[] if selected else ["FORMULA_DISCOVERY_ONLY"])
