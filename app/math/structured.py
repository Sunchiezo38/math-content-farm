"""Bounded ingestion of provider-owned mathematical records.

This lane deliberately does not reuse prose ``SourceProvider`` objects.  A
record is only accepted when the provider labels the field as formula or
recurrence, and every subsequent parse remains in the existing safe AST.
"""
from __future__ import annotations

import hashlib
import re
from abc import ABC, abstractmethod
from datetime import datetime, timezone
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from app.math.bridge import Add, Divide, Integer, Multiply, NormalizedMathClaim, Power, Subtract, Symbol, normalize_statement, verify_normalized
from app.math.harvest import benchmark_status, claim_signature
from app.idea_miner.http import SafeHttpClient, digest

MAX_RECORD_FIELDS = 32
MAX_FIELD_LENGTH = 512


def _id(prefix: str, value: str) -> str:
    return f"{prefix}.{hashlib.sha256(value.encode('utf-8')).hexdigest()[:16]}"


class MathRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")
    schema_version: str = "1.0"
    math_record_id: str
    provider_id: str
    record_type: Literal["SEQUENCE", "IDENTITY", "RECURRENCE", "CLOSED_FORM", "FORMULA_REFERENCE", "COMBINATORIAL_RELATION", "ALGEBRAIC_RELATION", "SPECIAL_FUNCTION_RELATION"]
    canonical_locator: str
    title: str = Field(max_length=512)
    description: str = Field(default="", max_length=2000)
    subject_tags: list[str] = Field(default_factory=list, max_length=32)
    formula_fields: list[dict[str, str]] = Field(default_factory=list, max_length=MAX_RECORD_FIELDS)
    sequence_terms: list[int] = Field(default_factory=list, max_length=128)
    recurrence_fields: list[dict[str, str]] = Field(default_factory=list, max_length=MAX_RECORD_FIELDS)
    variable_metadata: dict[str, str] = Field(default_factory=dict)
    source_refs: list[dict[str, str]] = Field(default_factory=list, max_length=32)
    related_record_ids: list[str] = Field(default_factory=list, max_length=32)
    authority_role: str
    license: dict[str, Any]
    attribution: dict[str, Any]
    retrieved_at: str
    source_revision: str | None = None
    content_hash: str
    snapshot_path: str = ""

    def canonical_hash(self) -> str:
        value = self.model_dump(mode="json", exclude={"retrieved_at", "snapshot_path"})
        return digest(__import__("json").dumps(value, sort_keys=True, separators=(",", ":")))


class StructuredClaimRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")
    schema_version: str = "1.0"
    structured_claim_id: str
    math_record_id: str
    claim_kind: Literal["FORMULA", "CLOSED_FORM", "RECURRENCE", "IDENTITY", "COMBINATORIAL_RELATION"]
    raw_formula: str = Field(max_length=MAX_FIELD_LENGTH)
    raw_context: str = Field(default="", max_length=512)
    formula_field_name: str
    variable_bindings: dict[str, str] = Field(default_factory=dict)
    index_bindings: dict[str, str] = Field(default_factory=dict)
    assumptions: list[str] = Field(default_factory=list, max_length=16)
    provenance: dict[str, str]
    parser_profile: str = "structured-controlled-v1"
    parse_status: Literal["EXTRACTED", "SAFE_PARSED", "UNSUPPORTED", "BAD_PARSE", "CONJECTURAL"] = "EXTRACTED"
    canonical_claim_id: str | None = None
    verification_status: str = "NOT_RUN"
    novelty_status: str = "NOT_RUN"


class StructuredMathProvider(ABC):
    """Provider boundary; implementations must expose only official endpoints."""
    provider_id: str
    enabled_by_default = True
    authority_role = "PRIMARY_REFERENCE"
    rate_limit_policy = "bounded client interval and Retry-After"

    def __init__(self, client: SafeHttpClient | None = None):
        self.client = client or SafeHttpClient(min_interval=1.0, max_bytes=1_000_000)

    @abstractmethod
    def search_records(self, query: str, *, limit: int = 3) -> list[dict[str, Any]]: ...
    @abstractmethod
    def fetch_record(self, record_hint: dict[str, Any]) -> MathRecord: ...
    @abstractmethod
    def normalize_record(self, payload: dict[str, Any]) -> MathRecord: ...
    @abstractmethod
    def extract_structured_claims(self, record: MathRecord) -> list[StructuredClaimRecord]: ...


