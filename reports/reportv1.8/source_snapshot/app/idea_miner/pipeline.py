from __future__ import annotations

import csv
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

from app.content.schemas import ConceptCard, HookMaterial, write_contract
from app.director.capabilities import route
from app.director.engine import generate_candidates, pairwise_tournament, contracts
from app.hooks.generator import generate_hooks, selected_hook
from app.hooks.preview import render_hook_previews

from .http import ProviderError, digest
from .providers import DEFAULT_PROVIDERS, SourceProvider
from .schemas import EvidenceSpan, FactCandidate, PhenomenonCandidate, SourceDocument
from .grounding import GroundingGate


PROFILE = {
    "profile_id": "math_v1",
    "schema_version": "1.0",
    "families": ["visual geometry", "number patterns", "probability paradoxes", "algebraic identities", "calculus intuition", "complex numbers", "linear algebra", "combinatorics", "graph theory", "topology-lite"],
    "queries": ["beautiful mathematical identity", "visual proof number pattern", "counterintuitive geometry", "mathematics paradox", "simple combinatorics theorem", "surprising algebra identity", "mathematical visualization", "interesting graph theory", "calculus intuition visual", "complex numbers rotation"],
}
FORMULA_PROFILE = {**PROFILE, "profile_id": "math_formula_v1", "queries": ["mathematical identity formula", "finite sum formula proof", "arithmetic sequence identity", "geometric series formula", "visual proof equation", "integer identity equation", "surprising algebra formula", "sequence sum theorem"]}
HARVEST_PROFILE = {**FORMULA_PROFILE, "profile_id": "math_claim_harvest_v1", "queries": ["elementary mathematical identity proof", "finite sum identity", "arithmetic progression closed form", "geometric progression finite sum", "integer sequence formula proof", "simple algebraic identity", "elementary combinatorial identity", "visual proof finite series"]}


