from app.math.oeis_text import parse_text
from app.math.formula_evidence import extract
def test_name_chain_and_formula_recurrence_cross_field():
 t='%I A999999\n%S A999999 0,1,3,6\n%N A999999 Example: a(n) = binomial(n+1,2) = n*(n+1)/2.\n%F A999999 a(n) = a(n-1) + n.\n%K A999999 nonn\n';e=extract(parse_text(t)[0]);assert len(e)==3 and sum(x.semantic_role=='RECURRENCE' for x in e)==1

def test_shifted_lhs_is_preserved_and_not_normalized_to_a_of_n():
 t='%I A999998\n%S A999998 0,1,3\n%F A999998 a(n+1) = a(n) + n.\n%K A999998 nonn\n'
 e=extract(parse_text(t)[0]);assert len(e)==1
 assert e[0].raw_formula_span.startswith('a(n+1) =')
 assert e[0].normalized_formula_span=='' and e[0].parse_status=='UNSUPPORTED_SHIFTED_LHS'

def test_equals_inside_sum_subscript_does_not_create_a_constant_claim():
 t='%I A999997\n%S A999997 0,1,3\n%F A999997 a(n) = Sum_{k=1..n} k.\n%K A999997 nonn\n'
 e=extract(parse_text(t)[0]);assert len(e)==1
 assert e[0].raw_formula_span=='a(n) = Sum_{k=1..n} k'
 assert e[0].raw_formula_span!='a(n) = 1'

def test_relation_with_a_of_n_as_a_factor_is_not_a_closed_form_claim():
 t='%I A999996\n%S A999996 0,1,3\n%F A999996 a(8*a(n))/a(n) = 4*(2*n+1)^2.\n%K A999996 nonn\n'
 assert extract(parse_text(t)[0])==[]
