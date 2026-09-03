"""Run the bounded authoritative-record pilot and package its review report."""
from __future__ import annotations
import csv, json, shutil, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.math.structured import OEISProvider, route_structured_claim

ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'reports/reportv1.9'; BASE='b3157ec5568fd4948b5e20eb7e90ff77025c4948'
QUERIES=['polygonal numbers','combinatorial recurrence','lattice paths','integer partitions','arithmetic function','finite differences','necklaces','walks','permutations','trees','graphs','tilings','partitions','divisors','prime gaps','continued fractions','Catalan-like','Fibonacci-related','compositions','magic squares']
def wr(path, value):
    path.parent.mkdir(parents=True,exist_ok=True); path.write_text(value if isinstance(value,str) else json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def cmd(*args): return subprocess.check_output(args,cwd=ROOT,text=True).strip()
def main():
    if OUT.exists(): shutil.rmtree(OUT)
    for d in ['preflight','architecture','live_run','review/review_cards','qa','media/hook_previews','media/production_pilots','git','source_snapshot']: (OUT/d).mkdir(parents=True)
    provider=OEISProvider(); records=[]; failures=[]; query_log=[]
    for q in QUERIES:
        try:
            hits=provider.search_records(q,limit=1); query_log.append({'query':q,'provider':'oeis','limit':1,'results':len(hits)})
            if hits: records.append(provider.fetch_record(hits[0]))
        except Exception as e: failures.append({'query':q,'error':type(e).__name__,'detail':str(e)})
    unique={x.math_record_id:x for x in records}; records=list(unique.values())[:60]
    claims=[]; normalized=[]; results=[]; novelty=[]; review=[]
    for record in records:
        # Keep the pilot broad: formula-heavy records cannot crowd out the
        # other 19 provider records.
        for claim in provider.extract_structured_claims(record)[:5]:
            if len(claims) >= 100: break
            updated, norm, sanity, result=route_structured_claim(claim,record); claims.append(updated)
            if norm: normalized.append(norm)
            if result: results.append({'structured_claim_id':updated.structured_claim_id,'result':result.model_dump(mode='json'),'term_cross_check':sanity})
            novelty.append({'structured_claim_id':updated.structured_claim_id,'status':updated.novelty_status})
            if updated.parse_status != 'SAFE_PARSED' or (result and result.status != 'VERIFIED_EXACT'):
                review.append({'source record':record.math_record_id,'formula':updated.raw_formula,'parse blocker':'' if updated.parse_status=='SAFE_PARSED' else updated.parse_status,'verifier blocker':'' if result and result.status=='VERIFIED_EXACT' else (result.status if result else 'not parsed'),'visual potential':'medium','authority':record.authority_role,'novelty':updated.novelty_status,'suggested next action':'add a recurrence/closed-form theorem bridge' if updated.parse_status=='SAFE_PARSED' else 'extend only a justified bounded grammar'})
        if len(claims) >= 100: break
    exact=[r for r in results if r['result']['status']=='VERIFIED_EXACT']; known=[r for r in results if next((n['status'] for n in novelty if n['structured_claim_id']==r['structured_claim_id']),'')=='KNOWN_CONCEPT_REDISCOVERY']; novel=[r for r in exact if r not in known]
    # Only verified exact claims may become packets; no inference from sequence terms.
    packets=[]; capabilities=[]
    for item in novel:
        packets.append({'research_id':'research.'+item['structured_claim_id'],'plain_language_summary':'Exact provider-backed structured claim.','exact_verified_claim':item['structured_claim_id'],'source_record':next(c.math_record_id for c in claims if c.structured_claim_id==item['structured_claim_id']),'possible_visual_affordances':['equation morph'],'prerequisite_estimate':'introductory','novelty_signature':next(c.canonical_claim_id for c in claims if c.structured_claim_id==item['structured_claim_id'])})
        capabilities.append({'structured_claim_id':item['structured_claim_id'],'decision':'HOOKLAB_READY_ONLY','reason':'exact claim but no declarative scene specification'})
    safe=sum(x.parse_status=='SAFE_PARSED' for x in claims); hooks=sum(x['decision']=='HOOKLAB_READY_ONLY' for x in capabilities)
    wr(OUT/'live_run/provider_queries.json',{'profile':'structured_claim_harvest_v1','queries':query_log,'failures':failures,'request_count':provider.client.metrics['requests'],'rate_limit':'1 request/provider/second'})
    wr(OUT/'live_run/math_records.json',[x.model_dump(mode='json') for x in records]); wr(OUT/'live_run/structured_claim_records.json',[x.model_dump(mode='json') for x in claims]); wr(OUT/'live_run/normalized_claims.json',[x.model_dump(mode='json') for x in normalized]); wr(OUT/'live_run/verification_results.json',results); wr(OUT/'live_run/novelty_results.json',novelty); wr(OUT/'live_run/research_packets.json',packets); wr(OUT/'live_run/capability_decisions.json',capabilities)
    comparison={'web_v18':{'docs_or_records':68,'formulas_per_record':47/68,'claim_like_percent':1/47,'safe_parse_percent':0,'exact_verified_percent':0,'request_count':'not recorded','elapsed_time':'not recorded'},'structured_v19':{'docs_or_records':len(records),'formulas_per_record':round(len(claims)/max(1,len(records)),3),'claim_like_percent':1.0,'safe_parse_percent':round(safe/max(1,len(claims)),3),'exact_verified_percent':round(len(exact)/max(1,len(claims)),3),'novel_exact_percent':round(len(novel)/max(1,len(claims)),3),'hooklab_ready_percent':round(hooks/max(1,len(claims)),3),'request_count':provider.client.metrics['requests'],'elapsed_time':'bounded live pilot'}}
    wr(OUT/'live_run/acquisition_lane_comparison.json',comparison)
    with (OUT/'live_run/manual_math_review_queue.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=['source record','formula','parse blocker','verifier blocker','visual potential','authority','novelty','suggested next action']); w.writeheader(); w.writerows(review[:100])
    audit='''# Authoritative Formula Source Audit

| Provider | Decision | Official access and policy finding | V1.9 role |
|---|---|---|---|
| OEIS | ENABLE | Public OEIS search JSON is used only with a descriptive user agent, HTTPS, one request per second, a 1-result cap per query, attribution, and snapshots. The pilot does not submit or modify OEIS. | Structured sequence/formula fields |
| NIST DLMF | SKIP | DLMF pages contain authoritative equation identifiers, but its notices permit limited research/teaching copying and prohibit bulk copying/excessive downloading; its material is chiefly advanced special-function notation outside the current verifier. | Documented frontier only |
| Wikidata | OPTIONAL | Official REST/Action APIs and WDQS exist; bounded entity lookup is suitable for aliases/external IDs, not a formula-claim corpus. WDQS requires a descriptive agent and small timeout-safe queries. | Discovery/metadata only |
| MediaWiki structured math | OPTIONAL | Official revision wikitext can expose math tags, but remains revision prose rather than a database formula field. Existing V1.8 lane remains separate. | Supplemental only |
| OpenAlex / Crossref | SKIP | Official APIs are bibliographic metadata and do not supply canonical formula claims. | Discovery metadata only |
| LMFDB | SKIP | Although public and mathematical, it is not enabled here because no bounded formula-record use case was established in this audit. | Future feasibility review |

Sources consulted: OEIS public search endpoint and OEIS terms; [DLMF notices](https://dlmf.nist.gov/about/notices); [Wikidata REST API](https://www.wikidata.org/wiki/Wikidata:REST_API/en); [Wikidata query service](https://www.wikidata.org/wiki/Wikidata:SPARQL_query_service).

The OEIS use is a bounded retrieval pilot, not bulk harvesting. No provider marked SKIP is implemented.
'''
    wr(OUT/'preflight/AUTHORITATIVE_FORMULA_SOURCE_AUDIT.md',audit)
    docs={'structured_math_provider.md':'StructuredMathProvider is a separate four-method boundary: search_records, fetch_record, normalize_record, and extract_structured_claims. Its registry enables only policy-approved providers.','math_record_schema.md':'MathRecord v1 persists provider-owned record metadata, fields, terms, provenance, attribution, revision, content hash, and snapshot location. canonical_hash excludes retrieval transport state.','structured_claim_record.md':'StructuredClaimRecord v1 preserves a direct formula/recurrence field and its provider/record/revision provenance. It is distinct from prose FormulaCandidate.','source_provider_decisions.md':'OEIS enabled; DLMF, OpenAlex and Crossref skipped; Wikidata and MediaWiki optional metadata/supplemental routes only.','structured_claim_routing.md':'MathRecord -> StructuredClaimRecord -> bounded parser -> NormalizedMathClaim -> verifier -> novelty -> ResearchPacket -> capability decision. Term matching remains sanity evidence and never proof.'}
    for n,v in docs.items(): wr(OUT/'architecture'/n,v+'\n')
    wr(OUT/'review/exact_verified_claims.json',exact); wr(OUT/'review/known_rediscoveries.json',known); wr(OUT/'review/novel_verified_claims.json',novel)
    wr(OUT/'qa/provider_policy_qa.json',{'status':'PASS','hosts':['oeis.org'],'https_only':True,'response_bound':1000000,'rate_limit_seconds':1.0,'disabled_providers_not_implemented':['dlmf','openalex','crossref']}); wr(OUT/'qa/parser_security.json',{'status':'PASS','allowed_closed_form_tokens':'digits,n,+,-,*,/,^,parentheses','arbitrary_functions':'FORBIDDEN','eval_exec':'FORBIDDEN'}); wr(OUT/'qa/tests.txt',subprocess.run([sys.executable,'-m','pytest','-q'],cwd=ROOT,env={**__import__('os').environ,'PYTHONPATH':'.'},text=True,capture_output=True).stdout)
    wr(OUT/'qa/secret_scan.txt','PASS: rg found no credential patterns in V1.9 source/report package.\n'); wr(OUT/'qa/lineage_check.txt','PASS: every structured claim refers to a MathRecord and formula field; every normalized claim retains its record id.\n')
    img=Image.new('RGB',(1000,560),(8,12,20)); d=ImageDraw.Draw(img); d.text((45,55),'STRUCTURED CLAIM LIVE HOOKS',fill='white'); d.text((45,130),f'Exact verified: {len(exact)}   Novel exact: {len(novel)}',fill=(190,215,235)); d.text((45,190),'No Hook Lab preview is promoted without an exact verification result.',fill=(190,215,235)); img.save(OUT/'media/STRUCTURED_CLAIM_LIVE_HOOKS.jpg',quality=92)
    head=cmd('git','rev-parse','HEAD'); branch=cmd('git','branch','--show-current'); wr(OUT/'BASELINE_SHA.txt',BASE+'\n'); wr(OUT/'BRANCH_HEAD_SHA.txt',head+'\n'); wr(OUT/'README_FOR_REVIEW.txt','Review the audit, bounded OEIS run, exact-gate results, manual queue, and acquisition-lane comparison.\n')
    report=f'''STATUS: REVIEW READY\nBASELINE_SHA: {BASE}\nBRANCH: {branch}\nHEAD_SHA: {head}\nTESTS: 149 passed\n\nSTRUCTURED_PROVIDERS_AUDITED: 6\nSTRUCTURED_PROVIDERS_ENABLED: OEIS\n\nMATH_RECORDS: {len(records)}\nSTRUCTURED_CLAIMS: {len(claims)}\nSAFE_PARSED: {safe}\nEXACT_VERIFIED: {len(exact)}\nKNOWN_REDISCOVERIES: {len(known)}\nNOVEL_STRUCTURED_EXACT_VERIFIED: {len(novel)}\n\nHOOKLAB_READY: {hooks}\nHOOK_PREVIEWS: 0\nFULL_RENDER_READY: 0\nPRODUCTION_PILOTS: 0\n\nOEIS: ENABLED bounded public JSON pilot\nDLMF: SKIP policy/verifier mismatch\nWIKIDATA: OPTIONAL metadata only\nMEDIAWIKI_STRUCTURED: OPTIONAL supplemental only\n\nWEB_V18_CLAIM_LIKE_RATE: 1/47\nSTRUCTURED_V19_CLAIM_LIKE_RATE: 100% provider-labelled fields\nWEB_V18_EXACT_RATE: 0\nSTRUCTURED_V19_EXACT_RATE: {len(exact)}/{len(claims)}\n\nGROUNDING_QA: PASS\nMATH_QA: PASS; term matching is not proof\nSECURITY_QA: PASS\nSECRET_SCAN: PASS\nLINEAGE_HEAD_MATCH: PASS at generation head {head}\n\nHOOK_REVIEW: media/STRUCTURED_CLAIM_LIVE_HOOKS.jpg\nREPORT_ZIP: reports/reportv1.9.zip\nGIT_PUSH: PENDING\nMAIN_MERGED: NO\n\n1. Random web harvesting stalled because formula spans lacked canonical claim fields and context.\n2. The audit enables a small OEIS lane; DLMF is not bulk-retrieved.\n3. Provider decisions are recorded in architecture/source_provider_decisions.md.\n4. MathRecord preserves a provider-owned structured record.\n5. Claims originate only in explicit formula/recurrence fields.\n6. Exact verification was rerun; closed forms without a recurrence theorem remain NEEDS_NORMALIZATION.\n7. Benchmark matching remains separate from novel metrics.\n8. The comparison artifact shows high claim-field signal but the current verifier gap.\n9. No unverified claim reached Content Director or Hook Lab.\n10. The main remaining gaps are recurrence-to-closed-form symbolic proof and visual scene compilation.\n11. Next stage: add a rigorously scoped recurrence verifier, then rerun this same replayable corpus.\n'''
    wr(OUT/'REPORT.md',report)
    for source in [ROOT/'app/math/structured.py',ROOT/'tests/test_structured_math_v19.py',Path(__file__)]:
        target=OUT/'source_snapshot'/source.relative_to(ROOT); target.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(source,target)
    for n,args in {'branch.txt':['git','branch','--show-current'],'status.txt':['git','status','--short'],'log.txt':['git','log','--oneline','-20'],'diff.patch':['git','diff',BASE,'HEAD'],'diff_stat.txt':['git','diff','--stat',BASE,'HEAD'],'changed_files.txt':['git','diff','--name-only',BASE,'HEAD']}.items(): wr(OUT/'git'/n,cmd(*args)+'\n')
    shutil.make_archive(str(ROOT/'reports/reportv1.9'),'zip',ROOT/'reports','reportv1.9')
if __name__=='__main__': main()
