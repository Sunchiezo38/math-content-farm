from app.content.schemas import MathClaim
from app.director.engine import candidate_to_concept_card,contracts,generate_candidates,load_entries,rank_candidates

def entry_for(slug):return next((x for x in load_entries() if x["slug"]==slug),None)
def benchmark_concept(slug):
    entry=entry_for(slug)
    if not entry:return None
    _,_,phenomenon=contracts(entry);candidate=rank_candidates(generate_candidates(phenomenon,entry))[0];return candidate_to_concept_card(candidate,phenomenon,entry)
def benchmark_claims(concept_id):
    entry=next((x for x in load_entries() if concept_id==f"concept.{x['slug']}.director.v1"),None)
    if not entry or entry["verifier"]=="needs_verifier":return []
    return [MathClaim(claim_id=f"claim.{entry['slug']}.core",concept_id=concept_id,statement=entry["claim"],claim_type="identity",symbols={"n":"positive integer"},assumptions=["1 <= n <= 64"],verifier_id=entry["verifier"],severity="blocking",sample_count=64,expected_result="exact equality",explanatory_note=entry["fact"])]
