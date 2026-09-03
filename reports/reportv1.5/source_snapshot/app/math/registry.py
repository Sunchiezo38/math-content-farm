from __future__ import annotations
from typing import Callable
from fractions import Fraction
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

def _fraction(value: Fraction) -> str:
    return f"{value.numerator}/{value.denominator}"

@verifier("verify_geometric_half_sum")
def verify_geometric_half_sum(claim: MathClaim) -> dict:
    evidence=[]
    for n in range(1,claim.sample_count+1):
        actual=sum((Fraction(1,2**k) for k in range(1,n+1)),Fraction())
        expected=Fraction(1)-Fraction(1,2**n)
        evidence.append({"n":n,"partial_sum":_fraction(actual),"one_minus_remainder":_fraction(expected),"exact":actual==expected})
    passed=all(x["exact"] for x in evidence)
    return {"sample_domain":f"n=1..{claim.sample_count}","expected":claim.expected_result,"actual":"all exact rational equalities" if passed else "mismatch","max_error":0 if passed else None,"status":"PASS" if passed else "FAIL","evidence":evidence}

@verifier("verify_geometric_half_remainder")
def verify_geometric_half_remainder(claim: MathClaim) -> dict:
    remainder=Fraction(1);evidence=[]
    for n in range(1,claim.sample_count+1):
        remainder/=2;expected=Fraction(1,2**n)
        evidence.append({"n":n,"remaining_area":_fraction(remainder),"formula":_fraction(expected),"exact":remainder==expected})
    passed=all(x["exact"] for x in evidence)
    return {"sample_domain":f"n=1..{claim.sample_count}","expected":claim.expected_result,"actual":"all exact rational equalities" if passed else "mismatch","max_error":0 if passed else None,"status":"PASS" if passed else "FAIL","evidence":evidence}

@verifier("verify_geometric_half_limit")
def verify_geometric_half_limit(claim: MathClaim) -> dict:
    values=[Fraction(1,2**n) for n in range(1,claim.sample_count+1)]
    positive=all(x>0 for x in values);monotone=all(b<a for a,b in zip(values,values[1:]))
    return {"sample_domain":f"n=1..{claim.sample_count} (sanity only)","expected":claim.expected_result,
            "actual":"positive and strictly decreasing; limit follows from the standard |q|<1 geometric-sequence theorem",
            "max_error":None,"status":"PASS" if positive and monotone else "FAIL",
            "evidence":{"exact_formula":"r_n = 2^-n","positive":positive,"strictly_decreasing":monotone,
                        "theorem":"q^n -> 0 for |q| < 1","q":"1/2","samples":[_fraction(x) for x in values]}}

@verifier("verify_triangular_sum")
def verify_triangular_sum(claim):
    evidence=[{"n":n,"sum":sum(range(1,n+1)),"formula":n*(n+1)//2} for n in range(1,claim.sample_count+1)];passed=all(x["sum"]==x["formula"] for x in evidence)
    return {"sample_domain":f"n=1..{claim.sample_count}","expected":claim.expected_result,"actual":"all exact" if passed else "mismatch","max_error":0,"status":"PASS" if passed else "FAIL","evidence":evidence}
@verifier("verify_powers_two_sum")
def verify_powers_two_sum(claim):
    evidence=[{"n":n,"sum":sum(2**k for k in range(n)),"formula":2**n-1} for n in range(1,claim.sample_count+1)];passed=all(x["sum"]==x["formula"] for x in evidence)
    return {"sample_domain":f"n=1..{claim.sample_count}","expected":claim.expected_result,"actual":"all exact" if passed else "mismatch","max_error":0,"status":"PASS" if passed else "FAIL","evidence":evidence}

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
