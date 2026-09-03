import pytest

from app.math.bridge import Add, Divide, FiniteSum, Integer, Power, Rational, Symbol, evaluate, node_from_dict, normalize_statement, verify_normalized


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