class OEISProvider(StructuredMathProvider):
    """Small, replayable OEIS JSON client; searches are capped by the harvest."""
    provider_id = "oeis"
    base_url = "https://oeis.org"
    allowed_domains = {"oeis.org"}

    def search_records(self, query: str, *, limit: int = 3) -> list[dict[str, Any]]:
        data = self.client.get_json(f"{self.base_url}/search", provider_id=self.provider_id, allowed_domains=self.allowed_domains,
                                    params={"q": query, "fmt": "json", "start": 0})
        results = data if isinstance(data, list) else (data or {}).get("results", [])
        return list(results)[:min(limit, 5)]

    def fetch_record(self, record_hint: dict[str, Any]) -> MathRecord:
        number = int(record_hint["number"])
        data = self.client.get_json(f"{self.base_url}/search", provider_id=self.provider_id, allowed_domains=self.allowed_domains,
                                    params={"q": f"id:A{number:06d}", "fmt": "json"})
        results = data if isinstance(data, list) else (data or {}).get("results", [])
        if not results:
            raise ValueError("OEIS record not found")
        return self.normalize_record(results[0])

    def normalize_record(self, payload: dict[str, Any]) -> MathRecord:
        number = int(payload["number"]); aid = f"A{number:06d}"
        formulas = [{"name": f"formula[{i}]", "value": str(x)[:MAX_FIELD_LENGTH]} for i,x in enumerate(payload.get("formula", [])) if str(x).strip()][:MAX_RECORD_FIELDS]
        # Structural classification lives here without a circular import.
        recurrence_re=re.compile(r"^\s*([A-Za-z]\w*)\s*\(\s*n\s*\)\s*=.*\1\s*\(\s*n\s*[-+]\s*\d+\s*\)",re.S)
        recurrences = [x for x in formulas if recurrence_re.search(x["value"].split("._")[0].replace(" ",""))]
        terms = [int(x) for x in str(payload.get("data", "")).split(",") if re.fullmatch(r"-?\d+", x.strip())][:128]
        content = "\n".join(x["value"] for x in formulas)
        return MathRecord(math_record_id=f"oeis.{aid}", provider_id=self.provider_id, record_type="SEQUENCE",
            canonical_locator=f"https://oeis.org/{aid}", title=str(payload.get("name", aid))[:512], description=str(payload.get("comment", [""])[0] if payload.get("comment") else "")[:2000],
            subject_tags=list(dict.fromkeys(x.strip() for x in (payload.get("keyword", "").split(",") if isinstance(payload.get("keyword", ""),str) else payload.get("keyword", [])) if x.strip()))[:32], formula_fields=formulas, sequence_terms=terms, recurrence_fields=recurrences,
            variable_metadata={"n": "nonnegative integer"}, source_refs=[{"locator": f"https://oeis.org/{aid}", "label": aid}], related_record_ids=[], authority_role="AUTHORITATIVE_SEQUENCE_DATABASE",
            license={"license_name": "OEIS terms; attribution required", "redistribution": "bounded metadata snapshot"}, attribution={"required": True, "text": f"OEIS {aid}"},
            retrieved_at=datetime.now(timezone.utc).isoformat(), source_revision=str(payload.get("revision", "")) or None, content_hash=digest(content), snapshot_path="")

    def extract_structured_claims(self, record: MathRecord) -> list[StructuredClaimRecord]:
        claims=[]
        recurrence_ids={x['name'] for x in record.recurrence_fields}
        for field in record.formula_fields:
            raw=field["value"]
            if any(word in raw.casefold() for word in ("conjecture", "conjectural", "probably", "empirical")):
                status="CONJECTURAL"
            else: status="EXTRACTED"
            # A formula field can contain prose, but is still provenance-qualified; parser decides later.
            compact=re.sub(r"\s+","",raw.split("._")[0])
            structural_recurrence=bool(re.match(r"^([A-Za-z]\w*)\(n\)=.*\1\(n[-+]\d+\)",compact))
            claims.append(StructuredClaimRecord(structured_claim_id=_id("structured", record.math_record_id + field["name"] + raw), math_record_id=record.math_record_id,
                claim_kind="RECURRENCE" if field["name"] in recurrence_ids or structural_recurrence else "CLOSED_FORM", raw_formula=raw, raw_context=record.title, formula_field_name=field["name"],
                variable_bindings=record.variable_metadata, provenance={"provider": record.provider_id, "locator": record.canonical_locator, "revision": record.source_revision or "", "field": "formula", "field_index": field["name"]}, parse_status=status))
        return claims


class StructuredProviderRegistry:
    def __init__(self, providers: list[type[StructuredMathProvider]] | None = None):
        self.providers = providers or [OEISProvider]
    def enabled(self) -> list[type[StructuredMathProvider]]:
        return [p for p in self.providers if p.enabled_by_default]


