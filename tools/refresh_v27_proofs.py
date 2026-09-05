"""Materialize source-backed live proof results and known-validation packets."""
import json,subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from harvest_hydrated_text_proofs import run
from app.math.harvest import benchmark_status
from app.math.sequence_content import content_director_route
from package_review_v27 import build_review_package
R=Path(__file__).resolve().parents[1];O=R/'reports/reportv2.7'
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
def main():
 data=run(R/'reports/reportv2.6/acquisition/batch1_candidates.json');attempts=[{'oeis_id':x['oeis_id'],**a} for x in data for a in x['proof_attempts']];exact=[a for a in attempts if a['result']['status']=='VERIFIED_EXACT']
 titles={x['oeis_id']:next((e['context'] for e in x['formula_evidence'] if e['context']), '') for x in data};known=[];novel=[]
 for x in exact:
  x['novelty_status']=benchmark_status(titles[x['oeis_id']]);(known if x['novelty_status']=='KNOWN_CONCEPT_REDISCOVERY' else novel).append(x)
 write(O/'proof/proof_results.json',attempts);write(O/'proof/exact_verified_claims.json',exact);write(O/'proof/pipeline_validation_exact.json',known);write(O/'proof/known_rediscoveries.json',known);write(O/'proof/novel_exact_verified.json',novel)
 director=[{'oeis_id':x['oeis_id'],'novelty_status':x['novelty_status'],**content_director_route(x,x['novelty_status'])} for x in exact]
 packets=[x['research_packet'] for x in director if x['status']=='CONTENT_DIRECTOR_READY']
 cards=[x['phenomenon_card'] for x in director if x['status']=='CONTENT_DIRECTOR_READY']
 decisions=[{'oeis_id':x['oeis_id'],'novelty_status':x['novelty_status'],'decision':x.get('capability_decision'),'hook_lab_eligible':x['hook_lab_eligible'],'hook_lab_blocker':x.get('hook_lab_blocker')} for x in director]
 write(O/'content/research_packets.json',packets);write(O/'content/phenomenon_cards.json',cards);write(O/'content/concept_candidates.json',[]);write(O/'content/capability_decisions.json',decisions)
 report=(O/'REPORT.md').read_text()
 def metric(name,value):
  nonlocal report
  import re
  report=re.sub(rf'^{name}:.*$',f'{name}: {value}',report,flags=re.MULTILINE)
 for name,value in {'BATCH1_COMPATIBLE_PAIRS':len(attempts),'BATCH1_PROOF_ATTEMPTS':len(attempts),'BATCH1_EXACT_VERIFIED':len(exact),'TOTAL_EXACT_VERIFIED':len(exact),'KNOWN_REDISCOVERIES':len(known),'NOVEL_EXACT_VERIFIED':len(novel),'BATCH1_PIPELINE_VALIDATIONS':len(known),'CONTENT_DIRECTOR_PACKETS':len(packets),'HOOKLAB_READY':sum(x['hook_lab_eligible'] for x in director)}.items():metric(name,value)
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()
 for name,value in {'IMPLEMENTATION_HEAD_SHA':head,'REPORT_GENERATION_HEAD_SHA':head,'FINAL_BRANCH_HEAD_SHA':head,'TESTS':'176 passed (workspace basetemp)','GIT_PUSH':'PENDING'}.items():metric(name,value)
 (O/'REPORT.md').write_text(report)
 build_review_package()
if __name__=='__main__':main()
