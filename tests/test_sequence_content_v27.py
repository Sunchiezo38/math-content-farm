from app.math.sequence_content import affordances, capability_requirements, content_director_route, hook_eligible


def _exact_square_proof():
 return {
  'bundle': {
   'math_record_id':'mathrecord.A000290',
   'recurrence_claim_id':'claim.recurrence.square',
   'closed_form_claim_id':'claim.closed.square',
   'source_context':'The squares',
   'closed_form_claim':{'raw_statement':'a(n) = n^2'},
   'recurrence_spec':{'max_delay':1},
  },
  'result':{'status':'VERIFIED_EXACT'},
 }


def test_generic_square_affordance_and_exact_gate():
 p=_exact_square_proof()
 assert 'finite-difference layers' in affordances(p) and hook_eligible(p,'NOVEL_CANDIDATE')


def test_exact_source_backed_claim_builds_director_contracts_and_preview_route():
 result=content_director_route(_exact_square_proof(),'NOVEL_CANDIDATE')
 assert result['status']=='CONTENT_DIRECTOR_READY'
 assert result['research_packet']['status']=='verified'
 assert result['research_packet']['candidate_math_claims'][0]['verifier_id']=='recurrence_closed_form_uniqueness'
 assert result['phenomenon_card']['risk_flags']==[]
 assert result['capability_decision']['decision']=='HOOKLAB_READY_ONLY'
 assert result['hook_lab_eligible'] is True
 assert 'GRID_CELLS' in capability_requirements(_exact_square_proof())


def test_known_exact_rediscovery_never_enters_hook_lab():
 result=content_director_route(_exact_square_proof(),'KNOWN_CONCEPT_REDISCOVERY')
 assert result['status']=='CONTENT_DIRECTOR_READY'
 assert result['hook_lab_eligible'] is False
 assert result['hook_lab_blocker']=='KNOWN_OR_NON_NOVEL'
 assert result['phenomenon_card']['risk_flags']==['KNOWN_PROJECT_CONCEPT']


def test_missing_formula_provenance_rejects_content_route():
 proof=_exact_square_proof(); del proof['bundle']['closed_form_claim_id']
 result=content_director_route(proof,'NOVEL_CANDIDATE')
 assert result=={'status':'REJECTED','blockers':['MISSING_CLOSED_FORM_CLAIM_ID'],'hook_lab_eligible':False}


def test_non_exact_result_cannot_be_promoted_to_hook_lab():
 proof=_exact_square_proof(); proof['result']['status']='CONTRADICTED'
 result=content_director_route(proof,'NOVEL_CANDIDATE')
 assert result['status']=='REJECTED' and result['blockers'][0]=='EXACT_PROOF_REQUIRED'
