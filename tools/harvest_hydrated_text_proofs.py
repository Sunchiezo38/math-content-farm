"""Replay hydrated official TEXT records through source-backed proof bundles."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app.math.oeis_text import OEISTextRecord
from app.math.hydration import text_to_math_record
from app.math.formula_evidence import extract
from app.math.structured import StructuredClaimRecord
from app.math.sequence_proofs import bundles,prove
def run(path):
 out=[]
 for raw in json.loads(Path(path).read_text()):
  tr=OEISTextRecord.model_validate(raw);record=text_to_math_record(tr);evidence=extract(tr)
  claims=[StructuredClaimRecord(structured_claim_id=e.evidence_id,math_record_id=record.math_record_id,claim_kind='RECURRENCE' if e.semantic_role=='RECURRENCE' else 'CLOSED_FORM',raw_formula=e.raw_formula_span,raw_context=e.context,formula_field_name=e.source_field_type,provenance={'provider':'oeis','locator':tr.source_url,'revision':tr.body_sha256,'field':e.source_field_type}) for e in evidence if e.parse_status=='EXTRACTED']
  attempts=[{'bundle':b.model_dump(mode='json'),'result':prove(b)} for b in bundles(record,claims)]
  out.append({'oeis_id':tr.oeis_id,'formula_evidence':[e.model_dump() for e in evidence],'proof_attempts':attempts})
 return out
if __name__=='__main__':print(json.dumps(run(sys.argv[1]),indent=2))
