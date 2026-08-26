from __future__ import annotations
from typing import Callable
from app.content.schemas import MathClaim

Verifier = Callable[[MathClaim], dict]
REGISTRY: dict[str, Verifier] = {}

def verifier(name: str):
    def register(fn: Verifier):
        REGISTRY[name] = fn
        return fn
    return register

@verifier("verify_odd_sum")
def verify_odd_sum(claim: MathClaim) -> dict:
    evidence = [{"n": n, "sum": sum(2*k-1 for k in range(1, n+1)), "square": n*n} for n in range(1, claim.sample_count+1)]
    return {"sample_domain": f"n=1..{claim.sample_count}", "expected": claim.expected_result, "actual": "all exact" if all(x["sum"] == x["square"] for x in evidence) else "mismatch", "max_error": 0, "status": "PASS" if all(x["sum"] == x["square"] for x in evidence) else "FAIL", "evidence": evidence}

@verifier("verify_odd_difference")
def verify_odd_difference(claim: MathClaim) -> dict:
    evidence = [{"k": k, "difference": k*k-(k-1)*(k-1), "odd": 2*k-1} for k in range(1, claim.sample_count+1)]
    return {"sample_domain": f"k=1..{claim.sample_count}", "expected": claim.expected_result, "actual": "all exact" if all(x["difference"] == x["odd"] for x in evidence) else "mismatch", "max_error": 0, "status": "PASS" if all(x["difference"] == x["odd"] for x in evidence) else "FAIL", "evidence": evidence}

def verify_claims(claims: list[MathClaim]) -> list[dict]:
    records = []
    for claim in claims:
        if claim.verifier_id not in REGISTRY:
            raise RuntimeError(f"missing verifier: {claim.verifier_id}")
        result = {"claim_id": claim.claim_id, "verifier_id": claim.verifier_id, "severity": claim.severity, **REGISTRY[claim.verifier_id](claim)}
        records.append(result)
        if claim.severity == "blocking" and result["status"] != "PASS":
            raise RuntimeError(f"blocking math claim failed: {claim.claim_id}")
    return records
