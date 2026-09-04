from app.math.oeis_text import parse_text
from app.math.hydration import hydration_state,RecordHydrationState,text_to_math_record
T='%I A999999\n%S A999999 0,1,4,9\n%N A999999 Squares\n%F A999999 a(n)=n^2\n%K A999999 nonn,core\n%O A999999 0,1\n'
def test_full_text_search_is_hydrated_without_exact_fetch():
 r=parse_text(T)[0];assert hydration_state(r)==RecordHydrationState.FULL_FROM_SEARCH;assert text_to_math_record(r).sequence_terms==[0,1,4,9]
