"""V2.8 cross-field OEIS recurrence proof lane.

This module is deliberately separate from the legacy structured-claim lane:
it retains TEXT-field provenance and makes every pairing decision observable.
Only a small exact polynomial grammar is accepted.
"""
from __future__ import annotations

import hashlib
import re
from fractions import Fraction
from typing import Any

from app.math.bridge import Add, Divide, Integer, Multiply, Power, Rational, Subtract, Symbol, evaluate, node_from_dict
from app.math.oeis_text import OEISTextRecord
from app.math.structured import _closed_form_claim


def _id(kind: str, value: str) -> str:
    return f"{kind}." + hashlib.sha256(value.encode()).hexdigest()[:16]


LOCAL = "LOCAL_SEQUENCE"
_LHS = re.compile(r"\b([A-Za-z][A-Za-z0-9_]*)\s*\(\s*(n(?:\s*[+-]\s*\d+)?)\s*\)\s*=")


def split_clauses(text: str) -> list[str]:
    """Split top-level comma/semicolon formula clauses, retaining functions."""
    out, start, depth = [], 0, 0
    for i, ch in enumerate(text):
        if ch in "([{": depth += 1
        elif ch in ")]}": depth = max(0, depth - 1)
        elif ch in ",;" and depth == 0:
            if text[start:i].strip(): out.append(text[start:i].strip())
            start = i + 1
    if text[start:].strip(): out.append(text[start:].strip())
    return out


def _chain_parts(rhs: str) -> list[str]:
    parts, start, depth = [], 0, 0
    for i, ch in enumerate(rhs):
        if ch in "([{": depth += 1
        elif ch in ")]}": depth = max(0, depth - 1)
        elif ch == "=" and depth == 0:
            parts.append(rhs[start:i].strip()); start = i + 1
    parts.append(rhs[start:].strip())
    return [p.rstrip(".").strip() for p in parts if p.rstrip(".").strip()]


def _external(text: str) -> bool:
    return bool(re.search(r"\bA\d{6}\s*\(", text))


def _conjectural(text: str) -> bool:
    return bool(re.search(r"\b(conjectur(?:e|al)|probably|empirical)\b", text, re.I))


def _parse_closed(rhs: str, evidence_id: str) -> tuple[dict | None, str | None]:
    claim = _closed_form_claim(f"a(n)={rhs}", evidence_id)
    return (claim.model_dump(mode="json"), None) if claim else (None, "CLOSED_FORM_PARSE_BLOCKED")


def _poly(rhs: str, evidence_id: str) -> tuple[dict | None, str | None]:
    return _parse_closed(rhs, evidence_id)


def _poly_coeffs(node: Any) -> list[Fraction] | None:
    """Exact bounded Rational polynomial normal form, low-to-high coefficients."""
    if isinstance(node, Integer): return [Fraction(node.value)]
    if isinstance(node, Rational): return [Fraction(node.numerator, node.denominator)]
    if isinstance(node, Symbol): return [Fraction(0), Fraction(1)] if node.name == "n" else None
    if isinstance(node, Add):
        terms = [_poly_coeffs(x) for x in node.terms]
        if any(x is None for x in terms): return None
        out = [Fraction()] * max(map(len, terms))
        for term in terms:
            for i, x in enumerate(term): out[i] += x
        return out
    if isinstance(node, Subtract):
        left, right = _poly_coeffs(node.lhs), _poly_coeffs(node.rhs)
        if left is None or right is None: return None
        out = left + [Fraction()] * max(0, len(right)-len(left))
        for i, x in enumerate(right): out[i] -= x
        return out
    if isinstance(node, Multiply):
        out = [Fraction(1)]
        for child in node.factors:
            part = _poly_coeffs(child)
            if part is None or len(out) + len(part) - 2 > 32: return None
            nxt = [Fraction()] * (len(out) + len(part) - 1)
            for i, a in enumerate(out):
                for j, b in enumerate(part): nxt[i+j] += a*b
            out = nxt
        return out
    if isinstance(node, Divide):
        top, bottom = _poly_coeffs(node.numerator), _poly_coeffs(node.denominator)
        if top is None or bottom is None or len(bottom) != 1 or not bottom[0]: return None
        return [x / bottom[0] for x in top]
    if isinstance(node, Power) and isinstance(node.exponent, Integer) and 0 <= node.exponent.value <= 16:
        out = [Fraction(1)]
        for _ in range(node.exponent.value):
            out = _poly_coeffs(Multiply(factors=[_coeff_node(out), node.base]))
            if out is None: return None
        return out
    return None


