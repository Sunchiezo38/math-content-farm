"""Conservative recurrence + initial-value uniqueness proofs (no CAS/eval)."""
from __future__ import annotations
import hashlib,re
from fractions import Fraction
from typing import Literal
from pydantic import BaseModel,ConfigDict,Field
from app.math.bridge import Add,Divide,Integer,MathNode,Multiply,Power,Rational,Subtract,Symbol,evaluate,node_from_dict
from app.math.structured import MathRecord,StructuredClaimRecord,_closed_form_claim

def hid(s): return hashlib.sha256(s.encode()).hexdigest()[:16]
class InitialCondition(BaseModel):
    model_config=ConfigDict(extra='forbid'); index:int=Field(ge=0,le=64); value:int; provenance:Literal['PROVIDER_SEQUENCE_VALUE','EXPLICIT_SOURCE']
class RecurrenceTerm(BaseModel):
    model_config=ConfigDict(extra='forbid'); coefficient:Fraction; delay:int=Field(gt=0,le=16)
class RecurrenceSpec(BaseModel):
    model_config=ConfigDict(extra='forbid'); schema_version:str='1.0'; recurrence_id:str; source_claim_ids:list[str]; sequence_name:str=Field(pattern=r'^[A-Za-z][A-Za-z0-9_]{0,15}$'); index_symbol:str='n'; lhs_index:str='n'; rhs_terms:list[RecurrenceTerm]=Field(max_length=8); inhomogeneous_term:str='0'; domain_start:int=Field(ge=0,le=64); assumptions:list[str]=[]; initial_conditions:list[InitialCondition]=[]; recurrence_order:int=Field(ge=1,le=16); max_delay:int=Field(ge=1,le=16); parser_method:str='controlled linear recurrence v1'; confidence:float=1.; status:Literal['SAFE_PARSED','AMBIGUOUS','UNSUPPORTED','INSUFFICIENT_INITIAL_CONDITIONS','CONJECTURAL']='SAFE_PARSED'
class SequenceProofBundle(BaseModel):
    model_config=ConfigDict(extra='forbid'); math_record_id:str; recurrence_claim_id:str; closed_form_claim_id:str; recurrence_spec:RecurrenceSpec; closed_form_claim:dict; initial_conditions:list[InitialCondition]; source_context:str; proof_status:str='PENDING'; rejection_reasons:list[str]=[]

def classify_recurrence(raw:str):
    compact=re.sub(r'\s+','',raw.split('._')[0]).rstrip('.')
    m=re.match(r'([A-Za-z]\w*)\(n\)=(.+)$',compact)
    if not m:return None
    name,rhs=m.groups(); terms=[]
    # Explicitly only constant coefficient * same named shifted sequence terms.
    for sign,coef,delay in re.findall(r'([+-]?)(?:(\d+(?:/\d+)?)\*?)?'+re.escape(name)+r'\(n-(\d+)\)',rhs):
        c=Fraction(coef or 1); terms.append(((-1 if sign=='-' else 1)*c,int(delay)))
    rebuilt=''.join((('+' if c>=0 else '-')+(('' if abs(c)==1 else str(abs(c))+'*')+name+'(n-'+str(d)+')')) for c,d in terms).lstrip('+')
    remainder=rhs
    for c,d in terms:
      atom=(('' if abs(c)==1 else str(abs(c))+'*')+name+'(n-'+str(d)+')')
      remainder=remainder.replace(('+' if c>=0 else '-')+atom,'',1).replace(atom if c>=0 else '', '',1)
    remainder=remainder.strip('+') or '0'
    return (name,terms,remainder) if terms and re.fullmatch(r'[0-9n+\-*/^()]+',remainder) else None

def recurrence_spec(claim:StructuredClaimRecord,record:MathRecord):
    if claim.parse_status=='CONJECTURAL': return None
    parsed=classify_recurrence(claim.raw_formula)
    if not parsed:return None
    name,terms,inhom=parsed; order=max(d for _,d in terms); initials=[InitialCondition(index=i,value=x,provenance='PROVIDER_SEQUENCE_VALUE') for i,x in enumerate(record.sequence_terms[:order])]
    status='SAFE_PARSED' if len(initials)==order else 'INSUFFICIENT_INITIAL_CONDITIONS'
    return RecurrenceSpec(recurrence_id='recurrence.'+hid(claim.structured_claim_id),source_claim_ids=[claim.structured_claim_id],sequence_name=name,rhs_terms=[RecurrenceTerm(coefficient=c,delay=d) for c,d in terms],inhomogeneous_term=inhom,domain_start=order,initial_conditions=initials,recurrence_order=order,max_delay=order,status=status)

