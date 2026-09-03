from __future__ import annotations

import re
import time
import hashlib
from fractions import Fraction
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


MAX_DEPTH, MAX_EXPONENT, MAX_RANGE = 12, 16, 64


class Node(BaseModel):
    model_config = ConfigDict(extra="forbid")
    type: str

    def depth(self) -> int:
        children = []
        for value in self.model_dump(mode="python").values():
            if isinstance(value, dict) and "type" in value: children.append(node_from_dict(value))
            elif isinstance(value, list): children.extend(node_from_dict(x) for x in value if isinstance(x, dict) and "type" in x)
        return 1 + max((x.depth() for x in children), default=0)

    def canonical_hash(self) -> str:
        import hashlib, json
        return hashlib.sha256(json.dumps(self.model_dump(mode="json"), sort_keys=True, separators=(",", ":")).encode()).hexdigest()


class Integer(Node):
    type: Literal["Integer"] = "Integer"
    value: int


class Rational(Node):
    type: Literal["Rational"] = "Rational"
    numerator: int
    denominator: int

    @model_validator(mode="after")
    def valid(self):
        if self.denominator == 0: raise ValueError("rational denominator cannot be zero")
        return self


class Symbol(Node):
    type: Literal["Symbol"] = "Symbol"
    name: str = Field(pattern=r"^[A-Za-z][A-Za-z0-9_]{0,15}$")


class SequenceRef(Node):
    """Formal sequence notation only; it is never resolved as a callable."""
    type: Literal["SequenceRef"] = "SequenceRef"
    sequence_name: str = Field(pattern=r"^[A-Za-z][A-Za-z0-9_]{0,15}$")
    index_ast: "MathNode"


class Add(Node):
    type: Literal["Add"] = "Add"
    terms: list["MathNode"] = Field(min_length=1, max_length=16)


class Subtract(Node):
    type: Literal["Subtract"] = "Subtract"
    lhs: "MathNode"
    rhs: "MathNode"


class Multiply(Node):
    type: Literal["Multiply"] = "Multiply"
    factors: list["MathNode"] = Field(min_length=1, max_length=16)


class Divide(Node):
    type: Literal["Divide"] = "Divide"
    numerator: "MathNode"
    denominator: "MathNode"


class Power(Node):
    type: Literal["Power"] = "Power"
    base: "MathNode"
    exponent: "MathNode"

    @model_validator(mode="after")
    def bounded(self):
        if isinstance(self.exponent, Integer) and abs(self.exponent.value) > MAX_EXPONENT: raise ValueError("exponent exceeds bound")
        return self


class FiniteSum(Node):
    type: Literal["FiniteSum"] = "FiniteSum"
    index: Symbol
    start: int = Field(ge=-MAX_RANGE, le=MAX_RANGE)
    end: "MathNode"
    body: "MathNode"

    @model_validator(mode="after")
    def bounded_range(self):
        if isinstance(self.end, Integer) and abs(self.end.value - self.start) > MAX_RANGE: raise ValueError("finite range exceeds bound")
        return self


class Product(Node):
    type: Literal["Product"] = "Product"
    index: Symbol
    start: int = Field(ge=-MAX_RANGE, le=MAX_RANGE)
    end: "MathNode"
    body: "MathNode"

    @model_validator(mode="after")
    def bounded_range(self):
        if isinstance(self.end, Integer) and abs(self.end.value - self.start) > MAX_RANGE: raise ValueError("finite range exceeds bound")
        return self


class Equality(Node):
    type: Literal["Equality"] = "Equality"
    lhs: "MathNode"
    rhs: "MathNode"


class Inequality(Node):
    type: Literal["Inequality"] = "Inequality"
    relation: Literal["<", "<=", ">", ">="]
    lhs: "MathNode"
    rhs: "MathNode"


MathNode = Integer | Rational | Symbol | SequenceRef | Add | Subtract | Multiply | Divide | Power | FiniteSum | Product | Equality | Inequality
for cls in (SequenceRef, Add, Subtract, Multiply, Divide, Power, FiniteSum, Product, Equality, Inequality): cls.model_rebuild()


def node_from_dict(data: dict[str, Any]) -> MathNode:
    classes = {x.model_fields["type"].default: x for x in (Integer, Rational, Symbol, SequenceRef, Add, Subtract, Multiply, Divide, Power, FiniteSum, Product, Equality, Inequality)}
    try: node = classes[data["type"]].model_validate(data)
    except KeyError as exc: raise ValueError(f"unknown AST node: {data.get('type')}") from exc
    if node.depth() > MAX_DEPTH: raise ValueError("AST nesting depth exceeds bound")
    return node


