from __future__ import annotations

from typing import Any, Literal
from pydantic import Field
from app.content.schemas import Contract


AuthorityRole = Literal["PRIMARY_REFERENCE", "SECONDARY_REFERENCE", "AUDIENCE_SIGNAL", "POPULARITY_SIGNAL", "DISCOVERY_ONLY"]


class SourceSearchResult(Contract):
    result_id: str
    provider_id: str
    source_type: str
    title: str
    locator: str
    structured_metadata: dict[str, Any] = Field(default_factory=dict)


class SourceDocument(Contract):
    source_document_id: str
    provider_id: str
    source_type: str
    authority_role: AuthorityRole
    canonical_url: str
    title: str
    authors: list[str] = Field(default_factory=list)
    published_at: str | None = None
    updated_at: str | None = None
    retrieved_at: str
    language: str = "en"
    content_excerpt: str = ""
    structured_metadata: dict[str, Any] = Field(default_factory=dict)
    license: dict[str, Any] = Field(default_factory=dict)
    attribution: dict[str, Any] = Field(default_factory=dict)
    source_revision: str | None = None
    response_hash: str
    content_hash: str
    snapshot_path: str
    source_quality_flags: list[str] = Field(default_factory=list)


class SourceSnapshot(SourceDocument):
    """Immutable normalized snapshot persisted for replay."""
    snapshot_schema_version: str = "1.0"


class EvidenceSpan(Contract):
    source_document_id: str
    locator: str
    support_text: str = Field(max_length=500)
    evidence_hash: str


class FactCandidate(Contract):
    fact_id: str
    statement: str
    normalized_statement: str
    fact_type: Literal["DEFINITION", "IDENTITY", "THEOREM_STATEMENT", "EXAMPLE", "VISUAL_PROPERTY", "MISCONCEPTION", "HISTORICAL_NOTE", "AUDIENCE_QUESTION", "POPULARITY_SIGNAL"]
    source_document_ids: list[str]
    evidence_spans: list[EvidenceSpan] = Field(default_factory=list)
    authority_roles: list[AuthorityRole] = Field(default_factory=list)
    confidence: float = Field(ge=0, le=1)
    math_expression_refs: list[str] = Field(default_factory=list)
    verification_status: Literal["VERIFIED_EXACT", "VERIFIED_NUMERIC_WITH_LIMITS", "VERIFIED_SPECIALIZED", "NEEDS_VERIFIER", "CONTRADICTED", "UNSUPPORTED"]
    contradiction_group_id: str | None = None
    extraction_method: str
    language: str
    notes: list[str] = Field(default_factory=list)


class PhenomenonCandidate(Contract):
    phenomenon_id: str
    source_fact_ids: list[str]
    familiar_anchor: str
    surprising_observation: str
    central_question: str
    visual_mechanism: str
    explanation_mechanism: str
    proof_or_verification_path: str
    prerequisite_floor: str
    capability_hints: list[str]
    audience_signal_ids: list[str] = Field(default_factory=list)
    popularity_signal_ids: list[str] = Field(default_factory=list)
    novelty_signature: str
    risk_flags: list[str] = Field(default_factory=list)
    source_diversity: int = Field(ge=0)
    confidence: float = Field(ge=0, le=1)
    scores: dict[str, float] = Field(default_factory=dict)
