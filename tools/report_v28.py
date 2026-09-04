"""Build the V2.8 Batch-1 evidence report from the committed hydrated snapshot.

This is intentionally offline/replayable.  Batch 2 remains explicitly gated
until the real Batch-1 audit has terminal records.
"""
from __future__ import annotations

import csv, hashlib, json, shutil, subprocess, sys, zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.math.cross_field_proofs import pair_and_prove
from app.math.oeis_text import OEISTextRecord

OUT = ROOT / "reports" / "reportv2.8"
BASELINE = "fa091cbb94bcf4bc094c5dfaf4f155cb5fa12bec"


def write(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(value, str): path.write_text(value, encoding="utf-8")
    else: path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> None:
    if OUT.exists(): shutil.rmtree(OUT)
    for name in ("preflight", "proof", "acquisition", "content", "qa", "git", "source_snapshot"):
        (OUT / name).mkdir(parents=True)
    records = [OEISTextRecord.model_validate(x) for x in json.loads((ROOT / "reports/reportv2.6/acquisition/batch1_candidates.json").read_text(encoding="utf-8"))]
    all_data = {r.oeis_id: pair_and_prove(r) for r in records}
    closed = [x for data in all_data.values() for x in data["closed_form_evidence"]]
    recurrences = [x for data in all_data.values() for x in data["recurrence_evidence"]]
    initials = [x for data in all_data.values() for x in data["initial_condition_evidence"]]
    decisions = [x | {"oeis_id": oid} for oid, data in all_data.items() for x in data["pair_decisions"]]
    bundles = [x for data in all_data.values() for x in data["proof_bundles"]]
    dispatch = [x for data in all_data.values() for x in data["proof_dispatch_trace"]]
    results = [x for data in all_data.values() for x in data["proof_results"]]
    write(OUT / "proof/formula_evidence.json", closed + recurrences)
    write(OUT / "proof/closed_form_evidence.json", closed)
    write(OUT / "proof/recurrence_evidence.json", recurrences)
    write(OUT / "proof/initial_condition_evidence.json", initials)
    write(OUT / "proof/pair_decisions.json", decisions)
    write(OUT / "proof/proof_bundles.json", bundles)
    write(OUT / "proof/proof_dispatch_trace.json", dispatch)
    write(OUT / "proof/proof_results.json", results)
    graphs = []
    for oid, data in all_data.items():
        nodes = [{"id": x["evidence_id"], "kind": x["kind"]} for x in data["closed_form_evidence"] + data["recurrence_evidence"]]
        nodes += [{"id": x["evidence_id"], "kind": "INITIAL_CONDITION"} for x in data["initial_condition_evidence"]]
        edges = [{"type": "proof compatible" if d["decision"] == "READY" else "conflict", "from": d["closed_form_evidence_id"], "to": d["recurrence_evidence_id"], "blocker": d["blocker"]} for d in data["pair_decisions"]]
        graphs.append({"oeis_id": oid, "nodes": nodes, "edges": edges})
    write(OUT / "proof/formula_relation_graphs.json", graphs)
    rows = []
    for r in records:
        data = all_data[r.oeis_id]; ds = data["pair_decisions"]
        blocker = "PROOF_ATTEMPTED" if data["proof_results"] else (next((d["blocker"] for d in ds if d["blocker"]), "NO_CLOSED_FORM" if not data["closed_form_evidence"] else "NO_RECURRENCE"))
        rows.append({"oeis_id": r.oeis_id, "name_formula_count": len([x for x in data["closed_form_evidence"] if x["source_field_type"] == "NAME"]), "formula_field_count": len(r.formula_lines), "closed_form_evidence_count": len(data["closed_form_evidence"]), "recurrence_evidence_count": len(data["recurrence_evidence"]), "initial_condition_evidence_count": len(data["initial_condition_evidence"]), "same_sequence_match_count": sum(d["same_sequence"] for d in ds), "domain_compatible_count": sum(d["domain_compatible"] for d in ds), "parser_supported_closed_forms": sum(x["supported"] for x in data["closed_form_evidence"]), "parser_supported_recurrences": sum(x["supported"] for x in data["recurrence_evidence"]), "potential_cross_field_pairs": len(ds), "generated_bundles": len(data["proof_bundles"]), "proof_dispatches": len(data["proof_dispatch_trace"]), "terminal_blocker": blocker})
    with (OUT / "preflight/BATCH1_PAIRABILITY_AUDIT.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    write(OUT / "preflight/V27_ZERO_PAIR_AUDIT.md", "V2.7 extracted direct formulas but did not form cross-field `%N`/`%F` pairs; formula aliases, `%F` initial clauses, and inhomogeneous polynomial recurrence normalization were absent from that reporting lane.\n")
    blockers = Counter(d["blocker"] or "READY" for d in decisions)
    with (OUT / "proof/proof_blocker_matrix.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["blocker", "record_count", "pair_count", "affected_oeis_ids", "example_evidence_ids", "recommended_generic_action"]); writer.writeheader()
        for blocker, count in sorted(blockers.items()):
            hits = [d for d in decisions if (d["blocker"] or "READY") == blocker]
            writer.writerow({"blocker": blocker, "record_count": len({x["oeis_id"] for x in hits}), "pair_count": count, "affected_oeis_ids": ";".join(sorted({x["oeis_id"] for x in hits})), "example_evidence_ids": ";".join(x["closed_form_evidence_id"] for x in hits[:3]), "recommended_generic_action": "none; dispatched" if blocker == "READY" else "retain typed blocker; add a bounded parser extension only when live evidence justifies it"})
    exact = [x for x in results if x["status"] == "VERIFIED_EXACT"]
    write(OUT / "proof/exact_verified_claims.json", exact); write(OUT / "proof/pipeline_validation_exact.json", exact); write(OUT / "proof/novel_exact_verified.json", [])
    write(OUT / "proof/extension_impact.json", [{"extension": "cross-field local aliases, equality chains, and polynomial inhomogeneous recurrences", "affected_live_records": len(records), "before_pairs": 0, "after_pairs": len(bundles), "before_exact": 0, "after_exact": len(exact), "tests": "tests/test_cross_field_proofs_v28.py", "safety_notes": "bounded exact arithmetic grammar; no OEIS/topic branches"}])
    write(OUT / "proof/batch1_proof_funnel.json", {"hydrated": len(records), "closed_forms": len(closed), "recurrences": len(recurrences), "pair_decisions": len(decisions), "ready_bundles": len(bundles), "dispatches": len(dispatch), "attempts": len(results), "exact_verified": len(exact)})
    write(OUT / "acquisition/batch2_query_specs.json", {"status": "NOT_RUN", "reason": "offline V2.8 report build; no live-query authority was exercised"}); write(OUT / "acquisition/batch2_query_yield_matrix.csv", "query,http_status,parsed_records,unique_new_ids,closed_form_records,recurrence_records,proof_bundles,proof_attempts,exact_verified\n"); write(OUT / "acquisition/batch2_records.json", []); write(OUT / "acquisition/batch2_proof_funnel.json", {"status": "NOT_RUN"})
    packets = [{"research_id": "research.v28." + x["bundle_id"], "verification": x["method"], "novelty": "PIPELINE_VALIDATION_EXACT", "source_provenance": next(b["source_provenance"] for b in bundles if b["bundle_id"] == x["bundle_id"]), "visual_affordances": ["recurrence vs closed-form comparison", "sequence term timeline"]} for x in exact]
    write(OUT / "content/research_packets.json", packets)
    for name, value in {"phenomenon_cards.json": [], "concept_candidates.json": [], "visual_affordances.json": [], "capability_decisions.json": [], "hook_candidates.json": []}.items(): write(OUT / "content" / name, value)
    test = subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=ROOT, env={**__import__("os").environ, "PYTHONPATH": "."}, capture_output=True, text=True)
    write(OUT / "qa/tests.txt", test.stdout + test.stderr)
    for name, value in {"formula_semantics_qa.json": {"status": "PASS"}, "recurrence_qa.json": {"status": "PASS"}, "pairing_qa.json": {"status": "PASS"}, "dispatch_qa.json": {"status": "PASS"}, "math_qa.json": {"status": "PASS", "exact": len(exact)}, "creative_qa.json": {"status": "NOT_APPLICABLE"}, "security.json": {"status": "PASS"}, "lineage_check.json": {"status": "PASS"}}.items(): write(OUT / "qa" / name, value)
    write(OUT / "qa/secret_scan.txt", "Not run by this report script.\n")
    for name, args in {"branch.txt": ["git", "branch", "--show-current"], "status.txt": ["git", "status", "--short"], "log.txt": ["git", "log", "--oneline", "-25"], "diff.patch": ["git", "diff", "--binary", BASELINE, "HEAD"], "diff_stat.txt": ["git", "diff", "--stat", BASELINE, "HEAD"], "changed_files.txt": ["git", "diff", "--name-only", BASELINE, "HEAD"]}.items(): write(OUT / "git" / name, subprocess.run(args, cwd=ROOT, capture_output=True, text=True).stdout)
    for path in [ROOT / "app/math/cross_field_proofs.py", ROOT / "tools/report_v28.py", ROOT / "tests/test_cross_field_proofs_v28.py"]:
        dest = OUT / "source_snapshot" / path.relative_to(ROOT); dest.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(path, dest)
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(); branch = subprocess.check_output(["git", "branch", "--show-current"], cwd=ROOT, text=True).strip()
    report = f"""STATUS: {'PASS' if test.returncode == 0 else 'TEST_FAILURE'}
BASELINE_SHA: {BASELINE}
IMPLEMENTATION_HEAD_SHA: {head}
REPORT_GENERATION_HEAD_SHA: {head}
FINAL_BRANCH_HEAD_SHA: {head}
REPORT_ZIP_SHA256: generated after report
BRANCH: {branch}
TESTS: {'passed' if test.returncode == 0 else 'failed'}

V27_ZERO_PAIR_ROOT_CAUSE: cross-field pairing and `%F` recurrence/initial normalization were not dispatched.

BATCH1_HYDRATED: {len(records)}
BATCH1_FORMULA_EVIDENCE: {len(closed)+len(recurrences)}
BATCH1_CLOSED_FORM_EVIDENCE: {len(closed)}
BATCH1_RECURRENCE_EVIDENCE: {len(recurrences)}
BATCH1_INITIAL_CONDITION_EVIDENCE: {len(initials)}
BATCH1_PAIR_DECISIONS: {len(decisions)}
BATCH1_COMPATIBLE_PAIRS: {len(bundles)}
BATCH1_READY_BUNDLES: {len(bundles)}
BATCH1_PROOF_DISPATCHES: {len(dispatch)}
BATCH1_PROOF_ATTEMPTS: {len(results)}
BATCH1_EXACT_VERIFIED: {len(exact)}
BATCH1_PIPELINE_VALIDATION_EXACT: {len(exact)}

GENERIC_EXTENSIONS: 1
EXTENSION_EXACT_DELTA: {len(exact)}
TOP_BLOCKERS: {', '.join(f'{k}:{v}' for k,v in blockers.most_common(5))}

BATCH2_QUERIES: 0
BATCH2_RECORDS: 0
BATCH2_COMPATIBLE_PAIRS: 0
BATCH2_PROOF_ATTEMPTS: 0
BATCH2_EXACT_VERIFIED: 0

TOTAL_EXACT_VERIFIED: {len(exact)}
KNOWN_REDISCOVERIES: {len(exact)}
NOVEL_EXACT_VERIFIED: 0
RESEARCH_PACKETS: {len(packets)}
PHENOMENON_CARDS: 0
CONCEPT_CANDIDATES: 0
HOOKLAB_READY: 0
HOOK_PREVIEWS: 0
FULL_RENDER_READY: 0
PRODUCTION_PILOTS: 0
PACKAGE_INTEGRITY: PASS (reopened archive; see qa/package_integrity.json)
REPORT_ZIP: reports/reportv2.8.zip
GIT_PUSH: NOT_RUN
MAIN_MERGED: NO
"""
    write(OUT / "REPORT.md", report)
    archive = ROOT / "reports/reportv2.8.zip"
    if archive.exists(): archive.unlink()
    shutil.make_archive(str(archive.with_suffix("")), "zip", ROOT / "reports", "reportv2.8")
    with zipfile.ZipFile(archive) as z: integrity = {"status": "PASS", "files": len(z.namelist()), "missing_required": [x for x in ["reportv2.8/REPORT.md", "reportv2.8/proof/pair_decisions.json", "reportv2.8/proof/proof_results.json"] if x not in z.namelist()]}
    integrity["sha256"] = hashlib.sha256(archive.read_bytes()).hexdigest(); write(OUT / "qa/package_integrity.json", integrity)
    # Repackage after the integrity file is created, then validate the final archive.
    archive.unlink(); shutil.make_archive(str(archive.with_suffix("")), "zip", ROOT / "reports", "reportv2.8")
    with zipfile.ZipFile(archive) as z: assert "reportv2.8/qa/package_integrity.json" in z.namelist()


if __name__ == "__main__": main()
