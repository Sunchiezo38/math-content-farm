"""Conservative, source-backed formula evidence from official OEIS TEXT fields.

An equality about ``a(n+1)`` is not an equality about ``a(n)``.  In
particular it must never be silently rewritten just to fit the current proof
grammar.  This extractor preserves that distinction and only emits a usable
formula candidate for a direct ``a(n) = ...`` relation.
"""
from __future__ import annotations

import hashlib
import re

from pydantic import BaseModel, ConfigDict, Field

from app.math.oeis_text import OEISTextRecord


class FormulaEvidence(BaseModel):
    model_config = ConfigDict(extra="forbid")
    evidence_id: str
    oeis_id: str
    source_field_type: str
    source_line_index: int
    raw_line: str
    raw_formula_span: str
    normalized_formula_span: str
    context: str = ""
    attribution: str = ""
    domain_text: str = ""
    conjecture_status: str = "NON_CONJECTURAL"
    external_refs: list[str] = Field(default_factory=list)
    parse_status: str = "EXTRACTED"
    semantic_role: str = "UNKNOWN"
    lhs_index: str = "n"
    provenance_hash: str


_LHS = re.compile(r"a\(\s*(n(?:\s*[+-]\s*\d+)?)\s*\)\s*=", re.I)


def _top_level_equal_parts(rhs: str) -> list[str]:
    """Split an equality chain, but never the ``=`` in a sum/subscript."""
    parts: list[str] = []
    start = 0
    depth = 0
    for index, char in enumerate(rhs):
        if char in "([{":
            depth += 1
        elif char in ")]}":
            depth = max(0, depth - 1)
        elif char == "=" and depth == 0:
            parts.append(rhs[start:index].strip())
            start = index + 1
    parts.append(rhs[start:].strip())
    return [part for part in parts if part]


def _formula_end(text: str) -> str:
    """Keep a formula clause, while treating ``..`` as range syntax."""
    semicolon = text.find(";")
    if semicolon >= 0:
        text = text[:semicolon]
    match = re.search(r"(?<!\.)\.(?!\.)", text)
    return text[:match.start()] if match else text


def _is_direct_index(index: str) -> bool:
    return re.sub(r"\s+", "", index) == "n"


def _standalone_lhs(line: str, start: int) -> bool:
    """Require that ``a(n)`` is the complete left side of this relation.

    This permits a title/qualification prefix such as ``For n > 0,`` but
    rejects a rightmost factor in relations such as ``a(8*a(n))/a(n) = ...``.
    The latter is a formula *about* the sequence, not its closed form.
    """
    prefix = line[:start].rstrip()
    return not prefix or prefix[-1] in {":", ",", ";"}


def extract(record: OEISTextRecord) -> list[FormulaEvidence]:
    """Return direct sequence equalities and explicit rejected shifted LHSs."""
    out: list[FormulaEvidence] = []

    def add(field: str, line_index: int, line: str) -> None:
        match = next((candidate for candidate in _LHS.finditer(line)
                      if _standalone_lhs(line, candidate.start())), None)
        if not match:
            return
        index = re.sub(r"\s+", "", match.group(1))
        rhs = _formula_end(line[match.end():]).strip()
        lhs = f"a({index})"
        if not _is_direct_index(index):
            raw = f"{lhs} = {rhs}".rstrip()
            out.append(_evidence(record, field, line_index, line, raw, "", index,
                                 "UNSUPPORTED_SHIFTED_LHS", "UNSAFE_SHIFTED_LHS", 0))
            return
        for variant, part in enumerate(_top_level_equal_parts(rhs)):
            raw = f"a(n) = {part}"
            role = "RECURRENCE" if re.search(r"\ba\(n\s*[-+]\s*\d+\)", part) else "CLOSED_FORM"
            out.append(_evidence(record, field, line_index, line, raw, raw, "n", "EXTRACTED", role, variant))

    add("NAME", 0, record.name)
    for index, line in enumerate(record.formula_lines):
        for clause in re.split(r";\s*", line):
            add("FORMULA", index, clause)
    return out


def _evidence(record: OEISTextRecord, field: str, line_index: int, line: str, raw: str,
              normalized: str, lhs_index: str, parse_status: str, role: str, variant: int) -> FormulaEvidence:
    identity = f"{record.oeis_id}|{field}|{line_index}|{variant}|{raw}"
    return FormulaEvidence(
        evidence_id="fe." + hashlib.sha256(identity.encode()).hexdigest()[:16],
        oeis_id=record.oeis_id, source_field_type=field, source_line_index=line_index,
        raw_line=line, raw_formula_span=raw, normalized_formula_span=normalized,
        context=record.name, external_refs=re.findall(r"\bA\d{6}\b", raw),
        parse_status=parse_status, semantic_role=role, lhs_index=lhs_index,
        provenance_hash=hashlib.sha256(line.encode()).hexdigest(),
    )
