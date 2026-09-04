"""Deterministic, source-agnostic visual affordances for exact sequence proofs."""
from __future__ import annotations
def affordances(proof:dict):
 raw=str(proof.get('bundle',{}).get('closed_form_claim',{}).get('raw_statement','')).lower(); rec=str(proof.get('bundle',{}).get('recurrence_spec',{}))
 out=['recurrence versus closed-form comparison','sequence term timeline']
 if 'n' in raw and '^2' in raw:out += ['finite-difference layers','staircase accumulation']
 if 'delay=1' in rec or 'max_delay=1' in rec:out += ['recurrence dependency arrows']
 if '(-1)' in raw:out += ['parity split']
 return list(dict.fromkeys(out))
def hook_eligible(proof:dict,novelty:str):return proof.get('result',{}).get('status')=='VERIFIED_EXACT' and novelty=='NOVEL_CANDIDATE' and bool(affordances(proof))
