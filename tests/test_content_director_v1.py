import ast
import json
from pathlib import Path

import pytest

from app.content.benchmark import benchmark_claims, benchmark_concept
from app.director.capabilities import IDS, REGISTRY, route
from app.director.contracts import ConceptCandidate, PhenomenonCard, ResearchPacket, TopicSeed
from app.director.engine import (
    STORIES,
    WEIGHTS,
    contracts,
    creative_plan_from_data,
    generate_candidates,
    load_entries,
    plan_script_from_data,
    rank_candidates,
)
from app.director.topic_lab import diversity
from app.hooks.generator import generate_hooks, selected_hook
from app.manim_engine.recipes import get_recipe
from app.math.registry import verify_claims


ENTRIES = load_entries()


def test_benchmark_has_exactly_ten_topics_and_thirty_candidates():
    assert len(ENTRIES) == 10
    assert sum(len(generate_candidates(contracts(e)[2], e)) for e in ENTRIES) == 30


@pytest.mark.parametrize("model,index", [(TopicSeed, 0), (ResearchPacket, 1), (PhenomenonCard, 2)])
def test_director_contract_round_trip(model, index):
    value = contracts(ENTRIES[0])[index]
    assert model.model_validate_json(value.canonical_json()) == value


def test_candidate_contract_round_trip():
    value = generate_candidates(contracts(ENTRIES[0])[2], ENTRIES[0])[0]
    assert ConceptCandidate.model_validate_json(value.canonical_json()) == value


def test_scoring_weights_are_controlled_and_sum_to_100():
    assert set(WEIGHTS) == set(generate_candidates(contracts(ENTRIES[0])[2], ENTRIES[0])[0].scores) - {"total"}
    assert sum(WEIGHTS.values()) == 100
    assert len(STORIES) == 10


def test_generation_and_ranking_are_deterministic():
    entry = ENTRIES[1]
    phenomenon = contracts(entry, 73)[2]
    a = generate_candidates(phenomenon, entry, 73)
    b = generate_candidates(phenomenon, entry, 73)
    assert [x.canonical_hash() for x in a] == [x.canonical_hash() for x in b]
    assert [x.candidate_id for x in rank_candidates(a)] == [x.candidate_id for x in rank_candidates(b)]
    assert len({x.story_archetype for x in a}) == 3


def test_capability_registry_and_routes_are_explicit():
    assert len(IDS) == len(REGISTRY) == 14
    assert route(["GRID_CELLS"], True)["decision"] == "FULL_RENDER_READY"
    assert route(["POINTS_AND_SEGMENTS"], True)["decision"] == "HOOKLAB_READY_ONLY"
    assert route(["NOT_A_CAPABILITY"], True)["decision"] == "PLAN_ONLY"
    assert route(["GRID_CELLS"], False)["decision"] == "PLAN_ONLY"


@pytest.mark.parametrize("slug", ["triangular_numbers_pairing", "powers_of_two_sum", "odd_squares_declarative"])
def test_declarative_topics_use_one_generic_recipe(slug):
    concept = benchmark_concept(slug)
    recipe = get_recipe(concept.recipe_id)
    assert concept.recipe_id == "declarative_v1"
    assert recipe.scene_name() == "GenericMathScene"
    assert "lineage:topic." in concept.source_notes


@pytest.mark.parametrize("slug", ["triangular_numbers_pairing", "powers_of_two_sum", "odd_squares_declarative"])
def test_declarative_scripts_and_plans_come_from_structured_data(slug):
    entry = next(e for e in ENTRIES if e["slug"] == slug)
    phenomenon = contracts(entry)[2]
    candidate = rank_candidates(generate_candidates(phenomenon, entry))[0]
    concept = benchmark_concept(slug)
    hook = selected_hook(generate_hooks(concept, 42))
    script = plan_script_from_data(concept, hook, entry)
    plan = creative_plan_from_data(concept, hook, script, entry)
    assert len(script.beats) == len(plan.beats) == 5
    assert candidate.math_claim_ids == [f"claim.{slug}.core"]


@pytest.mark.parametrize("slug", ["triangular_numbers_pairing", "powers_of_two_sum", "odd_squares_declarative"])
def test_exact_benchmark_verifiers_pass(slug):
    concept = benchmark_concept(slug)
    results = verify_claims(benchmark_claims(concept.concept_id))
    assert results and all(x["status"] == "PASS" for x in results)


def test_no_concept_specific_scene_or_arbitrary_execution():
    scene = Path("app/manim_engine/scenes/generic_math_scene.py")
    source = scene.read_text(encoding="utf-8")
    lowered = source.lower()
    assert "triangular_numbers_pairing" not in lowered
    assert "powers_of_two_sum" not in lowered
    assert not Path("app/manim_engine/scenes/triangular_numbers_pairing.py").exists()
    assert not Path("app/manim_engine/scenes/powers_of_two_sum.py").exists()
    for path in [scene, Path("app/manim_engine/recipes/declarative.py"), Path("app/director/topic_lab.py")]:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        calls = [n.func.id for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)]
        assert "eval" not in calls and "exec" not in calls
        assert "shell=True" not in path.read_text(encoding="utf-8").replace(" ", "")


def test_generic_storyboard_is_bounded_and_vocabulary_is_strict():
    recipe = get_recipe("declarative_v1")
    assert recipe.run_math_visual_qa(type("B", (), {"entities": [1, 2, 3]})(), {})["status"] == "PASS"
    source = Path("app/storyboard/compiler.py").read_text(encoding="utf-8")
    assert "unsupported primitive:" in source and "unsupported action:" in source


def test_diversity_gate_passes_for_selected_benchmark_candidates():
    selected = [rank_candidates(generate_candidates(contracts(e)[2], e))[0] for e in ENTRIES]
    result = diversity(selected)
    assert result["status"] == "PASS"
    assert all(result["checks"].values())


def test_fixture_declares_supported_funnel_modes_and_verifier_blocks():
    modes = {e["render_mode"] for e in ENTRIES}
    assert modes == {"declarative", "specialized", "hook_only", "plan_only"}
    assert all(e["verifier"] != "needs_verifier" for e in ENTRIES if e["render_mode"] == "declarative")


def test_topic_lab_output_contract_when_generated():
    root = Path("jobs/topiclab-content-director-v1")
    if not root.exists():
        pytest.skip("Topic Lab integration output is generated in the release run")
    summary = json.loads((root / "summary/topic_lab_summary.json").read_text(encoding="utf-8"))
    funnel = json.loads((root / "summary/funnel_metrics.json").read_text(encoding="utf-8"))
    assert summary["status"] == "PASS" and funnel["raw_topics"] == 10
    assert funnel["generated_candidates"] == 30
    assert (root / "director/capability_matrix.csv").exists()
    assert (root / "summary/TOPIC_LAB_HOOKS.jpg").exists()
