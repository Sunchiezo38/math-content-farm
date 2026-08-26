import json
from pathlib import Path

from app.content.catalog import get_concept
from app.content.schemas import ConceptCard
from app.hooks.generator import generate_hooks, selected_hook
from app.hooks.scoring import engineering_score


def test_generator_source_is_topic_agnostic():
    source=Path("app/hooks/generator.py").read_text(encoding="utf-8").casefold()
    for word in ("odd","square","reuleaux","circle","нечёт","квадрат","геометрическ"):
        assert word not in source


def test_hook_material_roundtrip_and_generation():
    concept=get_concept("sum_odd_numbers_square")
    assert ConceptCard.model_validate_json(concept.model_dump_json())==concept
    assert generate_hooks(concept,42)==generate_hooks(concept,42)


def test_scoring_and_auto_selection_are_deterministic():
    concept=get_concept("sum_odd_numbers_square");hooks=generate_hooks(concept,42)
    assert engineering_score(hooks[0].heuristic_scores)==hooks[0].heuristic_scores["engineering_score"]
    assert selected_hook(hooks)==selected_hook(list(reversed(hooks)))


def test_explicit_override_rejection_and_tie_break():
    hooks=generate_hooks(get_concept("sum_odd_numbers_square"),42)
    assert selected_hook(hooks,hooks[-1].hook_id)==hooks[-1]
    top=selected_hook(hooks);rejected=[h.model_copy(update={"rejection_reasons":["hard rule"]}) if h.hook_id==top.hook_id else h for h in hooks]
    assert selected_hook(rejected).hook_id!=top.hook_id
    tied=[h.model_copy(update={"heuristic_scores":{**h.heuristic_scores,"engineering_score":1.0}}) for h in hooks[:2]]
    assert selected_hook(tied).hook_id==min(h.hook_id for h in tied)


def test_rendered_hook_metrics_are_materially_distinct():
    path=Path("jobs/hooklab-v11-checkpoint/hook_previews/hook_preview_difference_metrics.json")
    if path.exists():
        data=json.loads(path.read_text(encoding="utf-8"));assert data["all_distinct"] and sum(p["mean_absolute_difference"]>1 for p in data["pairs"])>=3
