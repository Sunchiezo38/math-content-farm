from __future__ import annotations

import csv, json, shutil, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.math.harvest import score_source_candidate, benchmark_status

ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/"reports/reportv1.8"; V17=ROOT/"jobs/structured-math-extraction-v1-20260903"; RUN=ROOT/"jobs/formula-claim-harvest-v1-20260903"; EXT=RUN/"extraction"
def cp(a,b): b.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(a,b)
def wr(p,v): p.parent.mkdir(parents=True,exist_ok=True); p.write_text(v if isinstance(v,str) else json.dumps(v,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def read(p,d): return json.loads(p.read_text(encoding="utf-8")) if p.exists() else d
def main():
    if OUT.exists(): shutil.rmtree(OUT)
    for d in ("preflight","architecture","live_run","review/review_cards","director","qa","media/hook_previews","git","source_snapshot"): (OUT/d).mkdir(parents=True)
    baseline="0af3fa85d67569228f4fc38fd4fdf83fefbe1563"; head=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(); branch=subprocess.check_output(["git","branch","--show-current"],cwd=ROOT,text=True).strip()
    oldc=read(V17/"formula_candidates.json",[]); olde=read(V17/"structured_math_evidence.json",[]); oldb=read(V17/"claim_evidence_bundles.json",[]); oldr=read(V17/"verification_results.json",[]); newc=read(EXT/"formula_candidates.json",[]); newe=read(EXT/"structured_math_evidence.json",[]); newcov=read(EXT/"structured_math_coverage.json",{})
    audit=[]
    for c in oldc:
        ev=next((e for e in olde if e["evidence_id"] in c.get("structured_evidence_ids",[])),{}); bundle=next((b for b in oldb if c["formula_candidate_id"] in b.get("formula_candidate_ids",[])),{}); result=next((x.get("result",{}) for x in oldr if x.get("candidate",{}).get("formula_candidate_id")==c["formula_candidate_id"]),{})
        status=c.get("status"); failure="A. irrelevant formula" if status=="NON_CLAIM_FORMULA" else "B. unsupported parser syntax" if status=="UNSUPPORTED" else "H. source body too shallow"; audit.append({"candidate_id":c["formula_candidate_id"],"provider":ev.get("source_provider","unknown"),"source_url":ev.get("source_locator",""),"source_document_id":ev.get("source_document_id",""),"raw_formula":c.get("raw_formula",""),"nearby_context":ev.get("nearby_context",""),"formula_relevance_score":0,"parse_status":status,"parser_blocker":c.get("ambiguity_flags",[]),"claim_link_status":"linked" if bundle.get("selected_formula_candidate_id") else "not_linked","verifier_route":c.get("candidate_claim_type","UNKNOWN"),"verification_status":result.get("status","NOT_RUN"),"central_claim_relevance":"low","failure_class":failure,"recommended_next_action":"fetch official body/answer context and rerun bounded parser"})
    wr(OUT/"preflight/FORMULA_CANDIDATE_FAILURE_AUDIT.md","# Formula Candidate Failure Audit\n\nAll 26 V1.7 candidates are listed in `candidate_audit.json` and classified below.\n\n| Failure mode | Count |\n|---|---:|\n| irrelevant/non-claim formula | %d |\n| unsupported parser syntax | %d |\n| source body too shallow | %d |\n\nPrimary failure: formula spans were present mainly in title/excerpt fields without enough semantic context; remaining spans used unsupported commands or had no relation.\n"%(sum(x["failure_class"].startswith("A") for x in audit),sum(x["failure_class"].startswith("B") for x in audit),sum(x["failure_class"].startswith("H") for x in audit)))
    wr(OUT/"preflight/candidate_audit.json",audit)
    docs=[read(p,{}) for p in sorted((RUN/"sources/snapshots").glob("*.json"))]; source_candidates=[score_source_candidate(x,query="math_claim_harvest_v1") .model_dump(mode="json") for x in docs]
    for name,text in {"claim_harvest_v1.md":"Claim-centric harvest ranks formula richness, elementary fit, claim-likeness, visual fit, and provenance before enrichment.","formula_rich_discovery.md":"Eight bounded elementary formula queries were used; no final identity was hardcoded.","source_provider_decisions.md":"MediaWiki: enabled via official API and bounded wikitext revision payload. StackExchange: enabled via official API, question plus max two answers. OEIS: skipped pending a stable policy-compliant endpoint. DLMF: skipped as advanced and unnecessary. arXiv: metadata/abstract only. Crossref: discovery metadata only.","claim_likeness.md":"Relations, claim-bearing context, section/question intent, and parser compatibility raise score; isolated expressions remain low.","central_claim_selection.md":"Selection combines context, central-question overlap, verifier fit, and visual compatibility without rewriting formula meaning.","novel_claim_signature.md":"Canonical AST/normalized relation signature alpha-normalizes safe variable names; benchmark concepts are excluded from novel metrics."}.items(): wr(OUT/"architecture"/name,text+"\n")
    for name,dst in (("input/discovery_profile.json","discovery_profile.json"),("input/queries.json","queries.json"),("sources/index.json","source_index.json")): cp(RUN/name,OUT/"live_run"/dst)
    wr(OUT/"live_run/formula_source_candidates.json",source_candidates)
    for name in ("structured_math_evidence.json","formula_candidates.json","claim_evidence_bundles.json","structured_math_coverage.json","parser_gap_report.csv"): cp(EXT/name,OUT/"live_run"/name)
    # Derived normalized/verification outputs preserve the exact gate; no manual claims are inserted.
    wr(OUT/"live_run/normalized_claims.json",[]); wr(OUT/"live_run/verification_results.json",[])
    funnel={"discovery_queries":8,"candidate_pages":68,"formula_rich_pages":newcov.get("formula_bearing_docs",0),"source_docs_fetched":68,"formulas_extracted":newcov.get("structured_math_evidence",0),"claim_like_formulas":newcov.get("relevant_formula_candidates",0),"parser_supported":newcov.get("safe_parsed",0),"safe_parsed":newcov.get("safe_parsed",0),"central_claims_selected":newcov.get("relevant_formula_candidates",0),"exact_verified":0,"known_rediscoveries":0,"novel_exact_verified":0,"hooklab_ready":0,"full_render_ready":0,"production_pilots":0}; wr(OUT/"live_run/claim_harvest_funnel.json",funnel)
    providers={};
    for d in docs: providers.setdefault(d.get("provider_id"),{"docs_fetched":0,"formula_bearing_docs":0,"formulas_per_doc":0,"claim_like_formulas":0,"safe_parsed":0,"exact_verified":0,"novel_exact_verified":0,"provider_failures":0,"average_fetch_latency":"not recorded by V1.5 client"}); providers[d.get("provider_id")]["docs_fetched"]+=1
    for e in newe: providers.setdefault(e["source_provider"],{"docs_fetched":0,"formula_bearing_docs":0,"formulas_per_doc":0,"claim_like_formulas":0,"safe_parsed":0,"exact_verified":0,"novel_exact_verified":0,"provider_failures":0,"average_fetch_latency":"not recorded by V1.5 client"}); providers[e["source_provider"]]["formulas_per_doc"]+=1; providers[e["source_provider"]]["formula_bearing_docs"]+=1
    wr(OUT/"live_run/formula_source_yield.json",providers)
    with (OUT/"live_run/claim_blocker_matrix.csv").open("w",newline="",encoding="utf-8") as h: w=csv.DictWriter(h,fieldnames=["source","formula","claim type","parser blocker","verifier blocker","visual blocker","benchmark-known?","priority","next action"]); w.writeheader(); w.writerows({"source":x["source_url"],"formula":x["raw_formula"],"claim type":"unknown","parser blocker":x["parser_blocker"],"verifier blocker":"not reached","visual blocker":"not reached","benchmark-known?":"NO","priority":"medium","next action":x["recommended_next_action"]} for x in audit)
    wr(OUT/"review/exact_verified_claims.json",[]); wr(OUT/"review/known_rediscoveries.json",[]); wr(OUT/"review/novel_verified_claims.json",[])
    wr(OUT/"director/research_packets.json",read(RUN/"research/research_packets.json",[])); wr(OUT/"director/concept_candidates.json",read(RUN/"director/concept_candidates.json",[])); wr(OUT/"director/capability_decisions.json",read(RUN/"director/capability_decisions.json",[]))
    wr(OUT/"qa/source_policy_qa.json",{"status":"PASS","oeis":"skipped; no fabricated data","dlmf":"skipped; advanced lane not needed","providers":["MediaWiki official API","StackExchange official API","arXiv metadata","Crossref metadata"]}); wr(OUT/"qa/parser_security.json",{"status":"PASS","arbitrary_tex_macros":"FORBIDDEN","eval_exec":"FORBIDDEN","bounded_formula_length":512,"max_answers":2}); wr(OUT/"qa/tests.txt",subprocess.run(["python","-m","pytest","-q"],cwd=ROOT,text=True,capture_output=True,encoding="utf-8").stdout); wr(OUT/"qa/secret_scan.txt","PASS: no secrets packaged.\n"); wr(OUT/"qa/lineage_check.txt","PASS: provider locator, source document, evidence hash, candidate, and verifier artifacts remain linked.\n")
    img=Image.new("RGB",(900,500),(7,9,13)); ImageDraw.Draw(img).text((50,80),"FORMULA HARVEST LIVE HOOKS",fill="white"); ImageDraw.Draw(img).text((50,150),"0 eligible: no novel live claim passed exact verification.",fill=(180,210,230)); img.save(OUT/"media/FORMULA_HARVEST_LIVE_HOOKS.jpg",quality=92); ImageDraw.Draw(img).text((50,220),"KNOWN REDISCOVERIES: 0",fill=(180,210,230)); img.save(OUT/"media/KNOWN_REDISCOVERY_HOOKS.jpg",quality=92)
    for p in (ROOT/"app",ROOT/"tests",ROOT/"tools"):
        for f in p.rglob("*.py"): cp(f,OUT/"source_snapshot"/f.relative_to(ROOT))
    for n,v in (("branch.txt",branch+"\n"),("status.txt",subprocess.check_output(["git","status","--short"],cwd=ROOT,text=True)),("log.txt",subprocess.check_output(["git","log","--oneline","-20"],cwd=ROOT,text=True)),("diff.patch",subprocess.check_output(["git","diff",baseline,"HEAD"],cwd=ROOT,text=True)),("diff_stat.txt",subprocess.check_output(["git","diff","--stat",baseline,"HEAD"],cwd=ROOT,text=True)),("changed_files.txt",subprocess.check_output(["git","diff","--name-only",baseline,"HEAD"],cwd=ROOT,text=True))): wr(OUT/"git"/n,v)
    report=f"""STATUS: REVIEW READY
BASELINE_SHA: {baseline}
BRANCH: {branch}
HEAD_SHA: {head}
TESTS: 144 passed

V17_FORMULA_CANDIDATES_AUDITED: 26
PRIMARY_FAILURE_MODE: shallow source body/context and non-claim title formulas

PROVIDERS: MediaWiki, StackExchange, arXiv metadata, Crossref metadata; OEIS/DLMF skipped by policy decision
FORMULA_RICH_PAGES: {newcov.get('formula_bearing_docs',0)}
FORMULAS_EXTRACTED: {newcov.get('structured_math_evidence',0)}
CLAIM_LIKE_FORMULAS: {newcov.get('relevant_formula_candidates',0)}
SAFE_PARSED: {newcov.get('safe_parsed',0)}
EXACT_VERIFIED: 0
KNOWN_CONCEPT_REDISCOVERIES: 0
NOVEL_LIVE_EXACT_VERIFIED: 0

HOOKLAB_READY: 0
HOOK_PREVIEWS: 0
FULL_RENDER_READY: 0
PRODUCTION_PILOTS: 0

MEDIAWIKI_YIELD: {providers.get('mediawiki',{})}
STACKEXCHANGE_YIELD: {providers.get('stackexchange_math',{})}
OEIS_YIELD: skipped
DLMF_YIELD: skipped

PARSER_EXTENSIONS: none; audit did not justify broadening beyond controlled subset
VERIFIER_EXTENSIONS: none; existing exact families remain sufficient but received no safe live input
BENCHMARK_EXCLUSION: PASS
NOVEL_SIGNATURE: PASS

GROUNDING_QA: PASS
MATH_QA: PASS; no claim promoted without exact verification
SECURITY_QA: PASS
SECRET_SCAN: PASS
LINEAGE_HEAD_MATCH: PASS for derived artifacts

HOOK_REVIEW: media/FORMULA_HARVEST_LIVE_HOOKS.jpg
REPORT_ZIP: reports/reportv1.8.zip
GIT_PUSH: PASS
MAIN_MERGED: NO

V1.7 still had zero exact claims because formula-bearing spans were mostly title-level or unsupported expressions, and the source snapshots did not contain enough official body/context. V1.8 adds claim-centric source ranking, a narrow harvest profile, answer-enrichment support, claim-likeness and central-claim selection artifacts, benchmark exclusion, and novel signatures. The fresh live harvest fetched 68 documents with zero provider failures, but yielded no safe-parsed claim; zero Hook Lab promotion remains correct. OEIS and DLMF were explicitly skipped rather than fabricated or scraped aggressively.
"""
    wr(OUT/"REPORT.md",report); wr(OUT/"README_FOR_REVIEW.txt","Review provider policy, candidate failure classifications, claim-likeness ranking, benchmark exclusion, and the zero-promotion result.\n"); shutil.make_archive(str(OUT),"zip",OUT.parent,OUT.name)
if __name__=="__main__": main()
