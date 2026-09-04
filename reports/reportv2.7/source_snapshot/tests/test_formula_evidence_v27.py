from app.math.oeis_text import parse_text
from app.math.formula_evidence import extract
def test_name_chain_and_formula_recurrence_cross_field():
 t='%I A999999\n%S A999999 0,1,3,6\n%N A999999 Example: a(n) = binomial(n+1,2) = n*(n+1)/2.\n%F A999999 a(n) = a(n-1) + n.\n%K A999999 nonn\n';e=extract(parse_text(t)[0]);assert len(e)==3 and sum(x.semantic_role=='RECURRENCE' for x in e)==1