def poly_degree(node:MathNode):
    if isinstance(node,(Integer,Rational)):return 0
    if isinstance(node,Symbol):return 1 if node.name=='n' else 99
    if isinstance(node,Add):return max(map(poly_degree,node.terms))
    if isinstance(node,Subtract):return max(poly_degree(node.lhs),poly_degree(node.rhs))
    if isinstance(node,Multiply):return sum(map(poly_degree,node.factors))
    if isinstance(node,Divide):return poly_degree(node.numerator) if poly_degree(node.denominator)==0 else 99
    if isinstance(node,Power):
      try:
       if evaluate(node.base,{}) == -1:return 0 # parity basis (-1)^(affine integer n)
      except ValueError: pass
    if isinstance(node,Power) and isinstance(node.exponent,Integer):return poly_degree(node.base)*node.exponent.value
    return 99

def prove(bundle:SequenceProofBundle):
    spec=bundle.recurrence_spec; ast=node_from_dict(bundle.closed_form_claim['rhs_ast']); degree=poly_degree(ast); inhom=_closed_form_claim('a(n)='+spec.inhomogeneous_term,bundle.math_record_id)
    if not inhom:return {'status':'NEEDS_VERIFIER','exact':False,'reason':'unsupported inhomogeneous term'}
    if spec.status!='SAFE_PARSED' or degree>12:return {'status':'NEEDS_VERIFIER','exact':False,'reason':'unsupported recurrence or non-polynomial closed form'}
    # The residual is a polynomial of degree <= degree.  Checking degree+1
    # exact points is the polynomial identity theorem, not sequence sampling.
    alternating=any(isinstance(x,Power) and _is_minus_one(x.base) for x in _walk(ast))
    # For P(n)+(-1)^n Q(n), restrict each parity class: the residual becomes
    # an ordinary rational polynomial.  degree+1 points per class proves its
    # zero polynomial by the identity theorem, not by sequence sampling.
    starts=[spec.domain_start, spec.domain_start+1] if alternating else [spec.domain_start]
    for start in starts:
      for n in range(start,start+(2 if alternating else 1)*(degree+1),2 if alternating else 1):
        lhs=evaluate(ast,{'n':n}); rhs=sum((t.coefficient*evaluate(ast,{'n':n-t.delay}) for t in spec.rhs_terms),Fraction()) + evaluate(inhom.rhs_ast,{'n':n})
        if lhs!=rhs:return {'status':'CONTRADICTED','exact':False,'counterexample':{'n':n,'lhs':str(lhs),'rhs':str(rhs)}}
    for initial in spec.initial_conditions:
        if evaluate(ast,{'n':initial.index}) != initial.value:return {'status':'CONTRADICTED','exact':False,'counterexample':{'n':initial.index,'initial':initial.value}}
    return {'status':'VERIFIED_EXACT','exact':True,'method':'RECURRENCE_CLOSED_FORM_UNIQUENESS; parity-aware polynomial residual identity theorem' if alternating else 'RECURRENCE_CLOSED_FORM_UNIQUENESS; polynomial residual identity theorem','initial_conditions':len(spec.initial_conditions),'theorem':'deterministic recurrence plus required initial values is unique','alternating_residual_q': '0' if alternating else None}

def _walk(node):
    yield node
    for value in node.model_dump(mode='python').values():
      if isinstance(value,dict) and 'type' in value:
       yield from _walk(node_from_dict(value))
      elif isinstance(value,list):
       for x in value:
        if isinstance(x,dict) and 'type' in x:yield from _walk(node_from_dict(x))

def _is_minus_one(node):
 try:return evaluate(node,{}) == -1
 except ValueError:return False

def bundles(record:MathRecord,claims:list[StructuredClaimRecord]):
    recs=[(c,recurrence_spec(c,record)) for c in claims]; recs=[x for x in recs if x[1]]; out=[]
    for rc,spec in recs:
        for cf in claims:
            if cf.claim_kind=='RECURRENCE':continue
            normalized=_closed_form_claim(cf.raw_formula.split('._')[0],record.math_record_id)
            if normalized and spec.sequence_name=='a':out.append(SequenceProofBundle(math_record_id=record.math_record_id,recurrence_claim_id=rc.structured_claim_id,closed_form_claim_id=cf.structured_claim_id,recurrence_spec=spec,closed_form_claim=normalized.model_dump(mode='json'),initial_conditions=spec.initial_conditions,source_context=record.title))
    return out
