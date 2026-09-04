from app.math.acquisition import execute_acquisition, plan_acquisition
from app.math.discovery import OEISQuerySpec


def spec(query_id: str, text: str) -> OEISQuerySpec:
    return OEISQuerySpec(query_id=query_id, query_text=text, query_family="TEST", intent="test", expected_recall="test", official_syntax_features=[])


def good(number: int) -> dict:
    return {"number": number, "name": "Example: a(n) = n^2", "keyword": "easy,core", "formula": ["a(n) = 2*a(n-1)-a(n-2)", "a(n) = n^2"]}


def test_two_stage_acquisition_is_bounded_and_deduplicates_before_fetch():
    searches = []
    def search(query):
        searches.append(query.query_id)
        return [good(7), good(8), good(9)]
    plan = plan_acquisition([spec("one", "formula"), spec("two", "recurrence")], search, max_prechecks=4, max_full_fetches=2)
    assert plan.metrics.query_requests == 2
    assert plan.metrics.prechecked_records == 4
    assert len(plan.candidates) == 3
    assert [item.oeis_id for item in plan.selected] == ["A000007", "A000008"]
    fetched = []
    run = execute_acquisition(plan, lambda oeis_id: fetched.append(oeis_id) or {"oeis_id": oeis_id})
    assert fetched == ["A000007", "A000008"]
    assert run.metrics.full_fetch_requests == 2


def test_hard_reject_never_consumes_full_fetch_budget():
    advanced = {"number": 1, "name": "conjecture", "keyword": "", "formula": ["a(n) = zeta(n)"]}
    plan = plan_acquisition([spec("one", "formula")], lambda _: [advanced, good(2)], max_prechecks=5, max_full_fetches=5)
    assert plan.metrics.hard_rejects == 1
    assert [item.oeis_id for item in plan.selected] == ["A000002"]
