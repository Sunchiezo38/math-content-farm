from app.content.schemas import ConceptCard, HookCandidate, ScriptBeat, ScriptPlan


def plan_script(concept: ConceptCard, hook: HookCandidate) -> ScriptPlan:
    beats = [
        ScriptBeat(beat_id="00_hook", role="hook", narration_text="Почему нечётные числа складываются в квадрат?", math_claim_ids=[], visual_intents=["seed cell grows immediately"], target_min_seconds=2.0, target_max_seconds=3.8, emphasis_words=["нечётные", "квадрат"]),
        ScriptBeat(beat_id="01_setup", role="setup", narration_text="К единице добавь три клетки — получится два на два.", math_claim_ids=["odd_layer_difference"], visual_intents=["reveal three-cell L-layer"], target_min_seconds=2.2, target_max_seconds=4.0, emphasis_words=["три", "два на два"]),
        ScriptBeat(beat_id="02_mechanism", role="mechanism", narration_text="Следующий слой требует пять клеток. Потом семь.", math_claim_ids=["odd_layer_difference"], visual_intents=["reveal five and seven cell layers"], target_min_seconds=2.0, target_max_seconds=3.8, emphasis_words=["пять", "семь"]),
        ScriptBeat(beat_id="03_proof", role="proof", narration_text="В слое два плеча по ка клеток, но общий угол считаем один раз: ка плюс ка минус один.", math_claim_ids=["odd_layer_difference"], visual_intents=["highlight top row and right column without double-counting corner"], target_min_seconds=3.2, target_max_seconds=5.0, emphasis_words=["ка плюс ка минус один"]),
        ScriptBeat(beat_id="04_payoff", role="payoff", narration_text="Значит, сумма первых эн нечётных равна эн в квадрате.", math_claim_ids=["odd_sum_identity"], visual_intents=["show exact identity over completed square"], target_min_seconds=3.0, target_max_seconds=5.2, emphasis_words=["равна", "эн в квадрате"], optional_pause_after_seconds=.22),
    ]
    return ScriptPlan(script_id=f"script.{concept.slug}.{hook.hook_id.split('.')[-1]}.v1", concept_id=concept.concept_id,
                      hook_id=hook.hook_id, language="ru", target_duration_seconds=concept.target_duration_seconds,
                      narration_style=concept.narration_style, beats=beats)
