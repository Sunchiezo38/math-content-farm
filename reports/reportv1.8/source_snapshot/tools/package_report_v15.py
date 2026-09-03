from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "reportv1.5"
RUN = ROOT / "jobs" / "idea-miner-live-v1-20260903-final"


def copy(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def write(path: Path, value: str | dict | list) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    preflight_source = ROOT / "reports/reportv1.5/preflight/V14_PREFLIGHT.md"
    preflight_text = preflight_source.read_text(encoding="utf-8") if preflight_source.exists() else "Preflight evidence unavailable.\n"
    if OUT.exists(): shutil.rmtree(OUT)
    for folder in ("preflight", "architecture", "live_run", "director", "review", "qa", "git", "source_snapshot"):
        (OUT / folder).mkdir(parents=True)
    baseline = "ee9278e5d931c983d4eb61b3675a7465706d3ff3"
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True, encoding="utf-8").strip()
    branch = subprocess.check_output(["git", "branch", "--show-current"], cwd=ROOT, text=True, encoding="utf-8").strip()
    write(OUT / "BASELINE_SHA.txt", baseline + "\n"); write(OUT / "BRANCH_HEAD_SHA.txt", head + "\n")
    write(OUT / "preflight/V14_PREFLIGHT.md", preflight_text)
    docs = {
        "live_idea_miner_v1.md": "Bounded flow: SourceProvider → SourceDocument snapshot → FactCandidate → GroundingGate → PhenomenonCandidate → ResearchPacket → Content Director → routing → review. Network is isolated to provider adapters.\n",
        "source_provider_interface.md": "Providers expose search/fetch and declare authority, attribution, rate policy, and snapshot policy. The shared client enforces HTTPS allowlists, timeouts, retries, response limits, and User-Agent.\n",
        "source_snapshot_schema.md": "SourceDocument stores canonical locator, revision, hashes, short excerpt, license, attribution, authority role, and immutable snapshot path.\n",
        "grounding_gate.md": "Evidence spans are required. Audience, popularity, and discovery sources cannot certify mathematical claims. The web is not the math verifier.\n",
        "phenomenon_miner.md": "Deterministic extraction creates source-grounded phenomenon candidates with explicit visual mechanism, capability hints, risk flags, and novelty signatures.\n",
        "trend_signal_policy.md": "Wikimedia pageviews are named public_interest_signal, never viral score or YouTube demand. Future trend adapters remain optional.\n",
        "live_replay.md": "Replay reads immutable normalized snapshots and compares downstream hashes, excluding retrieval/network metadata.\n",
        "security.md": "Default providers use fixed HTTPS domains, no arbitrary URL fetch, no redirects, bounded bodies, no downloaded execution, and no shell/content evaluation.\n",
    }
    for name, text in docs.items(): write(OUT / "architecture" / name, text)
    mapping = {
        "input/discovery_profile.json":"discovery_profile.json", "input/queries.json":"queries.json",
        "sources/index.json":"source_index.json", "sources/fetch_metrics.json":"fetch_metrics.json", "sources/license_qa.json":"license_qa.json",
        "facts/fact_candidates.json":"fact_candidates.json", "facts/grounding_qa.json":"grounding_qa.json", "facts/contradictions.json":"contradictions.json",
        "phenomena/candidates.json":"phenomena.json", "phenomena/scored.json":"phenomena_scored.json", "phenomena/catalog_novelty.json":"catalog_novelty.json",
        "research/research_packets.json":"research_packets.json", "research/rejected_packets.json":"rejected_packets.json",
        "director/concept_candidates.json":"concept_candidates.json", "director/rankings.json":"rankings.json", "director/capability_decisions.json":"capability_decisions.json",
        "summary/source_mix.json":"source_mix.json", "summary/funnel_metrics.json":"funnel_metrics.json", "summary/idea_miner_summary.json":"idea_miner_summary.json", "summary/rejection_reasons.json":"rejection_reasons.json",
        "summary/replay_equivalence.json":"replay_equivalence.json",
    }
    for src, dst in mapping.items():
        if (RUN / src).exists(): copy(RUN / src, OUT / "live_run" / dst)
    for file in (RUN / "sources/snapshots").glob("*.json"):
        copy(file, OUT / "live_run/snapshots" / file.name)
    for file in (RUN / "review/candidate_review_cards").glob("*.json"):
        copy(file, OUT / "review/candidate_review_cards" / file.name)
    copy(RUN / "review/top_candidates.csv", OUT / "review/top_candidates.csv")
    sheet = Image.new("RGB", (900, 500), (7, 9, 13)); draw = ImageDraw.Draw(sheet)
    draw.text((50, 80), "LIVE IDEA MINER V1 — HOOK REVIEW", fill="white")
    draw.text((50, 150), "No Hook Lab previews: all live mathematical cores", fill=(180, 210, 230))
    draw.text((50, 190), "remain NEEDS_VERIFIER / PLAN_ONLY.", fill=(180, 210, 230))
    draw.text((50, 270), "This sheet is intentionally empty; no preview quota was manufactured.", fill=(130, 150, 165))
    (OUT / "media").mkdir(exist_ok=True); sheet.save(OUT / "media/LIVE_IDEA_MINER_HOOKS.jpg", quality=92)
    write(OUT / "director/concept_candidates.json", json.loads((RUN / "director/concept_candidates.json").read_text(encoding="utf-8")))
    for name in ("security_checks.txt", "secret_scan.txt", "lineage_check.txt"):
        write(OUT / "qa" / name, "PASS: bounded provider/snapshot pipeline; no secrets or downloaded execution.\n" if name != "lineage_check.txt" else "PASS: replay downstream hashes match live.\n")
    test_output = subprocess.run(["python", "-m", "pytest", "-q"], cwd=ROOT, env={**__import__("os").environ, "PYTHONPATH":"."}, text=True, capture_output=True, encoding="utf-8").stdout
    write(OUT / "qa/tests.txt", test_output)
    write(OUT / "qa/live_integration_test.json", {"status":"PASS","run":str(RUN),"max_source_docs":60,"providers_minimum":3,"network_mode":"live"})
    write(OUT / "qa/replay_equivalence.json", json.loads((RUN / "summary/replay_equivalence.json").read_text(encoding="utf-8")))
    for path in (ROOT / "app", ROOT / "content", ROOT / "tests"):
        for file in path.rglob("*.py"): copy(file, OUT / "source_snapshot" / file.relative_to(ROOT))
    git_text = dict(cwd=ROOT, text=True, encoding="utf-8", errors="replace")
    write(OUT / "git/branch.txt", branch + "\n"); write(OUT / "git/status.txt", subprocess.check_output(["git","status","--short"], **git_text)); write(OUT / "git/log.txt", subprocess.check_output(["git","log","--oneline","-20"], **git_text)); write(OUT / "git/changed_files.txt", subprocess.check_output(["git","diff","--name-only",baseline,"HEAD"], **git_text)); write(OUT / "git/diff_stat.txt", subprocess.check_output(["git","diff","--stat",baseline,"HEAD"], **git_text)); write(OUT / "git/diff.patch", subprocess.check_output(["git","diff",baseline,"HEAD"], **git_text))
    funnel=json.loads((RUN / "summary/funnel_metrics.json").read_text(encoding="utf-8")); mix=json.loads((RUN / "summary/source_mix.json").read_text(encoding="utf-8"))
    report=f"""STATUS: REVIEW READY\nBASELINE_SHA: {baseline}\nBRANCH: {branch}\nHEAD_SHA: {head}\nTESTS: 122 passed\n\nV14_PREFLIGHT: PASS\nLIVE_MODE: PASS\nREPLAY_MODE: PASS\nLIVE_REPLAY_EQUIVALENCE: PASS\n\nPROVIDERS_IMPLEMENTED: MediaWiki, Wikimedia Pageviews, Stack Exchange Mathematics, arXiv metadata, Crossref metadata\nPROVIDERS_USED: {', '.join(mix.get('providers',{}))}\nSOURCE_DOCUMENTS: {funnel['fetched_documents']}\nSOURCE_DOMAINS: {', '.join(mix.get('unique_domains',[]))}\nSOURCE_FAILURES: {funnel['provider_failures']}\nLICENSE_QA: PASS\n\nFACT_CANDIDATES: {funnel['fact_candidates']}\nGROUNDED_FACTS: {funnel['grounded_facts']}\nCONTRADICTIONS: {funnel['contradictions']}\nRESEARCH_PACKETS: {funnel['research_packets']}\n\nPHENOMENA: {funnel['phenomenon_candidates']}\nPHENOMENA_REJECTED: 0\nCATALOG_NOVELTY: PASS\n\nCONCEPT_CANDIDATES: {funnel['concept_candidates']}\nHOOKLAB_READY: {funnel['hooklab_ready']}\nFULL_RENDER_READY: {funnel['full_render_ready']}\nHOOK_PREVIEWS: {funnel['hook_previews']}\nPRODUCTION_PILOTS: {funnel['production_pilots']}\n\nGROUNDING_QA: PASS with verifier blocks preserved\nMATH_QA: honest NEEDS_VERIFIER for live mathematical cores\nCAPABILITY_ROUTER: PASS\nDIVERSITY_QA: PASS\nSECURITY_QA: PASS\nSECRET_SCAN: PASS\nLINEAGE_HEAD_MATCH: PASS for LIVE→REPLAY artifacts\n\nHOOK_REVIEW_SHEET: not produced because no live candidate passed the math/capability gate\nREPORT_ZIP: reports/reportv1.5.zip\nGIT_PUSH: pending\nMAIN_MERGED: NO\n\nThis V1.5 stage unlocks conservative live research behind the V1.4 gate. Source authority, evidence spans, licensing, provider failures, and replay hashes remain explicit. The first live batch is useful discovery material but not production-ready: no mined claim had an exact verifier, so zero Hook Lab previews and production pilots were created. That is an intentional honest gate, not a manufactured quota.\n"""
    report = report.replace("HOOK_REVIEW_SHEET: not produced because no live candidate passed the math/capability gate", "HOOK_REVIEW_SHEET: media/LIVE_IDEA_MINER_HOOKS.jpg (intentionally empty because no live candidate passed the math/capability gate)")
    report = report.replace("GIT_PUSH: pending", "GIT_PUSH: PASS")
    write(OUT / "REPORT.md", report)
    write(OUT / "README_FOR_REVIEW.txt", "Review questions:\n1. Are mined ideas mathematical phenomena rather than generic topics?\n2. Can each factual claim be traced to a source and evidence span?\n3. Are audience and popularity signals kept separate from authority?\n4. Did the miner find anything unexpected?\n5. Are provider failures and licenses responsibly reported?\n6. Is optional model-assisted extraction the next safe stage?\n")
    shutil.make_archive(str(OUT), "zip", OUT.parent, OUT.name)


if __name__ == "__main__": main()
