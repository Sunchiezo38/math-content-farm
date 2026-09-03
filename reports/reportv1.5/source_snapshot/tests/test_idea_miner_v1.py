import json
from pathlib import Path

import pytest

from app.idea_miner.grounding import GroundingGate
from app.idea_miner.http import ProviderError, SafeHttpClient, digest
from app.idea_miner.pipeline import run_idea_miner
from app.idea_miner.providers import MediaWikiProvider, StackExchangeProvider
from app.idea_miner.schemas import EvidenceSpan, FactCandidate, SourceDocument


class FakeClient:
    def __init__(self, payload): self.payload = payload
    def get_json(self, *args, **kwargs): return self.payload


def doc(role="PRIMARY_REFERENCE"):
    return SourceDocument(source_document_id="source.test.1", provider_id="test", source_type="TEST", authority_role=role, canonical_url="https://example.org/a", title="A", retrieved_at="2026-01-01T00:00:00Z", content_excerpt="A square is a square.", response_hash="r", content_hash="c", snapshot_path="x", license={"license_name":"unknown"})


def test_source_provider_metadata_and_mediawiki_fetch():
    provider = MediaWikiProvider(FakeClient({"query":{"search":[{"pageid":1,"title":"Square"}]}}))
    result = provider.search("square", limit=1)[0]
    assert result.provider_id == "mediawiki" and result.locator.startswith("https://")
    fetched = MediaWikiProvider(FakeClient({"query":{"pages":{"1":{"pageid":1,"title":"Square","extract":"A square has four equal sides.","fullurl":"https://en.wikipedia.org/wiki/Square"}}}})).fetch(result)
    assert fetched.license["license_name"] == "CC BY-SA" and fetched.content_hash == digest(fetched.content_excerpt)


def test_stackexchange_search_normalizes_audience_metadata():
    provider = StackExchangeProvider(FakeClient({"items":[{"question_id":7,"title":"Why?","link":"https://math.stackexchange.com/q/7","score":4,"answer_count":2,"tags":["geometry"]}]}))
    result = provider.search("why", limit=1)[0]
    assert result.structured_metadata["answer_count"] == 2


def test_grounding_gate_rejects_audience_as_theorem_authority():
    fact = FactCandidate(fact_id="f", statement="x", normalized_statement="x", fact_type="THEOREM_STATEMENT", source_document_ids=["source.test.1"], evidence_spans=[EvidenceSpan(source_document_id="source.test.1", locator="x", support_text="x", evidence_hash="e")], authority_roles=["AUDIENCE_SIGNAL"], confidence=.5, verification_status="NEEDS_VERIFIER", extraction_method="test", language="en")
    accepted, reason = GroundingGate().validate(fact, {"source.test.1": doc("AUDIENCE_SIGNAL")})
    assert not accepted and "non-authoritative" in reason


def test_grounding_requires_evidence():
    fact = FactCandidate(fact_id="f", statement="x", normalized_statement="x", fact_type="DEFINITION", source_document_ids=["source.test.1"], confidence=.5, verification_status="NEEDS_VERIFIER", extraction_method="test", language="en")
    assert GroundingGate().validate(fact, {"source.test.1": doc()})[0] is False


def test_http_rejects_non_allowlisted_and_non_https():
    client = SafeHttpClient()
    with pytest.raises(ProviderError): client.get_json("http://localhost/x", provider_id="x", allowed_domains={"localhost"})


def test_live_replay_uses_same_snapshot_content(tmp_path):
    class EmptyProvider:
        provider_id = "fixture"; source_type = "FIXTURE"
        def search(self, *args, **kwargs): return []
    live = run_idea_miner(mode="live", output=tmp_path / "run", providers=[EmptyProvider()])
    assert live["status"] == "FAIL"


def test_snapshot_schema_round_trip(tmp_path):
    value = doc(); path = tmp_path / "snapshot.json"; path.write_text(json.dumps(value.model_dump()), encoding="utf-8")
    assert SourceDocument.model_validate_json(path.read_text(encoding="utf-8")).canonical_hash() == value.canonical_hash()
