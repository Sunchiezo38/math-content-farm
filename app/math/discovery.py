"""Deterministic, bounded prefetch ranking for proofable OEIS sequences."""
from __future__ import annotations
import hashlib,re
from typing import Literal
from pydantic import BaseModel,ConfigDict,Field
from app.math.structured import MathRecord,StructuredClaimRecord,OEISProvider,_closed_form_claim
from app.math.sequence_proofs import recurrence_spec,bundles

QUERIES=['linear recurrence closed form','recurrence formula','polynomial closed form','alternating closed form','simple recurrence','constant coefficient recurrence','exact formula sequence','easy formula recurrence','nice recurrence closed form','core sequence formula']
class SequenceDiscoveryCandidate(BaseModel):
 model_config=ConfigDict(extra='forbid');schema_version:str='1.0';candidate_id:str;provider_id:str='oeis';oeis_id:str;title:str;keywords:list[str]=[];formula_field_count:int;recurrence_hint:bool;closed_form_hint:bool;parser_fit_hint:bool;verifier_fit_hint:bool;initial_condition_hint:bool;visual_potential_hint:bool;benchmark_duplicate_hint:bool=False;novelty_hint:bool=True;proofability_score:int=Field(ge=0,le=100);score_breakdown:dict[str,int];discovery_query:str;discovery_method:str='oeis search metadata precheck';status:Literal['PRECHECK_READY','HARD_REJECT','FETCHED']='PRECHECK_READY'
class TitleFormulaEvidence(BaseModel):
 model_config=ConfigDict(extra='forbid');raw_title:str;formula_span:str;surrounding_text:str;parser_status:str;claim_role:str;provenance:dict[str,str]
class FormulaRelationGraph(BaseModel):
 model_config=ConfigDict(extra='forbid');record_id:str;nodes:list[dict];edges:list[dict]
def title_formula(title,record_id):
 m=re.search(r'\b[a-zA-Z]\(n\)\s*=\s*([^;,.]+)',title)
 if not m:return None
 span=m.group(0);return TitleFormulaEvidence(raw_title=title,formula_span=span,surrounding_text=title,parser_status='SAFE_PARSED' if _closed_form_claim(span,record_id) else 'UNSUPPORTED',claim_role='CLOSED_FORM',provenance={'field':'title','record_id':record_id})
def candidate(hit,query):
 fs=[str(x) for x in hit.get('formula',[])]; text=' '.join(fs); rec=bool(re.search(r'\ba\(n\)\s*=.*\ba\(n[-+]\d+\)',re.sub(r'\s+','',text))); closed=bool(re.search(r'\ba\(n\)\s*=\s*(?!.*\ba\(n[-+])',text)); external=bool(re.search(r'\bA\d{6}\s*\(',text)); conj='conjecture' in text.lower(); adv=any(x in text.lower() for x in ['sum_','product_','zeta','catalan','sqrt'])
 b={'recurrence_evidence':20 if rec else 0,'closed_form_evidence':20 if closed else 0,'parser_fit':15 if closed and not adv else 0,'verifier_fit':15 if rec and not external else 0,'initial_conditions':10,'novelty':8,'visual_potential':7 if any(x in text.lower() for x in ['alternat','polynomial','recurrence']) else 0,'source_quality':5 if not conj else 0}; reject=conj or not fs or external or (adv and not rec); score=sum(b.values()) if not reject else 0; aid=f"A{int(hit['number']):06d}";return SequenceDiscoveryCandidate(candidate_id='discovery.'+hashlib.sha256((aid+query).encode()).hexdigest()[:16],oeis_id=aid,title=str(hit.get('name','')),keywords=(hit.get('keyword','').split(',') if isinstance(hit.get('keyword',''),str) else hit.get('keyword',[])),formula_field_count=len(fs),recurrence_hint=rec,closed_form_hint=closed,parser_fit_hint=bool(b['parser_fit']),verifier_fit_hint=bool(b['verifier_fit']),initial_condition_hint=True,visual_potential_hint=bool(b['visual_potential']),proofability_score=score,score_breakdown=b,discovery_query=query,status='HARD_REJECT' if reject else 'PRECHECK_READY')
def graph(record,claims):
 nodes=[{'id':c.structured_claim_id,'role':c.claim_kind} for c in claims]; es=[]
 for b in bundles(record,claims):es.append({'from':b.recurrence_claim_id,'to':b.closed_form_claim_id,'type':'possible_proof_pair'})
 return FormulaRelationGraph(record_id=record.math_record_id,nodes=nodes,edges=es)
def precheck(record,claims):
 gs=graph(record,claims);return {'status':'PROOF_ATTEMPT_READY' if gs.edges else 'BLOCKED','blocker':'' if gs.edges else 'NO_COMPATIBLE_PAIR','graph':gs}
