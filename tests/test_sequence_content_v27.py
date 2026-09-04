from app.math.sequence_content import affordances,hook_eligible
def test_generic_square_affordance_and_exact_gate():
 p={'bundle':{'closed_form_claim':{'raw_statement':'a(n) = n^2'},'recurrence_spec':{'max_delay':1}},'result':{'status':'VERIFIED_EXACT'}}
 assert 'finite-difference layers' in affordances(p) and hook_eligible(p,'NOVEL_CANDIDATE')
