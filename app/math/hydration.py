"""Format-neutral record hydration; full text search records need no refetch."""
from __future__ import annotations
from enum import Enum
from app.math.structured import MathRecord,OEISProvider
from app.math.oeis_text import OEISTextRecord
class RecordHydrationState(str,Enum): SEARCH_STUB='SEARCH_STUB';PARTIAL='PARTIAL';FULL_FROM_SEARCH='FULL_FROM_SEARCH';FULL_FROM_EXACT_FETCH='FULL_FROM_EXACT_FETCH';FULL_FROM_SNAPSHOT='FULL_FROM_SNAPSHOT'
def hydration_state(r:OEISTextRecord):
 return RecordHydrationState.FULL_FROM_SEARCH if r.name and r.sequence_terms and r.formula_lines and r.keywords else RecordHydrationState.PARTIAL
def text_to_math_record(r:OEISTextRecord):
 p={'number':int(r.oeis_id[1:]),'name':r.name,'data':','.join(map(str,r.sequence_terms)),'formula':r.formula_lines,'keyword':','.join(r.keywords),'comment':r.comments,'revision':None}
 return OEISProvider().normalize_record(p).model_copy(update={'source_revision':r.body_sha256,'snapshot_path':r.source_url})
def hydration_metrics(records):
 return {s.value:sum(hydration_state(x)==s for x in records) for s in RecordHydrationState}