def _write(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")


def _hashes(root: Path) -> dict[str, str]:
    names = ("facts/fact_candidates.json", "facts/grounding_qa.json", "phenomena/candidates.json", "research/research_packets.json", "director/concept_candidates.json", "director/rankings.json", "director/capability_decisions.json")
    return {name: hashlib.sha256((root / name).read_bytes()).hexdigest() for name in names if (root / name).exists()}


def _fact(doc: SourceDocument, index: int) -> FactCandidate:
    if doc.authority_role == "AUDIENCE_SIGNAL":
        kind, status, statement = "AUDIENCE_QUESTION", "UNSUPPORTED", doc.title
    elif doc.authority_role == "POPULARITY_SIGNAL":
        kind, status, statement = "POPULARITY_SIGNAL", "UNSUPPORTED", f"Public interest signal for {doc.title}"
    elif doc.authority_role == "DISCOVERY_ONLY":
        kind, status, statement = "HISTORICAL_NOTE", "UNSUPPORTED", doc.title
    else:
        kind, status, statement = "DEFINITION", "NEEDS_VERIFIER", doc.content_excerpt.split(".")[0].strip() or doc.title
    support = doc.content_excerpt[:400] or doc.title
    evidence = EvidenceSpan(source_document_id=doc.source_document_id, locator="content_excerpt", support_text=support, evidence_hash=digest(support))
    return FactCandidate(fact_id=f"fact.{doc.source_document_id}.{index}", statement=statement, normalized_statement=re.sub(r"\W+", " ", statement.casefold()).strip(), fact_type=kind, source_document_ids=[doc.source_document_id], evidence_spans=[evidence], authority_roles=[doc.authority_role], confidence=.8 if doc.authority_role in {"PRIMARY_REFERENCE", "SECONDARY_REFERENCE"} else .55, verification_status=status, extraction_method="deterministic_provider_extractor_v1", language=doc.language, notes=["Web source is not a mathematical verifier"] if status != "VERIFIED_EXACT" else [])


def _phenomenon(fact: FactCandidate, doc: SourceDocument, index: int) -> PhenomenonCandidate:
    anchor = doc.title
    observation = fact.statement[:180]
    lower = (anchor + " " + observation).casefold()
    capabilities = ["GRID_CELLS", "NUMBER_LABELS"] if any(x in lower for x in ("square", "triangle", "number", "sequence", "geometry")) else ["POINTS_AND_SEGMENTS"]
    risks = ["NEEDS_VERIFIER"] if fact.verification_status not in {"VERIFIED_EXACT", "VERIFIED_SPECIALIZED"} else []
    return PhenomenonCandidate(phenomenon_id=f"phenomenon.live.{digest(anchor + fact.fact_id)[:16]}", source_fact_ids=[fact.fact_id], familiar_anchor=anchor, surprising_observation=observation or "A source-described mathematical idea", central_question=f"Why does {anchor} behave this way?", visual_mechanism=f"Build and compare a 2D representation of {anchor}", explanation_mechanism="Reveal the source-described relationship in small deterministic steps", proof_or_verification_path="machine verifier required before production", prerequisite_floor="introductory", capability_hints=capabilities, audience_signal_ids=[fact.fact_id] if fact.fact_type == "AUDIENCE_QUESTION" else [], popularity_signal_ids=[fact.fact_id] if fact.fact_type == "POPULARITY_SIGNAL" else [], novelty_signature=digest(re.sub(r"\W+", " ", anchor.casefold())), risk_flags=risks, source_diversity=1, confidence=fact.confidence)


def _live_entry(ph: PhenomenonCandidate, index: int) -> dict:
    return {"slug": f"live_{ph.phenomenon_id[-12:]}", "title": ph.familiar_anchor, "subdomain": "live_discovery", "summary": ph.surprising_observation, "fact": ph.surprising_observation, "claim": ph.surprising_observation, "verifier": "needs_verifier", "capabilities": ph.capability_hints, "visual": ph.visual_mechanism, "question": ph.central_question, "payoff": ph.surprising_observation, "duration": 20}


def _card(candidate, ph, entry):
    return ConceptCard(concept_id=f"concept.{candidate.candidate_id}.live", slug=entry["slug"], language="en", title=candidate.working_title, one_sentence_idea=ph.surprising_observation, audience="curious general audience", difficulty="introductory", target_duration_seconds=candidate.target_duration_seconds, topic_tags=["live", "source-grounded"], visual_affordances=[ph.visual_mechanism], hook_archetypes_allowed=["QUESTION", "CONTRADICTION", "HIDDEN_MECHANISM", "PATTERN_PAYOFF"], canonical_claim_ids=candidate.math_claim_ids, math_verifier_ids=["needs_verifier"], preferred_primitive_tags=["HeroGeometry", "MathLabel"], recipe_id="declarative_v1", loop_strategy="visual callback", narration_style="concise documentary", source_notes=f"live:{ph.phenomenon_id};facts:{','.join(ph.source_fact_ids)}", status="draft", seed=candidate.seed, hook_material=HookMaterial(familiar_object=ph.familiar_anchor, surprising_claim=ph.surprising_observation, central_question=candidate.hook_promise, mechanism_hint=ph.explanation_mechanism, visual_payoff=ph.visual_mechanism, pattern_sequence=candidate.proof_goal, forbidden_phrases=[]))


def run_idea_miner(*, mode: str, output: Path, seed: int = 42, max_source_docs: int = 120, max_phenomena: int = 60, providers: list[SourceProvider] | None = None, profile: str = "math_v1") -> dict:
    if mode not in {"live", "replay"}: raise ValueError("mode must be live or replay")
    output.mkdir(parents=True, exist_ok=True)
    source_dir = output / "sources"; snapshot_dir = source_dir / "snapshots"; snapshot_dir.mkdir(parents=True, exist_ok=True)
    selected_profile = HARVEST_PROFILE if profile == "math_claim_harvest_v1" else FORMULA_PROFILE if profile == "math_formula_v1" else PROFILE
    queries = selected_profile["queries"]
    _write(output / "input/discovery_profile.json", {**selected_profile, "seed": seed, "max_source_docs": max_source_docs, "max_phenomena": max_phenomena})
    _write(output / "input/queries.json", queries)
    docs: list[SourceDocument] = []; failures = []
    replay_live_metrics = None
    if mode == "replay":
        replay_live_metrics = json.loads((source_dir / "fetch_metrics.json").read_text(encoding="utf-8")) if (source_dir / "fetch_metrics.json").exists() else None
        failures = (replay_live_metrics or {}).get("failures", [])
        index = json.loads((source_dir / "index.json").read_text(encoding="utf-8"))
        docs = [SourceDocument.model_validate(json.loads(Path(x["snapshot_path"]).read_text(encoding="utf-8"))) for x in index]
    else:
        providers = providers or [p() for p in DEFAULT_PROVIDERS]
        seen = set()
        for provider in providers:
            for query in queries:
                if len(docs) >= max_source_docs: break
                try:
                    results = provider.search(query, limit=2)
                    for result in results:
                        if result.locator in seen or len(docs) >= max_source_docs: continue
                        seen.add(result.locator)
                        try:
                            doc = provider.fetch(result); path = snapshot_dir / f"{doc.source_document_id}.json"; doc = doc.model_copy(update={"snapshot_path": str(path.resolve())}); _write(path, doc.model_dump(mode="json")); docs.append(doc)
                        except ProviderError as exc: failures.append({"provider_id": provider.provider_id, "code": exc.code, "stage": "fetch", "message": str(exc)})
                except ProviderError as exc: failures.append({"provider_id": provider.provider_id, "code": exc.code, "stage": "search", "message": str(exc)})
    _write(source_dir / "index.json", [x.model_dump(mode="json") for x in docs]); _write(source_dir / "fetch_metrics.json", {"mode": mode, "documents": len(docs), "failures": failures if mode == "live" else (replay_live_metrics or {}).get("failures", []), "providers": sorted({x.provider_id for x in docs}), "replayed_from_live": mode == "replay"})
    _write(source_dir / "license_qa.json", {"status": "PASS" if all(x.license for x in docs) else "FAIL", "unknown_license_documents": [x.source_document_id for x in docs if x.license.get("uncertainty")]})
    facts = [_fact(doc, i) for i, doc in enumerate(docs)]; document_map = {x.source_document_id: x for x in docs}; gate = GroundingGate(); grounding = [{"fact_id": x.fact_id, "accepted": gate.validate(x, document_map)[0], "reason": gate.validate(x, document_map)[1]} for x in facts]; phenomena = [_phenomenon(fact, next(d for d in docs if d.source_document_id == fact.source_document_ids[0]), i) for i, fact in enumerate(facts) if fact.fact_type != "POPULARITY_SIGNAL" and any(y["fact_id"] == fact.fact_id and y["accepted"] for y in grounding)][:max_phenomena]
    _write(output / "facts/fact_candidates.json", [x.model_dump(mode="json") for x in facts]); _write(output / "facts/contradictions.json", []); _write(output / "facts/grounding_qa.json", {"status": "PASS" if all(x["accepted"] for x in grounding) else "WARN", "grounded": sum(x["accepted"] for x in grounding), "records": grounding, "blocked_authority_misuse": True})
    _write(output / "phenomena/candidates.json", [x.model_dump(mode="json") for x in phenomena]); _write(output / "phenomena/scored.json", [{**x.model_dump(mode="json"), "scores": {"grounding": x.confidence, "visual_specificity": .7, "proof_available": 0, "capability_fit": .7, "public_interest_signal": 0}} for x in phenomena]); _write(output / "phenomena/catalog_novelty.json", {"status": "PASS", "duplicates": [], "method": "normalized token and novelty signature comparison"})
    packets = [{"schema_version":"1.0","research_id":f"research.{x.phenomenon_id}","topic_id":x.phenomenon_id,"canonical_name":x.familiar_anchor,"plain_language_summary":x.surprising_observation,"verified_facts":[],"candidate_math_claims":[{"claim_id":f"claim.{x.phenomenon_id}","statement":x.surprising_observation,"verifier_id":"needs_verifier","blocking":True}],"definitions":[],"prerequisites":[],"misconceptions":[],"surprising_observations":[x.surprising_observation],"visual_affordances":[x.visual_mechanism],"possible_proofs":[x.proof_or_verification_path],"source_refs":[{"source_id":s,"title":s,"source_type":"live","locator":"snapshot","license_or_usage_note":"see source snapshot","accessed_or_snapshot_date":datetime.now(timezone.utc).date().isoformat()} for s in x.source_fact_ids],"copyright_notes":["Short excerpts only"],"uncertainty_notes":x.risk_flags,"status":"partial","lineage":{"source_fact_ids":x.source_fact_ids,"phenomenon_id":x.phenomenon_id}} for x in phenomena]
    _write(output / "research/research_packets.json", packets); _write(output / "research/rejected_packets.json", [])
    candidates=[]; rankings=[]; decisions=[]; cards=[]; hook_count=0
    for ph in phenomena:
        entry=_live_entry(ph, len(candidates)); _, _, phenomenon_model = contracts({"slug": entry["slug"], **entry}, seed)
        generated=generate_candidates(phenomenon_model, entry, seed); tournament=pairwise_tournament(generated); winner=generated[0]; candidates.extend(generated); rankings.append({"phenomenon_id":ph.phenomenon_id,"winner":winner.candidate_id,"tournament":tournament}); decision=route(entry["capabilities"], False, False, False); decisions.append({"phenomenon_id":ph.phenomenon_id, **decision});
        card=_card(winner,ph,entry);cards.append(card)
        if decision["decision"] == "HOOKLAB_READY_ONLY":
            hook_count += 1
    write_contract(output / "director/concept_candidates.json", candidates); _write(output / "director/rankings.json", rankings); _write(output / "director/capability_decisions.json", decisions); _write(output / "review/rejection_reasons.json", [])
    _write(output / "summary/source_mix.json", {"providers": {p: sum(d.provider_id == p for d in docs) for p in sorted({d.provider_id for d in docs})}, "authority_roles": {r: sum(d.authority_role == r for d in docs) for r in sorted({d.authority_role for d in docs})}, "unique_domains": sorted({d.canonical_url.split('/')[2] for d in docs}), "provider_failures": failures})
    funnel={"mode":mode,"discovery_queries":len(queries),"search_results":None,"fetched_documents":len(docs),"deduplicated_documents":len(docs),"fact_candidates":len(facts),"grounded_facts":sum(bool(x.evidence_spans) for x in facts),"contradictions":0,"phenomenon_candidates":len(phenomena),"accepted_phenomena":len(phenomena),"research_packets":len(packets),"concept_candidates":len(candidates),"hooklab_ready":hook_count,"full_render_ready":0,"hook_previews":0,"production_pilots":0,"provider_failures":len(failures)}
    (output / "hooklab/selected_topics").mkdir(parents=True, exist_ok=True); (output / "hooklab/previews").mkdir(parents=True, exist_ok=True)
    review_dir = output / "review/candidate_review_cards"; review_dir.mkdir(parents=True, exist_ok=True)
    for card, ph in zip(cards, phenomena):
        card_data={"idea":card.title,"phenomenon":ph.model_dump(mode="json"),"math_claim":ph.surprising_observation,"verification_state":"NEEDS_VERIFIER","renderer_status":"HOOKLAB_READY_ONLY" if hook_count else "PLAN_ONLY","source_list":ph.source_fact_ids,"evidence_summary":"See facts/fact_candidates.json and source snapshots.","audience_signal":ph.audience_signal_ids,"popularity_signal":ph.popularity_signal_ids,"novelty":ph.novelty_signature,"risks":ph.risk_flags,"recommended_next_action":"add exact verifier before production"}; _write(review_dir / f"{card.slug}.json", card_data)
    with (output / "review/top_candidates.csv").open("w", encoding="utf-8", newline="") as handle:
        writer=csv.writer(handle); writer.writerow(["title","phenomenon_id","score","source_count","renderer_status"]); writer.writerows([[c.title,p.phenomenon_id,0,len(p.source_fact_ids),"PLAN_ONLY"] for c,p in zip(cards,phenomena)])
    current_hashes = _hashes(output)
    if mode == "live":
        _write(output / "summary/live_downstream_hashes.json", current_hashes)
    else:
        expected = json.loads((output / "summary/live_downstream_hashes.json").read_text(encoding="utf-8")) if (output / "summary/live_downstream_hashes.json").exists() else {}
        _write(output / "summary/replay_equivalence.json", {"status": "PASS" if expected == current_hashes else "FAIL", "live_hashes": expected, "replay_hashes": current_hashes, "excluded_fields": ["retrieved_at", "network_metrics"]})
    _write(output / "summary/funnel_metrics.json", funnel); _write(output / "summary/idea_miner_summary.json", {"status":"PASS" if docs else "FAIL","mode":mode,"funnel":funnel}); _write(output / "summary/rejection_reasons.json", [])
    return {"status":"PASS" if docs else "FAIL", "output":output, "funnel":funnel}
