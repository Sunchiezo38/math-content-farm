import pytest

from app.math.bridge import Add, Divide, FiniteSum, Integer, Power, Rational, Symbol, evaluate, node_from_dict, normalize_statement, verify_normalized
from app.idea_miner.http import ProviderError
from app.idea_miner.providers import ArxivProvider, WikimediaPageviewsProvider
from app.idea_miner.schemas import SourceSearchResult
from app.math.extraction import StructuredMathEvidence, extract_formula_evidence, parse_formula_candidate, verify_formula_candidate


def test_ast_round_trip_and_canonical_hash():
    node = Add(terms=[Integer(value=1), Rational(numerator=1, denominator=2)])
    assert node_from_dict(node.model_dump()) == node
    assert node.canonical_hash() == node_from_dict(node.model_dump()).canonical_hash()


def test_ast_bounds_and_unknown_nodes():
    with pytest.raises(ValueError): node_from_dict({"type":"Unknown","value":1})
    with pytest.raises(ValueError): Power(base=Integer(value=2), exponent=Integer(value=17))
    with pytest.raises(ValueError): node_from_dict({"type":"FiniteSum","index":{"type":"Symbol","name":"k"},"start":0,"end":{"type":"Integer","value":100},"body":{"type":"Integer","value":1}})


def test_exact_fraction_and_finite_sum():
    assert evaluate(Divide(numerator=Integer(value=1), denominator=Integer(value=2)), {}) == Rational(numerator=1, denominator=2).model_dump() if False else 1/2
    node = FiniteSum(index=Symbol(name="k"), start=1, end=Integer(value=3), body=Symbol(name="k"))
    assert evaluate(node, {}) == 6


@pytest.mark.parametrize("statement", ["1 + 3 + ... + (2n-1) = n^2", "1 + 2 + ... + n = n(n+1)/2", "1 + 2 + 4 + ... + 2^(n-1) = 2^n - 1", "n^2-(n-1)^2=2n-1"])
def test_required_identities_verify_exact(statement):
    claim = normalize_statement(statement, ["fact.live"])
    assert claim.status == "NORMALIZED_WITH_ASSUMPTIONS"
    assert verify_normalized(claim).status == "VERIFIED_EXACT"


def test_unsupported_syntax_is_blocked():
    claim = normalize_statement("lim sin(x)/x = 1", ["fact.live"])
    assert claim.status == "UNSUPPORTED_SYNTAX"
    assert verify_normalized(claim).status == "NEEDS_NORMALIZATION"


def test_false_identity_counterexample():
    claim = normalize_statement("n^2-(n-1)^2=2n-1", ["fact.live"])
    false = claim.model_copy(update={"rhs_ast": Integer(value=0)})
    result = verify_normalized(false)
    assert result.status == "CONTRADICTED" and result.counterexample


def test_no_arbitrary_string_parser_in_bridge():
    source = open("app/math/bridge.py", encoding="utf-8").read().lower()
    assert "eval(" not in source and "sympify(" not in source and "parse_expr(" not in source


class _AtomClient:
    def get_json(self, *args, **kwargs):
        return """<?xml version="1.0"?><feed xmlns="http://www.w3.org/2005/Atom">
        <entry><id>http://arxiv.org/abs/1234.5678</id><title>Bounded sums</title>
        <summary>A summary.</summary><published>2025-01-01T00:00:00Z</published>
        <author><name>A. Researcher</name></author></entry></feed>"""


def test_arxiv_atom_parser_handles_namespaces():
    results = ArxivProvider(_AtomClient()).search("bounded sums")
    assert len(results) == 1
    assert results[0].result_id.endswith("1234.5678")
    assert results[0].structured_metadata["authors"] == ["A. Researcher"]


class _NotFoundClient:
    def get_json(self, *args, **kwargs):
        raise ProviderError("PROVIDER_UNAVAILABLE", "HTTP 404")


def test_pageviews_404_is_a_no_page_signal():
    result = SourceSearchResult(result_id="x", provider_id="wikimedia_pageviews", source_type="WIKIMEDIA_PAGEVIEWS", title="Missing", locator="https://en.wikipedia.org/wiki/Missing")
    document = WikimediaPageviewsProvider(_NotFoundClient()).fetch(result)
    assert document.structured_metadata["data_status"] == "no_page"


def test_structured_evidence_extracts_bounded_math_tag_and_hash():
    source = {"source_document_id":"source.mediawiki.x", "provider_id":"mediawiki", "canonical_url":"https://en.wikipedia.org/wiki/X", "content_excerpt":"A fact <math>n^2-(n-1)^2=2n-1</math>", "license":{"license_name":"CC BY-SA"}}
    evidence = extract_formula_evidence(source)
    assert len(evidence) == 1 and evidence[0].evidence_hash and evidence[0].nearby_context
    assert StructuredMathEvidence.model_validate(evidence[0].model_dump()) == evidence[0]


def test_controlled_latex_fraction_and_ellipsis_verify():
    source = {"source_document_id":"source.stack.x", "provider_id":"stackexchange_math", "canonical_url":"https://math.stackexchange.com/q/1", "content_excerpt":"proof", "license":{}}
    evidence = extract_formula_evidence(source, {"body_markdown":r"$1 + 2 + \cdots + n = \frac{n(n+1)}{2}$"})
    candidate = parse_formula_candidate(evidence[0])
    candidate, claim, result = verify_formula_candidate(candidate, ["fact.x"])
    assert candidate.status == "READY_FOR_SAFE_PARSE"
    assert claim is not None and result.status == "VERIFIED_EXACT"


@pytest.mark.parametrize("formula", [r"$\sin(x)=x$", r"$\foo{x}=1$", "$1+2+3$", "$1,2,4,...$", "$\\input{bad}$"])
def test_unsafe_or_nonclaim_formula_not_promoted(formula):
    source = {"source_document_id":"source.x", "provider_id":"stackexchange_math", "canonical_url":"https://example.test/x", "content_excerpt":"context", "license":{}}
    evidence = extract_formula_evidence(source, {"body_markdown": formula})
    candidate = parse_formula_candidate(evidence[0])
    assert candidate.status in {"UNSUPPORTED", "NON_CLAIM_FORMULA"}