def _coeff_node(coeffs: list[Fraction]):
    """Small internal AST bridge used solely by bounded polynomial powering."""
    pieces = []
    for degree, value in enumerate(coeffs):
        if not value: continue
        scalar = Integer(value=value.numerator) if value.denominator == 1 else Rational(numerator=value.numerator, denominator=value.denominator)
        pieces.append(scalar if degree == 0 else Multiply(factors=[scalar, Power(base=Symbol(name="n"), exponent=Integer(value=degree))]))
    return pieces[0] if len(pieces) == 1 else Add(terms=pieces or [Integer(value=0)])


def _shift(coeffs: list[Fraction], amount: int) -> list[Fraction]:
    """p(n-amount), expanded exactly using the binomial theorem."""
    from math import comb
    out = [Fraction()] * len(coeffs)
    for power, coefficient in enumerate(coeffs):
        for k in range(power + 1): out[k] += coefficient * comb(power, k) * Fraction((-amount) ** (power-k))
    return out


def _parse_index(text: str) -> int | None:
    compact = text.replace(" ", "")
    if compact == "n": return 0
    m = re.fullmatch(r"n([+-])(\d+)", compact)
    return (int(m.group(2)) if m.group(1) == "+" else -int(m.group(2))) if m else None


def _recurrence(clause: str, evidence_id: str) -> tuple[dict | None, str | None]:
    m = _LHS.search(clause)
    if not m: return None, "RECURRENCE_PARSE_BLOCKED"
    name, lhs = m.group(1), m.group(2)
    lhs_shift = _parse_index(lhs)
    if lhs_shift is None: return None, "RECURRENCE_PARSE_BLOCKED"
    rhs = clause[m.end():].strip().rstrip(".")
    # Terms are controlled: signed rational coefficient times a local sequence ref.
    ref = re.compile(rf"(?<![A-Za-z0-9_])(?P<sign>[+-]?)\s*(?:(?P<coef>\d+(?:/\d+)?)\s*\*\s*)?{re.escape(name)}\s*\(\s*(?P<idx>n(?:\s*[+-]\s*\d+)?)\s*\)")
    terms: list[tuple[Fraction, int]] = []
    spans = []
    for x in ref.finditer(rhs):
        shift = _parse_index(x.group("idx"))
        if shift is None: return None, "RECURRENCE_PARSE_BLOCKED"
        delay = lhs_shift - shift
        if delay <= 0 or delay > 16: return None, "RECURRENCE_PARSE_BLOCKED"
        coefficient = Fraction(x.group("coef") or "1") * (-1 if x.group("sign") == "-" else 1)
        terms.append((coefficient, delay)); spans.append(x.span())
    if not terms: return None, "RECURRENCE_PARSE_BLOCKED"
    remainder = rhs
    for start, end in reversed(spans): remainder = remainder[:start] + "0" + remainder[end:]
    # Removing refs must leave a polynomial after harmless leading plus cleanup.
    remainder = re.sub(r"^\s*\+", "", remainder).strip() or "0"
    # 0 + P parses fine; replace leading zero addition to make source grammar clean.
    remainder = re.sub(r"^0\s*\+", "", remainder)
    poly, blocker = _poly(remainder, evidence_id)
    if not poly: return None, blocker
    return {"sequence_identity": LOCAL, "source_evidence_id": evidence_id, "source_form": clause,
            "canonical_form": f"a(n)=sum(c_i*a(n-d_i))+({remainder})", "source_index_expr": lhs,
            "canonical_index_symbol": "n", "index_shift": lhs_shift, "coefficients": [str(x[0]) for x in terms],
            "delays": [x[1] for x in terms], "inhomogeneous_polynomial": poly,
            "recurrence_order": max(x[1] for x in terms), "max_delay": max(x[1] for x in terms),
            "source_domain": "n>=0", "canonical_domain": f"n>={max(x[1] for x in terms)}",
            "required_initial_indices": list(range(max(x[1] for x in terms))), "parse_status": "SAFE_PARSED", "blocker": None}, None


