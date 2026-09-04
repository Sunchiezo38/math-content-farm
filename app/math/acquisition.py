"""Bounded, deterministic two-stage OEIS acquisition orchestration.

The module deliberately has no HTTP dependency.  Callers provide inert search
and fetch functions, which keeps the policy testable and prevents a successful
run from silently widening its network budget.
"""
from __future__ import annotations

from collections.abc import Callable, Iterable
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from .discovery import OEISQuerySpec, SequenceDiscoveryCandidate, candidate


class AcquisitionMetrics(BaseModel):
    model_config = ConfigDict(extra="forbid")
    query_requests: int = 0
    prechecked_records: int = 0
    full_fetch_requests: int = 0
    hard_rejects: int = 0


class AcquisitionPlan(BaseModel):
    model_config = ConfigDict(extra="forbid")
    query_specs: list[OEISQuerySpec]
    candidates: list[SequenceDiscoveryCandidate]
    selected: list[SequenceDiscoveryCandidate]
    metrics: AcquisitionMetrics
    max_prechecks: int = Field(ge=1, le=500)
    max_full_fetches: int = Field(ge=1, le=50)


class AcquisitionRun(AcquisitionPlan):
    """A plan plus the bounded set of fully hydrated provider payloads."""

    fetched_records: list[dict[str, Any]]


def _prefer(left: SequenceDiscoveryCandidate, right: SequenceDiscoveryCandidate) -> SequenceDiscoveryCandidate:
    """Stable duplicate resolution: score, then query, then candidate id."""
    return min((left, right), key=lambda item: (-item.proofability_score, item.discovery_query, item.candidate_id))


def plan_acquisition(
    query_specs: Iterable[OEISQuerySpec],
    search: Callable[[OEISQuerySpec], Iterable[dict[str, Any]]],
    *,
    max_prechecks: int = 100,
    max_full_fetches: int = 30,
) -> AcquisitionPlan:
    """Perform broad metadata search and select only top proofable records.

    A candidate is scored from search metadata before any full-record request.
    Both budgets are hard caps, including when a provider returns more hits.
    """
    if not 1 <= max_prechecks <= 500:
        raise ValueError("max_prechecks must be between 1 and 500")
    if not 1 <= max_full_fetches <= 50:
        raise ValueError("max_full_fetches must be between 1 and 50")
    specs = [spec for spec in query_specs if spec.enabled]
    metrics = AcquisitionMetrics()
    by_oeis: dict[str, SequenceDiscoveryCandidate] = {}
    for spec in specs:
        if metrics.prechecked_records >= max_prechecks:
            break
        metrics.query_requests += 1
        for hit in search(spec):
            if metrics.prechecked_records >= max_prechecks:
                break
            metrics.prechecked_records += 1
            item = candidate(hit, spec.query_text)
            if item.status == "HARD_REJECT":
                metrics.hard_rejects += 1
            existing = by_oeis.get(item.oeis_id)
            by_oeis[item.oeis_id] = item if existing is None else _prefer(existing, item)
    candidates = sorted(by_oeis.values(), key=lambda item: (-item.proofability_score, item.oeis_id, item.discovery_query))
    selected = [item for item in candidates if item.status == "PRECHECK_READY"][:max_full_fetches]
    return AcquisitionPlan(query_specs=specs, candidates=candidates, selected=selected, metrics=metrics, max_prechecks=max_prechecks, max_full_fetches=max_full_fetches)


def execute_acquisition(plan: AcquisitionPlan, fetch: Callable[[str], dict[str, Any]]) -> AcquisitionRun:
    """Fetch exactly the selected records; no score-based retry expansion."""
    fetched = [fetch(item.oeis_id) for item in plan.selected]
    metrics = plan.metrics.model_copy(update={"full_fetch_requests": len(fetched)})
    payload = plan.model_dump()
    payload["metrics"] = metrics
    return AcquisitionRun(**payload, fetched_records=fetched)
