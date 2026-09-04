from app.math.harvest import benchmark_status
def test_spaced_benchmark_titles_are_excluded():
 assert benchmark_status('Triangular numbers')=='KNOWN_CONCEPT_REDISCOVERY'