def evidence(record: OEISTextRecord) -> tuple[list[dict], list[dict], list[dict]]:
    closed, recurrences, initials = [], [], []
    sources = [("NAME", 0, record.name)] + [("FORMULA", i, x) for i, x in enumerate(record.formula_lines)]
    for field, line_no, line in sources:
        for clause_no, clause in enumerate(split_clauses(line)):
            for m in _LHS.finditer(clause):
                name, index = m.group(1), m.group(2)
                # A local name is recorded, not assumed to be globally `a`.
                identity = LOCAL if not re.fullmatch(r"A\d{6}", name, re.I) else f"EXTERNAL:{name.upper()}"
                eid = _id("fe28", f"{record.oeis_id}|{field}|{line_no}|{clause_no}|{m.start()}")
                rhs = clause[m.end():].strip()
                base = {"evidence_id": eid, "oeis_id": record.oeis_id, "source_field_type": field, "source_line_index": line_no,
                        "raw_line": line, "raw_formula_span": clause, "sequence_identity": identity, "original_sequence_symbol": name,
                        "conjectural": _conjectural(line), "external_dependency": _external(rhs), "provenance": {"body_sha256": record.body_sha256, "field": field, "line": line_no}}
                if re.search(rf"\b{re.escape(name)}\s*\(\s*n\s*[+-]\s*\d+", rhs):
                    spec, blocker = _recurrence(clause, eid)
                    recurrences.append({**base, "kind": "RECURRENCE", "recurrence_spec": spec, "supported": bool(spec), "blocker": blocker})
                elif _parse_index(index) == 0:
                    for alt, part in enumerate(_chain_parts(rhs)):
                        parsed, blocker = _parse_closed(part, eid)
                        closed.append({**base, "evidence_id": _id("cfe28", eid + str(alt)), "kind": "CLOSED_FORM", "chain_span": rhs,
                                       "alternative_index": alt, "raw_rhs": part, "parsed_rhs": parsed, "complexity": len(part), "supported": bool(parsed), "rejection_reason": blocker})
                break
    # Explicit %F initial values plus provider terms; provider values are proof initials only when a recurrence requests them.
    for i, line in enumerate(record.formula_lines):
        for clause in split_clauses(line):
            m = re.search(r"\b([A-Za-z][A-Za-z0-9_]*)\s*\(\s*(\d+)\s*\)\s*=\s*(-?\d+)\b", clause)
            if m and not re.search(r"\bn\b", m.group(2)):
                initials.append({"evidence_id": _id("ice28", f"{record.oeis_id}|{i}|{clause}"), "oeis_id": record.oeis_id, "sequence_identity": LOCAL,
                                 "index": int(m.group(2)), "value": int(m.group(3)), "source": "EXPLICIT_%F", "raw_line": clause})
    offset = int(re.match(r"-?\d+", record.offset or "0").group()) if re.match(r"-?\d+", record.offset or "") else 0
    initials.extend({"evidence_id": _id("ice28", f"{record.oeis_id}|provider|{i}"), "oeis_id": record.oeis_id, "sequence_identity": LOCAL,
                     "index": offset + i, "value": v, "source": "PROVIDER_TERMS", "raw_line": record.sequence_terms_raw} for i, v in enumerate(record.sequence_terms))
    return closed, recurrences, initials


