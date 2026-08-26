from app.content.schemas import ConceptCard, HookMaterial, MathClaim


CONCEPT = ConceptCard(
    concept_id="concept.sum_odd_numbers_square.v1", slug="sum_odd_numbers_square", language="ru",
    title="Нечётные числа собирают квадрат", one_sentence_idea="Последовательные нечётные слои достраивают квадрат n на n.",
    audience="curious general audience", difficulty="introductory", target_duration_seconds=17.0,
    topic_tags=["identity", "visual-proof", "number-pattern"], visual_affordances=["grid", "L-layers", "counting"],
    hook_archetypes_allowed=["CONTRADICTION", "IMPOSSIBLE_MOTION", "QUESTION", "HIDDEN_MECHANISM", "PATTERN_PAYOFF"],
    canonical_claim_ids=["odd_sum_identity", "odd_layer_difference"], math_verifier_ids=["verify_odd_sum", "verify_odd_difference"],
    preferred_primitive_tags=["HeroGeometry", "FixedGuides", "MathLabel", "ProofHighlight"], recipe_id="odd_squares_v1",
    loop_strategy="fade equation, retain seed cell", narration_style="concise documentary Russian", source_notes="Exact elementary identity.",
    status="verified", seed=42,
    hook_material=HookMaterial(
        familiar_object="квадрат из клеток",
        surprising_claim="нечётные числа собираются в идеальный квадрат",
        central_question="Почему здесь один, три, пять и семь?",
        mechanism_hint="каждый новый слой содержит следующее нечётное число",
        visual_payoff="1 → 4 → 9 → 16",
        pattern_sequence="1, 3, 5, 7",
        forbidden_phrases=["Сегодня мы рассмотрим", "подпишись"],
    ),
)

CLAIMS = [
    MathClaim(claim_id="odd_sum_identity", concept_id=CONCEPT.concept_id, statement="sum(k=1..n, 2k-1) = n²", claim_type="identity",
              symbols={"n": "positive integer"}, assumptions=["1 <= n <= 64"], verifier_id="verify_odd_sum", severity="blocking",
              sample_count=64, expected_result="exact equality for every n", explanatory_note="Each odd layer completes the next square."),
    MathClaim(claim_id="odd_layer_difference", concept_id=CONCEPT.concept_id, statement="k²-(k-1)² = 2k-1", claim_type="identity",
              symbols={"k": "positive integer"}, assumptions=["1 <= k <= 64"], verifier_id="verify_odd_difference", severity="blocking",
              sample_count=64, expected_result="exact equality for every k", explanatory_note="The new L-layer has 2k-1 cells."),
]


def get_concept(slug: str) -> ConceptCard:
    if slug != CONCEPT.slug:
        raise KeyError(f"unknown concept: {slug}")
    return CONCEPT.model_copy(deep=True)


def get_claims(concept_id: str) -> list[MathClaim]:
    return [c.model_copy(deep=True) for c in CLAIMS if c.concept_id == concept_id]
