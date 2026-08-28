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

GEOMETRIC_SERIES_HALF = ConceptCard(
    concept_id="concept.geometric_series_half.v1", slug="geometric_series_half", language="ru",
    title="Бесконечная сумма заполняет квадрат",
    one_sentence_idea="Каждый новый фрагмент заполняет половину остатка, поэтому зазор стремится к нулю.",
    audience="curious general audience", difficulty="introductory", target_duration_seconds=22.0,
    topic_tags=["geometric-series", "limit", "visual-proof"],
    visual_affordances=["partitioned square", "shrinking remainder", "term labels"],
    hook_archetypes_allowed=["CONTRADICTION", "IMPOSSIBLE_MOTION", "QUESTION", "HIDDEN_MECHANISM", "PATTERN_PAYOFF"],
    canonical_claim_ids=["geometric_half_partial_sum", "geometric_half_remainder", "geometric_half_limit"],
    math_verifier_ids=["verify_geometric_half_sum", "verify_geometric_half_remainder", "verify_geometric_half_limit"],
    preferred_primitive_tags=["HeroGeometry", "FixedGuides", "MathLabel", "ProofHighlight"],
    recipe_id="geometric_series_half_v1", loop_strategy="retain whole outline and reset fill",
    narration_style="concise documentary Russian", source_notes="Exact rational identities; standard limit of a geometric sequence.",
    status="verified", seed=42,
    hook_material=HookMaterial(
        familiar_object="целый квадрат",
        surprising_claim="бесконечно много частей могут заполнить ровно один квадрат",
        central_question="Как бесконечная сумма может закончиться ровно на единице?",
        mechanism_hint="каждый раз заполняется половина того, что осталось",
        visual_payoff="зазор уменьшается к нулю",
        pattern_sequence="1/2, 1/4, 1/8, 1/16",
        forbidden_phrases=["Сегодня мы рассмотрим", "подпишись"],
    ),
)

GEOMETRIC_CLAIMS = [
    MathClaim(claim_id="geometric_half_partial_sum", concept_id=GEOMETRIC_SERIES_HALF.concept_id,
              statement="sum(k=1..n, 1/2^k) = 1 - 1/2^n", claim_type="identity",
              symbols={"n":"positive integer"}, assumptions=["1 <= n <= 64"], verifier_id="verify_geometric_half_sum",
              severity="blocking", sample_count=64, expected_result="exact rational equality for every n",
              explanatory_note="The finite partial sum has exact remainder 2^-n."),
    MathClaim(claim_id="geometric_half_remainder", concept_id=GEOMETRIC_SERIES_HALF.concept_id,
              statement="remaining_area(n) = 1/2^n", claim_type="identity",
              symbols={"n":"positive integer"}, assumptions=["1 <= n <= 64"], verifier_id="verify_geometric_half_remainder",
              severity="blocking", sample_count=64, expected_result="exact rational equality for every n",
              explanatory_note="Every step halves the preceding unfilled region."),
    MathClaim(claim_id="geometric_half_limit", concept_id=GEOMETRIC_SERIES_HALF.concept_id,
              statement="lim(n->infinity, 1/2^n) = 0", claim_type="limit",
              symbols={"n":"positive integer"}, assumptions=["n tends to infinity"], verifier_id="verify_geometric_half_limit",
              severity="warning", sample_count=16, expected_result="positive monotone sequence with standard geometric limit zero",
              explanatory_note="Finite samples are sanity evidence only; the conclusion uses the standard theorem that q^n tends to zero for |q|<1."),
]


def get_concept(slug: str) -> ConceptCard:
    concepts={CONCEPT.slug:CONCEPT, GEOMETRIC_SERIES_HALF.slug:GEOMETRIC_SERIES_HALF}
    if slug not in concepts:
        from app.content.benchmark import benchmark_concept
        found=benchmark_concept(slug)
        if found:return found
        raise KeyError(f"unknown concept: {slug}")
    return concepts[slug].model_copy(deep=True)


def get_claims(concept_id: str) -> list[MathClaim]:
    found=[c.model_copy(deep=True) for c in CLAIMS + GEOMETRIC_CLAIMS if c.concept_id == concept_id]
    if found:return found
    from app.content.benchmark import benchmark_claims
    return benchmark_claims(concept_id)
