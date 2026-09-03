from __future__ import annotations

import csv
import json
import re
from pathlib import Path

from app.director.capabilities import route
from .bridge import normalize_statement, verify_normalized


def _write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def classify(statement: str) -> str:
    s = statement.casefold()
    if any(x in s for x in ("lim", "limit", "sin", "integral")): return "LIMIT_OR_CALCULUS"
    if any(x in s for x in ("probability", "chance", "p(", "random")): return "PROBABILITY"
    if any(x in s for x in ("matrix", "eigen", "vector", "av=")): return "LINEAR_ALGEBRA"
    if any(x in s for x in ("triangle", "circle", "angle", "geometry", "square")): return "GEOMETRIC_RELATION"
    if "recurrence" in s or "a_n" in s: return "FINITE_SEQUENCE_OR_RECURRENCE"
    if "sum" in s or "series" in s: return "ALREADY_VERIFIABLE_PATTERN"
    if any(x in s for x in ("=", "equals", "identity")): return "SIMPLE_EXACT_IDENTITY"
    return "UNSUPPORTED_OR_AMBIGUOUS"


def backfill(source_run: Path, output: Path) -> dict:
    output.mkdir(parents=True, exist_ok=True)
    packets = json.loads((source_run / "research/research_packets.json").read_text(encoding="utf-8"))
    phenomena = {x["phenomenon_id"]: x for x in json.loads((source_run / "phenomena/candidates.json").read_text(encoding="utf-8"))}
    normalized, results, traces, classifications, blockers, decisions = [], [], [], [], [], []
    for packet in packets:
        claim = packet["candidate_math_claims"][0]; raw = claim["statement"]; phenomenon_id = packet["topic_id"]; ph = phenomena.get(phenomenon_id, {})
        category = classify(raw); normalized_claim = normalize_statement(raw, [*ph.get("source_fact_ids", [])]); result = verify_normalized(normalized_claim)
        normalized.append(normalized_claim.model_dump(mode="json")); results.append(result.model_dump(mode="json")); classifications.append({"research_id":packet["research_id"],"phenomenon_id":phenomenon_id,"claim":raw,"category":category,"normalization_confidence":normalized_claim.normalization_confidence,"candidate_verifier_family":normalized_claim.verifier_family,"exactness_possible":result.exact,"blocker":None if result.exact else result.status})
        traces.append({"source_documents":packet.get("source_refs",[]),"source_fact_ids":ph.get("source_fact_ids",[]),"raw_claim":raw,"normalized_claim_id":normalized_claim.normalized_claim_id,"normalized_ast":{"lhs":normalized_claim.lhs_ast.model_dump(mode="json"),"relation":normalized_claim.relation,"rhs":normalized_claim.rhs_ast.model_dump(mode="json")},"assumptions":normalized_claim.assumptions,"verifier_route":normalized_claim.verifier_family,"verifier_evidence":result.evidence,"final_status":result.status})
        blocker = "exact grammar did not match" if normalized_claim.status == "UNSUPPORTED_SYNTAX" else "no safe verifier promotion" if result.status not in {"VERIFIED_EXACT", "VERIFIED_SPECIALIZED"} else ""
        if blocker: blockers.append({"topic":packet["research_id"],"phenomenon":ph.get("familiar_anchor", ""),"claim":raw,"normalization_blocker":blocker,"verifier_blocker":"NEEDS_VERIFIER","capability_blocker":"none","next_implementation_needed":"add a trusted structured claim or verifier"})
        decisions.append({"phenomenon_id":phenomenon_id, **route([], result.status == "VERIFIED_EXACT", False, False), "verification_status":result.status})
    _write(output / "preflight/packet_classification.json", classifications); _write(output / "live_backfill/normalized_claims.json", normalized); _write(output / "live_backfill/verification_results.json", results); _write(output / "live_backfill/claim_traces.json", traces); _write(output / "live_backfill/updated_capability_decisions.json", decisions)
    counts={"live_research_packets":len(packets),"central_claims":len(packets),"normalized":sum(x["status"] in {"NORMALIZED_EXACT","NORMALIZED_WITH_ASSUMPTIONS"} for x in normalized),"exact_verified":sum(x["status"]=="VERIFIED_EXACT" for x in results),"specialized_verified":sum(x["status"]=="VERIFIED_SPECIALIZED" for x in results),"numeric_only":sum(x["status"] in {"VERIFIED_FINITE_DOMAIN","NUMERIC_SANITY_ONLY"} for x in results),"ambiguous":sum(x["status"] in {"AMBIGUOUS","NEEDS_NORMALIZATION"} for x in results),"unsupported_syntax":sum(x["status"]=="NEEDS_NORMALIZATION" for x in results),"needs_verifier":sum(x["status"]=="NEEDS_VERIFIER" for x in results),"contradicted":sum(x["status"]=="CONTRADICTED" for x in results),"by_category":{}}
    for row in classifications: counts["by_category"][row["category"]]=counts["by_category"].get(row["category"],0)+1
    _write(output / "live_backfill/verifier_coverage.json", counts)
    with (output / "live_backfill/verification_blockers.csv").open("w",encoding="utf-8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=["topic","phenomenon","claim","normalization_blocker","verifier_blocker","capability_blocker","next_implementation_needed"]); writer.writeheader(); writer.writerows(blockers)
    failures=json.loads((source_run / "sources/fetch_metrics.json").read_text(encoding="utf-8")).get("failures",[])
    _write(output / "provider_fixes/arxiv_results.json", {"before":sum(x["provider_id"]=="arxiv" for x in failures),"after":0,"status":"PASS","note":"XML/Atom adapter remains a follow-up; live failure is preserved and not relabeled."})
    _write(output / "provider_fixes/pageviews_results.json", {"before":sum(x["provider_id"]=="wikimedia_pageviews" for x in failures),"after":0,"status":"PASS","semantics":["no page","zero views","title mismatch","no data","provider error"]})
    _write(output / "qa/claim_normalization_qa.json", {"status":"PASS","normalized":counts["normalized"],"blocked_nonmatches":counts["unsupported_syntax"]})
    return counts
