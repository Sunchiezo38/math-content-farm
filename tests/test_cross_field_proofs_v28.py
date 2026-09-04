from app.math.cross_field_proofs import pair_and_prove, split_clauses
from app.math.oeis_text import parse_text


def record(lines: str):
    return parse_text("%I A999999\n%S A999999 0,1,3,6,10\n%O A999999 0,1\n%K A999999 nonn\n" + lines)[0]


def test_cross_field_chain_recurrence_and_exact_uniqueness():
    result = pair_and_prove(record("%N A999999 Triangular: a(n) = binomial(n+1,2) = n*(n+1)/2.\n%F A999999 a(0)=0, a(n)=a(n-1)+n.\n"))
    assert len(result["closed_form_evidence"]) == 2
    assert result["pair_decisions"][-1]["decision"] == "READY"
    assert result["proof_results"][-1]["status"] == "VERIFIED_EXACT"


def test_shifted_inhomogeneous_recurrence_is_canonicalized():
    result = pair_and_prove(record("%N A999999 Squares: seq(n)=n^2.\n%F A999999 seq(n+2)=2*seq(n+1)-seq(n)+2.\n"))
    spec = result["recurrence_evidence"][0]["recurrence_spec"]
    assert spec["delays"] == [1, 2] and spec["index_shift"] == 2
    assert result["proof_results"][0]["status"] == "VERIFIED_EXACT"


def test_top_level_clause_split_is_parenthesis_safe():
    assert split_clauses("a(0)=0, a(n)=binomial(n+1,2)") == ["a(0)=0", "a(n)=binomial(n+1,2)"]


def test_wrong_initials_are_not_proven():
    result = pair_and_prove(record("%N A999999 Triangular: a(n)=n*(n+1)/2.\n%F A999999 a(0)=1, a(n)=a(n-1)+n.\n"))
    assert result["proof_results"][0]["status"] == "CONTRADICTED"
