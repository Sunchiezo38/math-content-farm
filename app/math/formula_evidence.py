"""Provider-field formula evidence; title and %F clauses remain source-backed."""
from __future__ import annotations
import hashlib,re
from pydantic import BaseModel,ConfigDict
from app.math.oeis_text import OEISTextRecord
class FormulaEvidence(BaseModel):
 model_config=ConfigDict(extra='forbid');evidence_id:str;oeis_id:str;source_field_type:str;source_line_index:int;raw_line:str;raw_formula_span:str;normalized_formula_span:str;context:str='';attribution:str='';domain_text:str='';conjecture_status:str='NON_CONJECTURAL';external_refs:list[str]=[];parse_status:str='EXTRACTED';semantic_role:str='UNKNOWN';provenance_hash:str
def extract(r:OEISTextRecord):
 out=[]
 def add(field,i,line):
  # chained direct equality alternatives, not prose inference
  m=re.search(r'\ba\(n(?:\s*[+-]\s*\d+)?\)\s*=\s*([^.;]+)',line)
  if not m:return
  parts=[x.strip() for x in m.group(1).split('=') if x.strip()]
  for j,x in enumerate(parts):
   raw=f'a(n) = {x}'; role='RECURRENCE' if re.search(r'\ba\(n[-+]\d+\)',x.replace(' ','')) else 'CLOSED_FORM';out.append(FormulaEvidence(evidence_id='fe.'+hashlib.sha256((r.oeis_id+field+str(i)+str(j)+raw).encode()).hexdigest()[:16],oeis_id=r.oeis_id,source_field_type=field,source_line_index=i,raw_line=line,raw_formula_span=raw,normalized_formula_span=raw,context=r.name,external_refs=re.findall(r'\bA\d{6}\b',raw),semantic_role=role,provenance_hash=hashlib.sha256(line.encode()).hexdigest()))
 add('NAME',0,r.name)
 for i,line in enumerate(r.formula_lines):
  for clause in re.split(r';\s*',line):add('FORMULA',i,clause)
 return out