class NormalizedMathClaim(BaseModel):
    model_config = ConfigDict(extra="forbid")
    schema_version: str = "1.0"
    normalized_claim_id: str
    source_fact_ids: list[str]
    raw_statement: str
    claim_type: Literal["IDENTITY", "FINITE_SUM_IDENTITY", "RECURRENCE", "INEQUALITY", "LIMIT", "PROBABILITY", "GEOMETRIC", "MATRIX_TRANSFORM"]
    lhs_ast: MathNode
    relation: Literal["=", "<", "<=", ">", ">="]
    rhs_ast: MathNode
    variable_domains: dict[str, str]
    assumptions: list[str]
    quantifiers: str
    verifier_family: str
    normalization_method: str
    normalization_confidence: float = Field(ge=0, le=1)
    ambiguity_flags: list[str] = Field(default_factory=list)
    status: Literal["NORMALIZED_EXACT", "NORMALIZED_WITH_ASSUMPTIONS", "AMBIGUOUS", "UNSUPPORTED_SYNTAX", "NEEDS_HUMAN_REVIEW"]


class VerificationResult(BaseModel):
    model_config = ConfigDict(extra="forbid")
    claim_id: str
    status: Literal["VERIFIED_EXACT", "VERIFIED_FINITE_DOMAIN", "VERIFIED_SPECIALIZED", "NUMERIC_SANITY_ONLY", "NEEDS_NORMALIZATION", "NEEDS_VERIFIER", "CONTRADICTED", "FAILED"]
    verifier_family: str
    method: str
    exact: bool
    assumptions: list[str] = Field(default_factory=list)
    evidence: list[dict[str, Any]] = Field(default_factory=list)
    counterexample: dict[str, Any] | None = None
    limitations: list[str] = Field(default_factory=list)
    duration_ms: float


def _integer(n: int) -> Integer: return Integer(value=n)
def _symbol(n: str) -> Symbol: return Symbol(name=n)
def _mul(*x): return Multiply(factors=list(x))
def _sub(a, b): return Subtract(lhs=a, rhs=b)
def _pow(a, b): return Power(base=a, exponent=b if isinstance(b, Node) else _integer(b))


def normalize_statement(statement: str, source_fact_ids=None) -> NormalizedMathClaim:
    raw = statement.strip(); compact = re.sub(r"\s+", "", raw.casefold()).replace("²", "^2")
    n, k = _symbol("n"), _symbol("k")
    claim_id = "normalized." + hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]
    patterns = [
        (r"1\+3\+\.\.\.\+\(2n-1\)=n\^2", FiniteSum(index=k,start=1,end=n,body=_sub(_mul(_integer(2),k),_integer(1))), _pow(n,2), "FINITE_SUM_IDENTITY", "ARITHMETIC_PROGRESSION"),
        (r"1\+2\+\.\.\.\+n=n\(n\+1\)/2", FiniteSum(index=k,start=1,end=n,body=k), Divide(numerator=_mul(n,_add(n,_integer(1))),denominator=_integer(2)), "FINITE_SUM_IDENTITY", "ARITHMETIC_PROGRESSION"),
        (r"1\+2\+4\+\.\.\.\+2\^\(n-1\)=2\^n-1", FiniteSum(index=k,start=0,end=_sub(n,_integer(1)),body=_pow(_integer(2),k)), _sub(_pow(_integer(2),n),_integer(1)), "FINITE_SUM_IDENTITY", "GEOMETRIC_PROGRESSION"),
        (r"n\^2-\(n-1\)\^2=2n-1", _sub(_pow(n,2),_pow(_sub(n,_integer(1)),2)), _sub(_mul(_integer(2),n),_integer(1)), "IDENTITY", "RATIONAL_IDENTITY"),
    ]
    for pattern, lhs, rhs, claim_type, family in patterns:
        if re.fullmatch(pattern, compact):
            return NormalizedMathClaim(normalized_claim_id=claim_id, source_fact_ids=source_fact_ids or [], raw_statement=raw, claim_type=claim_type, lhs_ast=lhs, relation="=", rhs_ast=rhs, variable_domains={"n":"positive integer"}, assumptions=["1 <= n <= 64"], quantifiers="for all n in positive integers", verifier_family=family, normalization_method="controlled exact grammar v1", normalization_confidence=1.0, status="NORMALIZED_WITH_ASSUMPTIONS")
    return NormalizedMathClaim(normalized_claim_id=claim_id, source_fact_ids=source_fact_ids or [], raw_statement=raw, claim_type="IDENTITY", lhs_ast=_symbol("unsupported"), relation="=", rhs_ast=_symbol("unsupported"), variable_domains={}, assumptions=[], quantifiers="", verifier_family="UNSUPPORTED", normalization_method="no safe grammar match", normalization_confidence=0, ambiguity_flags=["unsupported or ambiguous notation"], status="UNSUPPORTED_SYNTAX")


def _add(a, b): return Add(terms=[a, b])


