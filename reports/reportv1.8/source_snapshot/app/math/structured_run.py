from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from .extraction import extract_formula_evidence, link_formula_to_fact, parse_formula_candidate, verify_formula_candidate


def _read(path: Path, default):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default


def run_structured_extraction(input_dir: Path, output_dir: Path) -> dict[str, Any]:
    output_dir.mkdir(parents=True, exist_ok=True)
    sources = [_read(p, {}) for p in sorted((input_dir / "sources/snapshots").glob("*.json"))]
    facts = _read(input_dir / "facts/fact_candidates.json", [])
    fact_by_source = {sid: fact for fact in facts for sid in fact.get("source_document_ids", [])}
    evidence_out, candidates_out, results_out, bundles_out, gaps = [], [], [], [], []
    seen: set[str] = set()
    for source in sources:
        if not source.get("source_document_id"):
            continue
        evidence = extract_formula_evidence(source, {"title": source.get("title", "")})
        candidates = [parse_formula_candidate(item) for item in evidence]
        fact = fact_by_source.get(source["source_document_id"], {"fact_id": "", "source_fact_ids": [], "source_document_ids": [source["source_document_id"]], "statement": source.get("title", "")})
        bundles_out.append(link_formula_to_fact(source, fact, evidence, candidates).model_dump(mode="json"))
        evidence_out.extend(item.model_dump(mode="json") for item in evidence)
        for candidate in candidates:
            key = candidate.normalized_formula_text.casefold()
            if key in seen:
                continue
            seen.add(key)
            candidate, claim, result = verify_formula_candidate(candidate, fact.get("source_fact_ids", []))
            candidates_out.append(candidate.model_dump(mode="json"))
            if claim:
                results_out.append({"candidate": candidate.model_dump(mode="json"), "claim": claim.model_dump(mode="json"), "result": result.model_dump(mode="json") if result else None})
        if not evidence:
            gaps.append({"raw_formula":"", "provider":source.get("provider_id"), "source":source.get("canonical_url"), "parser_status":"NO_FORMULA", "unsupported_construct":"snapshot omitted formula-bearing field", "candidate_importance":"unknown", "next_parser_extension":"provider enrichment", "safety_risk":"none"})
    coverage = {"research_packets_audited":len(_read(input_dir / "research/research_packets.json", [])), "source_documents_enriched":len(sources), "formula_bearing_docs":len({x["source_document_id"] for x in evidence_out}), "structured_math_evidence":len(evidence_out), "formula_candidates":len(candidates_out), "relevant_formula_candidates":sum(1 for x in bundles_out if x["selected_formula_candidate_id"]), "safe_parsed":sum(1 for x in candidates_out if x["status"] == "READY_FOR_SAFE_PARSE"), "exact_verified":sum(1 for x in results_out if x["result"] and x["result"]["status"] == "VERIFIED_EXACT"), "ambiguous":sum(1 for x in candidates_out if x["status"] == "AMBIGUOUS"), "unsupported":sum(1 for x in candidates_out if x["status"] == "UNSUPPORTED"), "non_claim_formulas":sum(1 for x in candidates_out if x["status"] == "NON_CLAIM_FORMULA"), "context_link_failures":sum(1 for x in bundles_out if not x["selected_formula_candidate_id"]), "hooklab_unlocked":0, "by_provider":{}}
    for item in evidence_out:
        coverage["by_provider"].setdefault(item["source_provider"], {"evidence":0,"candidates":0}); coverage["by_provider"][item["source_provider"]]["evidence"] += 1
    for item in candidates_out:
        provider = next((x["source_provider"] for x in evidence_out if x["evidence_id"] in item["structured_evidence_ids"]), "unknown")
        coverage["by_provider"].setdefault(provider, {"evidence":0,"candidates":0}); coverage["by_provider"][provider]["candidates"] += 1
    for name, value in {"structured_math_evidence.json":evidence_out,"formula_candidates.json":candidates_out,"claim_evidence_bundles.json":bundles_out,"verification_results.json":results_out,"structured_math_coverage.json":coverage}.items():
        (output_dir / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with (output_dir / "parser_gap_report.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["raw_formula","provider","source","parser_status","unsupported_construct","candidate_importance","next_parser_extension","safety_risk"]); writer.writeheader(); writer.writerows(gaps)
    return coverage
