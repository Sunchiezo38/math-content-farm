from app.math.oeis_text import parse_text
TEXT='%I A999999\n%S A999999 0,1,4,9,\n%N A999999 Squares.\n%F A999999 a(n) = 2*a(n-1)-a(n-2).\n%F A999999 a(n) = n^2.\n%K A999999 nonn,core\n%O A999999 0,1\n%A A999999 Tester\n%p A999999 dangerous code\n'
def test_strict_text_parser_preserves_programs_inertly():
 r=parse_text(TEXT,query='formula')[0];assert r.oeis_id=='A999999' and r.sequence_terms==[0,1,4,9] and len(r.formula_lines)==2 and r.program_lines_raw==['dangerous code']
def test_bad_anumber_rejected():
 try:parse_text('%I wrong\n');assert False
 except ValueError:pass