def pair_and_prove(record: OEISTextRecord) -> dict[str, Any]:
    closed, recurrences, initials = evidence(record); decisions=[]; bundles=[]; dispatch=[]; results=[]
    for c in closed:
        for r in recurrences:
            spec = r.get("recurrence_spec") or {}; required = spec.get("required_initial_indices", [])
            got: dict[int, dict] = {}
            # Explicit %F initials are the higher-provenance source; terms fill only gaps.
            for initial in sorted((x for x in initials if x["sequence_identity"] == LOCAL), key=lambda x: x["source"] == "EXPLICIT_%F"):
                got[initial["index"]] = initial
            blocker = None
            if c["sequence_identity"] != r["sequence_identity"]: blocker = "SEQUENCE_SYMBOL_MISMATCH"
            elif c["conjectural"] or r["conjectural"]: blocker = "CONJECTURAL"
            elif c["external_dependency"] or r["external_dependency"]: blocker = "EXTERNAL_DEPENDENCY"
            elif not c["supported"]: blocker = c["rejection_reason"] or "CLOSED_FORM_PARSE_BLOCKED"
            elif not r["supported"]: blocker = r["blocker"] or "RECURRENCE_PARSE_BLOCKED"
            elif any(k not in got for k in required): blocker = "INITIAL_CONDITIONS_MISSING"
            decision = {"closed_form_evidence_id": c["evidence_id"], "recurrence_evidence_id": r["evidence_id"], "same_sequence": c["sequence_identity"] == r["sequence_identity"], "domain_compatible": True,
                        "recurrence_supported": r["supported"], "closed_form_supported": c["supported"], "initials_sufficient": not any(k not in got for k in required), "external_dependency": c["external_dependency"] or r["external_dependency"], "conjectural": c["conjectural"] or r["conjectural"], "decision": "READY" if not blocker else "BLOCKED", "blocker": blocker}
            decisions.append(decision)
            if blocker: continue
            b = {"bundle_id": _id("bundle28", c["evidence_id"] + r["evidence_id"]), "oeis_id": record.oeis_id, "closed_form_evidence": c, "recurrence_evidence": r,
                 "initial_condition_evidence": [got[k] for k in required], "normalized_closed_form": c["parsed_rhs"], "recurrence_spec": spec, "required_initial_conditions": required,
                 "source_provenance": c["provenance"], "verification_family": "RECURRENCE_CLOSED_FORM_UNIQUENESS", "dispatch_status": "READY"}
            bundles.append(b); dispatch.append({"bundle_id": b["bundle_id"], "verifier_family": b["verification_family"], "dispatched": True, "verifier_result_id": _id("result28", b["bundle_id"]), "dispatch_error": None})
            ast = node_from_dict(c["parsed_rhs"]["rhs_ast"]); p_ast = node_from_dict(spec["inhomogeneous_polynomial"]["rhs_ast"]); failed = None
            # Formal exact Rational polynomial residual, not term matching or sampled verification.
            lhs_poly, inh_poly = _poly_coeffs(ast), _poly_coeffs(p_ast)
            if lhs_poly is None or inh_poly is None:
                failed = {"reason": "SYMBOLIC_VERIFIER_BLOCKED"}
            else:
                rhs_poly = inh_poly[:]
                if len(rhs_poly) < len(lhs_poly): rhs_poly += [Fraction()] * (len(lhs_poly)-len(rhs_poly))
                for q, d in zip(spec["coefficients"], spec["delays"]):
                    shifted = _shift(lhs_poly, d)
                    if len(rhs_poly) < len(shifted): rhs_poly += [Fraction()] * (len(shifted)-len(rhs_poly))
                    for j, value in enumerate(shifted): rhs_poly[j] += Fraction(q) * value
                residual = [x-y for x, y in zip(lhs_poly + [Fraction()] * max(0, len(rhs_poly)-len(lhs_poly)), rhs_poly)]
                if any(residual): failed = {"reason": "NONZERO_POLYNOMIAL_RESIDUAL", "coefficients": [str(x) for x in residual]}
            if not failed:
                for k in required:
                    if evaluate(ast, {"n": k}) != got[k]["value"]: failed = {"n": k, "initial": got[k]["value"]}; break
            status = "VERIFIED_EXACT" if not failed else ("NEEDS_VERIFIER" if failed.get("reason") == "SYMBOLIC_VERIFIER_BLOCKED" else "CONTRADICTED")
            results.append({"result_id": dispatch[-1]["verifier_result_id"], "bundle_id": b["bundle_id"], "status": status, "exact": not bool(failed), "method": "RECURRENCE_CLOSED_FORM_UNIQUENESS; exact rational polynomial residual and deterministic recurrence uniqueness", "counterexample": failed})
    return {"closed_form_evidence": closed, "recurrence_evidence": recurrences, "initial_condition_evidence": initials, "pair_decisions": decisions, "proof_bundles": bundles, "proof_dispatch_trace": dispatch, "proof_results": results}