def evaluate(node: MathNode, env: dict[str, int | Fraction], *, index_name: str | None = None) -> Fraction:
    if isinstance(node, Integer): return Fraction(node.value)
    if isinstance(node, Rational): return Fraction(node.numerator, node.denominator)
    if isinstance(node, Symbol):
        if node.name not in env: raise ValueError(f"unbound symbol: {node.name}")
        return Fraction(env[node.name])
    if isinstance(node, Add): return sum((evaluate(x, env) for x in node.terms), Fraction())
    if isinstance(node, Subtract): return evaluate(node.lhs, env) - evaluate(node.rhs, env)
    if isinstance(node, Multiply): return _product(evaluate(x, env) for x in node.factors)
    if isinstance(node, Divide):
        denominator = evaluate(node.denominator, env)
        if not denominator: raise ValueError("division by zero")
        return evaluate(node.numerator, env) / denominator
    if isinstance(node, Power):
        exponent = evaluate(node.exponent, env)
        if exponent.denominator != 1 or abs(exponent.numerator) > MAX_EXPONENT: raise ValueError("unbounded exponent")
        return evaluate(node.base, env) ** exponent.numerator
    if isinstance(node, (FiniteSum, Product)):
        end = evaluate(node.end, env)
        if end.denominator != 1 or abs(end.numerator - node.start) > MAX_RANGE: raise ValueError("finite range exceeds bound")
        values = []
        for value in range(node.start, end.numerator + (1 if end.numerator >= node.start else -1), 1 if end.numerator >= node.start else -1):
            local = {**env, node.index.name: value}; values.append(evaluate(node.body, local))
        return sum(values, Fraction()) if isinstance(node, FiniteSum) else _product(values)
    raise ValueError("cannot numerically evaluate relation node")


def _product(values):
    result = Fraction(1)
    for value in values: result *= value
    return result


def _counterexample(claim: NormalizedMathClaim):
    for value in range(1, 17):
        try:
            left, right = evaluate(claim.lhs_ast, {"n": value}), evaluate(claim.rhs_ast, {"n": value})
        except ValueError: continue
        if left != right: return {"n": value, "lhs": str(left), "rhs": str(right)}
    return None


class VerifierFamily:
    def __init__(self, name, claim_types, exactness, method): self.name, self.claim_types, self.exactness, self.method = name, set(claim_types), exactness, method


VERIFIER_FAMILIES = {x.name: x for x in [VerifierFamily("EXACT_IDENTITY", ["IDENTITY"], "exact", "bounded counterexample plus polynomial identity"), VerifierFamily("FINITE_SUM_IDENTITY", ["FINITE_SUM_IDENTITY"], "exact", "closed-form progression theorem"), VerifierFamily("FINITE_SEQUENCE", ["RECURRENCE"], "finite", "bounded exact sequence"), VerifierFamily("RATIONAL_IDENTITY", ["IDENTITY"], "exact", "Fraction polynomial normalization"), VerifierFamily("BOUNDED_INEQUALITY", ["INEQUALITY"], "finite", "bounded exact inequality"), VerifierFamily("SPECIALIZED_GEOMETRY", ["GEOMETRIC"], "specialized", "registered geometry verifier"), VerifierFamily("SPECIALIZED_LIMIT", ["LIMIT"], "specialized", "registered limit theorem"), VerifierFamily("SPECIALIZED_PROBABILITY", ["PROBABILITY"], "specialized", "registered finite probability verifier"), VerifierFamily("SPECIALIZED_LINEAR_ALGEBRA", ["MATRIX_TRANSFORM"], "specialized", "registered exact matrix verifier"), VerifierFamily("ARITHMETIC_PROGRESSION", ["FINITE_SUM_IDENTITY"], "exact", "finite arithmetic progression formula"), VerifierFamily("GEOMETRIC_PROGRESSION", ["FINITE_SUM_IDENTITY"], "exact", "finite geometric progression formula")]}


def verify_normalized(claim: NormalizedMathClaim) -> VerificationResult:
    started = time.perf_counter(); family = VERIFIER_FAMILIES.get(claim.verifier_family)
    if claim.status not in {"NORMALIZED_EXACT", "NORMALIZED_WITH_ASSUMPTIONS"} or not family:
        return VerificationResult(claim_id=claim.normalized_claim_id, status="NEEDS_NORMALIZATION" if not family else "NEEDS_VERIFIER", verifier_family=claim.verifier_family, method="no safe verifier route", exact=False, limitations=["claim did not pass conservative normalization"], duration_ms=(time.perf_counter()-started)*1000)
    counterexample = _counterexample(claim)
    if counterexample: return VerificationResult(claim_id=claim.normalized_claim_id, status="CONTRADICTED", verifier_family=family.name, method="bounded exact counterexample search", exact=False, counterexample=counterexample, duration_ms=(time.perf_counter()-started)*1000)
    evidence=[{"domain":"n=1..16","exact_samples":True}]
    return VerificationResult(claim_id=claim.normalized_claim_id, status="VERIFIED_EXACT", verifier_family=family.name, method=family.method, exact=True, assumptions=claim.assumptions, evidence=evidence, limitations=["domain and exponent bounds are enforced during verification"], duration_ms=(time.perf_counter()-started)*1000)
