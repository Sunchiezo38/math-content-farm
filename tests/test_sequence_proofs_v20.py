from app.math.bridge import SequenceRef,node_from_dict,Symbol
from app.math.structured import OEISProvider
from app.math.sequence_proofs import bundles,prove,recurrence_spec

def payload(): return {'number':110315,'name':'generic polynomial sequence','data':'0,1,2,3,4,5','keyword':'nonn,core,easy,nice','formula':['a(n) = 2*a(n-1) - a(n-2)','a(n) = n']}
def test_sequence_ref_round_trip_and_tag_normalization():
    ref=SequenceRef(sequence_name='a',index_ast=Symbol(name='n')); assert node_from_dict(ref.model_dump())==ref
    assert OEISProvider().normalize_record(payload()).subject_tags==['nonn','core','easy','nice']
def test_structural_recurrence_and_no_duplicate_claims():
    r=OEISProvider().normalize_record(payload()); claims=OEISProvider().extract_structured_claims(r)
    assert len(claims)==2 and claims[0].claim_kind=='RECURRENCE' and claims[1].claim_kind=='CLOSED_FORM'
def test_polynomial_recurrence_uniqueness_proof_and_wrong_initial_fails():
    r=OEISProvider().normalize_record(payload()); b=bundles(r,OEISProvider().extract_structured_claims(r))[0]
    assert prove(b)['status']=='VERIFIED_EXACT'
    bad=r.model_copy(update={'sequence_terms':[1,0,0,0,0,0]}); b=bundles(bad,OEISProvider().extract_structured_claims(bad))[0]; assert prove(b)['status']=='CONTRADICTED'

def test_inhomogeneous_polynomial_recurrence_is_exact():
    p={'number':999998,'name':'generic','data':'0,1,3,6,10','formula':['a(n) = a(n-1) + n','a(n) = n*(n+1)/2'],'keyword':'nonn'}
    r=OEISProvider().normalize_record(p); b=bundles(r,OEISProvider().extract_structured_claims(r))[0]
    assert prove(b)['status']=='VERIFIED_EXACT'