def term_cross_check(claim: NormalizedMathClaim, terms: list[int], *, start_index: int = 0) -> dict[str, Any]:
    """Exact sanity evidence only; it is intentionally never a proof."""
    from app.math.bridge import evaluate
    mismatches=[]
    for offset, expected in enumerate(terms[:16]):
        n=start_index+offset
        try: actual=evaluate(claim.rhs_ast, {"n":n})
        except ValueError: return {"status":"BAD_PARSE", "checked":offset, "proof":False}
        if actual.denominator != 1 or actual.numerator != expected: mismatches.append({"n":n,"expected":expected,"actual":str(actual)})
    return {"status":"CONTRADICTED" if mismatches else "TERMS_MATCH", "checked":min(len(terms),16), "proof":False, "mismatches":mismatches}


def _closed_form_claim(text: str, record_id: str) -> NormalizedMathClaim | None:
    """Parse only ``a(n) =`` followed by bounded arithmetic in n.

    It is a syntax parser, not an interpretation of sequence prose.  The
    artificial ``sequence_value`` LHS purposely has no verifier family: terms
    can corroborate it, while proof requires a recurrence or dedicated family.
    """
    match=re.search(r"\ba\s*\(\s*n\s*\)\s*=\s*([^.;]+)", text, re.I)
    if not match: return None
    rhs=match.group(1).strip().replace(" ", "")
    if not re.fullmatch(r"[0-9n+\-*/^()]+", rhs): return None
    rhs=re.sub(r"(?<=[0-9n)])(?=[n(])", "*", rhs)
    tokens=re.findall(r"\d+|n|[()+\-*/^]", rhs)
    if "".join(tokens) != rhs or len(tokens)>96: return None
    pos=0
    def expression(min_bp=0):
        nonlocal pos
        if pos>=len(tokens): raise ValueError("unexpected end")
        tok=tokens[pos]; pos+=1
        if tok=="(": left=expression();
        elif tok=="n": left=Symbol(name="n")
        elif tok.isdigit(): left=Integer(value=int(tok))
        elif tok=="-": left=Subtract(lhs=Integer(value=0),rhs=expression(30))
        else: raise ValueError("invalid atom")
        if tok=="(" and (pos>=len(tokens) or tokens[pos]!=")"): raise ValueError("unclosed group")
        if tok=="(": pos+=1
        bp={"+":10,"-":10,"*":20,"/":20,"^":30}
        while pos<len(tokens) and tokens[pos] in bp and bp[tokens[pos]]>=min_bp:
            op=tokens[pos]; pos+=1; right=expression(bp[op]+(0 if op=="^" else 1))
            left={"+":lambda:Add(terms=[left,right]), "-":lambda:Subtract(lhs=left,rhs=right), "*":lambda:Multiply(factors=[left,right]), "/":lambda:Divide(numerator=left,denominator=right), "^":lambda:Power(base=left,exponent=right)}[op]()
        return left
    try:
        ast=expression()
        if pos!=len(tokens): return None
    except (ValueError, IndexError): return None
    return NormalizedMathClaim(normalized_claim_id=_id("normalized", record_id+rhs),source_fact_ids=[record_id],raw_statement=text,claim_type="IDENTITY",lhs_ast=Symbol(name="sequence_value"),relation="=",rhs_ast=ast,variable_domains={"n":"nonnegative integer"},assumptions=["provider formula field"],quantifiers="for n in the provider sequence domain",verifier_family="SEQUENCE_CLOSED_FORM",normalization_method="structured arithmetic closed-form grammar v1",normalization_confidence=1.0,status="NORMALIZED_WITH_ASSUMPTIONS")


def route_structured_claim(claim: StructuredClaimRecord, record: MathRecord) -> tuple[StructuredClaimRecord, NormalizedMathClaim | None, dict[str, Any] | None, Any | None]:
    if claim.parse_status == "CONJECTURAL":
        return claim, None, None, None
    # OEIS labels formula fields, but parser accepts only an isolated equality; prose is not mined.
    text = re.sub(r"^\s*(?:%[A-Z]\s+)?", "", claim.raw_formula).strip().rstrip(".")
    normalized = normalize_statement(text, [claim.math_record_id])
    if normalized.status == "UNSUPPORTED_SYNTAX":
        normalized = _closed_form_claim(text, claim.math_record_id) or normalized
    if normalized.status == "UNSUPPORTED_SYNTAX":
        return claim.model_copy(update={"parse_status":"UNSUPPORTED"}), normalized, None, None
    sanity = term_cross_check(normalized, record.sequence_terms) if record.sequence_terms and claim.claim_kind == "CLOSED_FORM" else None
    result = verify_normalized(normalized)
    novelty = benchmark_status(record.title, normalized)
    updated=claim.model_copy(update={"parse_status":"SAFE_PARSED", "canonical_claim_id":claim_signature(normalized), "verification_status":result.status, "novelty_status":novelty})
    return updated, normalized, sanity, result
