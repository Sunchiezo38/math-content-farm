"""Deterministic, bounded prefetch ranking for proofable OEIS sequences."""
from __future__ import annotations
import hashlib,re
from typing import Literal
from pydantic import BaseModel,ConfigDict,Field
from app.math.structured import MathRecord,StructuredClaimRecord,OEISProvider,_closed_form_claim
from app.math.sequence_proofs import recurrence_spec,bundles

QUERIES=['linear recurrence closed form','recurrence formula','polynomial closed form','alternating closed form','simple recurrence','constant coefficient recurrence','exact formula sequence','easy formula recurrence','nice recurrence closed form','core sequence formula']
class OEISQuerySpec(BaseModel):
 model_config=ConfigDict(extra='forbid');query_id:str;query_text:str;query_family:str;intent:str;expected_recall:str;official_syntax_features:list[str];max_results:int=10;pagination_start:int=0;anti_benchmark_check:bool=True;enabled:bool=True
def calibrated_queries():
 vals=['recurrence','formula','polynomial','alternating','recurrence|formula','keyword:nice','keyword:easy','keyword:core','"linear recurrence"','"closed form"']
 return [OEISQuerySpec(query_id=f'q{i}',query_text=x,query_family='CONTROL' if i<2 else 'KEYWORD' if 'keyword' in x else 'OR_COMBINATION' if '|' in x else 'FORMULA',intent='broad recall',expected_recall='broad',official_syntax_features=['official search q']) for i,x in enumerate(vals)]
class SequenceDiscoveryCandidate(BaseModel):
 model_config=ConfigDict(extra='forbid');schema_version:str='1.0';candidate_id:str;provider_id:str='oeis';oeis_id:str;title:str;keywords:list[str]=[];formula_field_count:int;recurrence_hint:Literal['YES','NO','UNKNOWN'];closed_form_hint:Literal['YES','NO','UNKNOWN'];parser_fit_hint:Literal['YES','NO','UNKNOWN'];verifier_fit_hint:Literal['YES','NO','UNKNOWN'];initial_condition_hint:Literal['YES','NO','UNKNOWN'];visual_potential_hint:Literal['YES','NO','UNKNOWN'];benchmark_duplicate_hint:bool=False;novelty_hint:Literal['YES','NO','UNKNOWN']='UNKNOWN';proofability_score:int=Field(ge=0,le=100);score_breakdown:dict[str,int];discovery_query:str;discovery_method:str='oeis search metadata precheck';status:Literal['PRECHECK_READY','HARD_REJECT','FETCHED']='PRECHECK_READY'
class TitleFormulaEvidence(BaseModel):
 model_config=ConfigDict(extra='forbid');raw_title:str;formula_span:str;surrounding_text:str;parser_status:str;claim_role:str;provenance:dict[str,str]
class FormulaRelationGraph(BaseModel):
 model_config=ConfigDict(extra='forbid');record_id:str;nodes:list[dict];edges:list[dict]
def title_formula(title,record_id):
 m=re.search(r'\b[a-zA-Z]\(n\)\s*=\s*([^;,.]+)',title)
 if not m:return None
 span=m.group(0);return TitleFormulaEvidence(raw_title=title,formula_span=span,surrounding_text=title,parser_status='SAFE_PARSED' if _closed_form_claim(span,record_id) else 'UNSUPPORTED',claim_role='CLOSED_FORM',provenance={'field':'title','record_id':record_id})
def candidate(hit,query):
 fs=[str(x) for x in hit.get('formula',[])]; text=' '.join(fs); metadata=' '.join([str(hit.get('name','')),str(hit.get('comment','')),text]); rec=bool(re.search(r'\ba\(n\)\s*=.*\ba\(n[-+]\d+\)',re.sub(r'\s+','',text))); closed=bool(re.search(r'\ba\(n\)\s*=\s*(?!.*\ba\(n[-+])',text)); external=bool(re.search(r'\bA\d{6}\s*\(',metadata)); conj='conjecture' in metadata.lower(); adv=any(x in metadata.lower() for x in ['sum_','product_','zeta','catalan','sqrt'])
 b={'recurrence_evidence':20 if rec else 5,'closed_form_evidence':20 if closed else 5,'parser_fit':15 if closed and not adv else 5,'verifier_fit':15 if rec and not external else 5,'initial_conditions':10,'novelty':8,'visual_potential':7 if any(x in text.lower() for x in ['alternat','polynomial','recurrence']) else 3,'source_quality':5 if not conj else 0}; reject=conj or external; score=sum(b.values()) if not reject else 0; aid=f"A{int(hit['number']):06d}";yn=lambda x:'YES' if x else 'UNKNOWN';return SequenceDiscoveryCandidate(candidate_id='discovery.'+hashlib.sha256((aid+query).encode()).hexdigest()[:16],oeis_id=aid,title=str(hit.get('name','')),keywords=(hit.get('keyword','').split(',') if isinstance(hit.get('keyword',''),str) else hit.get('keyword',[])),formula_field_count=len(fs),recurrence_hint=yn(rec),closed_form_hint=yn(closed),parser_fit_hint=yn(bool(b['parser_fit'])),verifier_fit_hint=yn(bool(b['verifier_fit'])),initial_condition_hint='UNKNOWN',visual_potential_hint=yn(bool(b['visual_potential'])),proofability_score=score,score_breakdown=b,discovery_query=query,status='HARD_REJECT' if reject else 'PRECHECK_READY')
def graph(record,claims):
 nodes=[{'id':c.structured_claim_id,'role':c.claim_kind} for c in claims]; es=[]
 for b in bundles(record,claims):es.append({'from':b.recurrence_claim_id,'to':b.closed_form_claim_id,'type':'possible_proof_pair'})
 return FormulaRelationGraph(record_id=record.math_record_id,nodes=nodes,edges=es)
def precheck(record,claims):
 gs=graph(record,claims);return {'status':'PROOF_ATTEMPT_READY' if gs.edges else 'BLOCKED','blocker':'' if gs.edges else 'NO_COMPATIBLE_PAIR','graph':gs}
