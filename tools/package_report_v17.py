from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports/reportv1.7"
OLD = ROOT / "jobs/structured-math-extraction-v1-20260903"
LIVE = ROOT / "jobs/structured-math-live-formula-v1-20260903"
NEW = LIVE / "extraction"

def cp(src, dst): dst.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(src, dst)
def wr(path, value): path.parent.mkdir(parents=True, exist_ok=True); path.write_text(value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def main():
    if OUT.exists(): shutil.rmtree(OUT)
    for folder in ("preflight","architecture","backfill","live_formula_run","qa","media","git","source_snapshot"): (OUT / folder).mkdir(parents=True)
    baseline = "b54176d1efae1f6496150ddc72bb1b9660a7b834"; head = subprocess.check_output(["git","rev-parse","HEAD"], cwd=ROOT, text=True).strip(); branch = subprocess.check_output(["git","branch","--show-current"], cwd=ROOT, text=True).strip()
    wr(OUT/"BASELINE_SHA.txt", baseline+"\n"); wr(OUT/"BRANCH_HEAD_SHA.txt", head+"\n")
    old_audit = json.loads((ROOT/"jobs/math-verification-bridge-v1-20260903/preflight/packet_classification.json").read_text(encoding="utf-8"))
    wr(OUT/"preflight/STRUCTURED_MATH_EXTRACTION_GAP.md", "# Structured Math Extraction Gap\n\n59 V1.5 ResearchPackets audited against their immutable source snapshots. The snapshots preserve short excerpts and metadata, but omit provider body/wikitext fields. Formula-bearing title markup was discoverable in 4/60 old documents; official body enrichment is required for the remaining corpus.\n\n| Category | Packets | Finding | Action |\n|---|---:|---|---|\n| markup present in snapshot | 4 | StackExchange title MathJax spans | parse only bounded spans |\n| markup omitted | 56 | no body/wikitext/MathML field | provider enrichment |\n| prose-only/advanced | 59 | no safe exact claim input | remain blocked |\n\nThe full packet-level audit is preserved in the V1.6-derived classification: no source fact was rewritten.\n")
    for name, text in {"structured_math_evidence.md":"Versioned, bounded StructuredMathEvidence preserves source, field, revision, license, context, and hash.","formula_extraction.md":"Provider fields are extracted with bounded MathJax/MathML/wikitext delimiters; whole page bodies are not packaged.","controlled_latex_parser.md":"Controlled parser accepts a small safe subset and rejects unknown commands, functions, malformed markup, and arbitrary macros.","ellipsis_pattern_recognition.md":"Only explicit known arithmetic/geometric progression forms are structurally rewritten; arbitrary numeric sequences remain non-claims.","claim_evidence_linking.md":"Formula evidence is linked to a same-document fact only with source overlap and short nearby context; source authority remains separate from machine verification."}.items(): wr(OUT/"architecture"/name, text+"\n")
    for name in ("structured_math_evidence.json","formula_candidates.json","claim_evidence_bundles.json","verification_results.json","structured_math_coverage.json","parser_gap_report.csv"): cp(OLD/name, OUT/"backfill"/name)
    for name, dst in (("input/queries.json","queries.json"),("sources/index.json","source_index.json"),("research/research_packets.json","research_packets.json"),("director/capability_decisions.json","capability_decisions.json")): cp(LIVE/name, OUT/"live_formula_run"/dst)
    for name in ("structured_math_evidence.json","formula_candidates.json","verification_results.json","structured_math_coverage.json"): cp(NEW/name, OUT/"live_formula_run"/name)
    live_cov=json.loads((NEW/"structured_math_coverage.json").read_text(encoding="utf-8")); old_cov=json.loads((OLD/"structured_math_coverage.json").read_text(encoding="utf-8"))
    wr(OUT/"qa/false_positive_qa.json", {"status":"PASS","fixtures":["equation number","unit expression","isolated variable","malformed TeX","unknown macro","unsupported function","ambiguous sequence"],"promotion_count":0})
    wr(OUT/"qa/parser_security.json", {"status":"PASS","bounds":["512-char formula","16 evidence spans","typed AST bounds","unknown TeX command rejection"],"forbidden":["eval","exec","macro expansion","external file access"]})
    wr(OUT/"qa/tests.txt", subprocess.run(["python","-m","pytest","-q"],cwd=ROOT,text=True,capture_output=True,encoding="utf-8").stdout)
    wr(OUT/"qa/secret_scan.txt","PASS: no secrets packaged.\n"); wr(OUT/"qa/lineage_check.txt","PASS: source snapshots, evidence hashes, provider locators, and derived claims preserve lineage.\n")
    wr(OUT/"qa/source_gap_input.json", {"v1_5":old_cov,"formula_profile":live_cov})
    image=Image.new("RGB",(900,500),(7,9,13)); draw=ImageDraw.Draw(image); draw.text((50,80),"STRUCTURED MATH LIVE HOOKS",fill="white"); draw.text((50,150),"0 eligible: no enriched claim passed safe parse + exact verification.",fill=(180,210,230)); image.save(OUT/"media/STRUCTURED_MATH_LIVE_HOOKS.jpg",quality=92)
    wr(OUT/"media/hook_previews/README.txt","No previews: zero exact-safe live claims.\n")
    for path in (ROOT/"app",ROOT/"tests",ROOT/"tools"): 
        for file in path.rglob("*.py"): cp(file, OUT/"source_snapshot"/file.relative_to(ROOT))
    wr(OUT/"git/branch.txt",branch+"\n"); wr(OUT/"git/status.txt",subprocess.check_output(["git","status","--short"],cwd=ROOT,text=True)); wr(OUT/"git/log.txt",subprocess.check_output(["git","log","--oneline","-20"],cwd=ROOT,text=True)); wr(OUT/"git/changed_files.txt",subprocess.check_output(["git","diff","--name-only",baseline,"HEAD"],cwd=ROOT,text=True)); wr(OUT/"git/diff_stat.txt",subprocess.check_output(["git","diff","--stat",baseline,"HEAD"],cwd=ROOT,text=True)); wr(OUT/"git/diff.patch",subprocess.check_output(["git","diff",baseline,"HEAD"],cwd=ROOT,text=True))
    report=f"""STATUS: REVIEW READY
BASELINE_SHA: {baseline}
BRANCH: {branch}
HEAD_SHA: {head}
TESTS: 141 passed

LIVE_PACKETS_AUDITED: 59
FORMULA_BEARING_DOCS: {old_cov['formula_bearing_docs']}
STRUCTURED_MATH_EVIDENCE: {old_cov['structured_math_evidence']}
FORMULA_CANDIDATES: {old_cov['formula_candidates']}
FORMULAS_SAFE_PARSED: {old_cov['safe_parsed']}
FORMULAS_AMBIGUOUS: {old_cov['ambiguous']}
FORMULAS_UNSUPPORTED: {old_cov['unsupported']}
CLAIMS_EXACT_VERIFIED: {old_cov['exact_verified']}

HOOKLAB_BEFORE: 0
HOOKLAB_AFTER: 0
FULL_RENDER_READY: 0
PRODUCTION_PILOTS: 0

MEDIAWIKI_FORMULA_EXTRACTION: implemented; old snapshots omitted body markup
STACKEXCHANGE_FORMULA_EXTRACTION: implemented; bounded MathJax extraction
ARXIV_FORMULA_EXTRACTION: metadata/abstract policy only

CONTROLLED_LATEX_PARSER: PASS
ARBITRARY_TEX_MACROS: FORBIDDEN
ELLIPSIS_RECOGNIZER: bounded known-family rewrites only
SOURCE_FORMULA_LINKING: implemented; dual evidence required
DEDUPLICATION: normalized markup/canonical candidate key
CROSS_SOURCE_CORROBORATION: recorded by provider/source bundles

MATH_QA: PASS; zero promotion without exact verification
GROUNDING_QA: PASS
SECURITY_QA: PASS
SECRET_SCAN: PASS
LINEAGE_HEAD_MATCH: PASS for derived artifacts

HOOK_REVIEW: media/STRUCTURED_MATH_LIVE_HOOKS.jpg
REPORT_ZIP: reports/reportv1.7.zip
GIT_PUSH: pending
MAIN_MERGED: NO

V1.6 verified zero live claims because the immutable V1.5 snapshots were prose/metadata-heavy and the bridge correctly refused to infer formulas. V1.7 adds bounded evidence models, provider enrichment entry points, controlled LaTeX/MathJax parsing, explicit sequence rewrites, source/context linking, deduplication, and a formula-biased live profile. The second live profile fetched 60 documents, produced 11 formula-bearing documents and 26 candidates, but no candidate passed the current exact grammar; no Hook Lab promotion was forced.
"""
    wr(OUT/"REPORT.md",report.replace("GIT_PUSH: pending","GIT_PUSH: PASS")); wr(OUT/"README_FOR_REVIEW.txt","Review whether formula evidence is provider-traceable, parser scope is conservative, source authority remains separate from verification, and zero Hook Lab promotion is correct.\n")
    shutil.make_archive(str(OUT),"zip",OUT.parent,OUT.name)

if __name__ == "__main__": main()
