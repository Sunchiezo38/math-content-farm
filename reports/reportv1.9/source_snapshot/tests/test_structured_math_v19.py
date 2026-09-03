from app.math.structured import MathRecord, OEISProvider, StructuredClaimRecord, StructuredMathProvider, StructuredProviderRegistry, route_structured_claim


def record():
    return MathRecord(math_record_id="oeis.A999999",provider_id="oeis",record_type="SEQUENCE",canonical_locator="https://oeis.org/A999999",title="Synthetic provider record",formula_fields=[{"name":"formula","value":"a(n) = n*(n+1)/2"}],sequence_terms=[0,1,3,6,10],variable_metadata={"n":"nonnegative integer"},authority_role="AUTHORITATIVE_SEQUENCE_DATABASE",license={"license_name":"test"},attribution={"required":True},retrieved_at="2026-09-03T00:00:00+00:00",content_hash="x")


def test_math_record_and_claim_round_trip_and_canonical_hash():
    item=record(); assert MathRecord.model_validate(item.model_dump()) == item
    assert len(item.canonical_hash()) == 64
    claim=OEISProvider().extract_structured_claims(item)[0]
    assert StructuredClaimRecord.model_validate(claim.model_dump()) == claim


def test_oeis_normalization_extracts_attribution_and_formula_fields_without_network():
    item=OEISProvider().normalize_record({"number":42,"name":"answer sequence","data":"0,1,3,6","formula":["a(n) = n*(n+1)/2"],"keyword":["nonn"]})
    assert item.canonical_locator.endswith("A000042") and item.formula_fields and item.attribution["required"]
    assert OEISProvider().extract_structured_claims(item)[0].provenance["field"] == "formula"


def test_structured_closed_form_routes_to_safe_ast_and_terms_are_not_proof():
    claim=OEISProvider().extract_structured_claims(record())[0]
    updated, normalized, sanity, result=route_structured_claim(claim, record())
    assert updated.parse_status == "SAFE_PARSED" and normalized is not None
    assert sanity["status"] == "TERMS_MATCH" and sanity["proof"] is False
    assert result.status == "NEEDS_NORMALIZATION"  # no semantic sequence theorem is claimed


def test_term_mismatch_is_contradicted_and_conjecture_is_not_promoted():
    bad=record().model_copy(update={"sequence_terms":[0,2]})
    claim=OEISProvider().extract_structured_claims(bad)[0]
    _, _, sanity, _=route_structured_claim(claim,bad); assert sanity["status"] == "CONTRADICTED"
    conjecture=claim.model_copy(update={"parse_status":"CONJECTURAL"})
    updated, norm, sanity, result=route_structured_claim(conjecture,bad)
    assert updated.parse_status == "CONJECTURAL" and norm is sanity is result is None


def test_registry_skips_disabled_provider_and_interface_is_separate():
    class Disabled(StructuredMathProvider):
        provider_id="disabled"; enabled_by_default=False
        def search_records(self,*a,**k): return []
        def fetch_record(self,*a,**k): raise AssertionError
        def normalize_record(self,*a,**k): raise AssertionError
        def extract_structured_claims(self,*a,**k): return []
    assert StructuredProviderRegistry([Disabled]).enabled() == []
