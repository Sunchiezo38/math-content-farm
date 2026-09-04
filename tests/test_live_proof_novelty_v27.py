from app.math.harvest import benchmark_status
def test_spaced_benchmark_titles_are_excluded():
 assert benchmark_status('Triangular numbers')=='KNOWN_CONCEPT_REDISCOVERY'


def test_known_square_concept_is_not_a_novel_live_claim():
 assert benchmark_status('The squares: a(n) = n^2')=='KNOWN_CONCEPT_REDISCOVERY'
