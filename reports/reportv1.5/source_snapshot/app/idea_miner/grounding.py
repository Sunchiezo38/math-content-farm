from __future__ import annotations

from .schemas import FactCandidate, SourceDocument


ALLOWED_REFERENCE = {"DEFINITION", "IDENTITY", "THEOREM_STATEMENT", "EXAMPLE", "VISUAL_PROPERTY", "HISTORICAL_NOTE"}


class GroundingGate:
    """Conservative provenance gate; audience/popularity sources never prove theorems."""

    def validate(self, fact: FactCandidate, documents: dict[str, SourceDocument]) -> tuple[bool, str]:
        if not fact.evidence_spans:
            return False, "evidence span required"
        sources = [documents.get(x) for x in fact.source_document_ids]
        if any(x is None for x in sources):
            return False, "source document missing"
        if fact.fact_type in {"AUDIENCE_QUESTION", "MISCONCEPTION"} and all(x.authority_role == "AUDIENCE_SIGNAL" for x in sources):
            return True, "audience signal only"
        if fact.fact_type == "POPULARITY_SIGNAL":
            return True, "popularity signal only"
        if any(x.authority_role in {"AUDIENCE_SIGNAL", "POPULARITY_SIGNAL", "DISCOVERY_ONLY"} for x in sources):
            return False, "non-authoritative source cannot certify mathematical claim"
        if fact.fact_type not in ALLOWED_REFERENCE:
            return False, "fact type is not supported by reference authority"
        return True, "reference evidence present; machine verification still required for theorem promotion"
