from app.math.discovery import QUERIES,candidate,title_formula,graph,precheck
from app.math.structured import OEISProvider
def hit():return {'number':999999,'name':'Example: a(n) = n^2','keyword':'easy,core','formula':['a(n) = 2*a(n-1)-a(n-2)','a(n) = n^2']}
def test_candidate_score_explanation_and_safe_queries():
 c=candidate(hit(),'linear recurrence closed form');assert c.proofability_score>=93 and c.score_breakdown['recurrence_evidence']==20 and c.recurrence_hint=='YES'
 assert all('A' not in q and '1+3' not in q for q in QUERIES)
def test_title_evidence_and_prose_rejection():
 assert title_formula('Example: a(n) = n^2','x').parser_status=='SAFE_PARSED';assert title_formula('A prose title','x') is None
def test_graph_and_precheck_make_generic_proof_pair():
 r=OEISProvider().normalize_record({**hit(),'data':'0,1,4,9,16'});cs=OEISProvider().extract_structured_claims(r);assert graph(r,cs).edges and precheck(r,cs)['status']=='PROOF_ATTEMPT_READY'
