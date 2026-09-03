from app.content.schemas import ConceptCard, HookCandidate, ScriptBeat, ScriptPlan


def plan_script(concept: ConceptCard, hook: HookCandidate) -> ScriptPlan:
    beats = [
        ScriptBeat(beat_id="00_hook", role="hook", narration_text="Почему квадрат можно собрать из нечётных слоёв?", math_claim_ids=[], visual_intents=["open on complete layered square and decompose"], target_min_seconds=2.5, target_max_seconds=4.0, emphasis_words=["квадрат", "нечётных слоёв"]),
        ScriptBeat(beat_id="01_setup", role="setup", narration_text="Добавим к единице три клетки: два на два.", math_claim_ids=["odd_layer_difference"], visual_intents=["reveal three-cell L-layer"], target_min_seconds=2.2, target_max_seconds=4.0, emphasis_words=["три", "два на два"]),
        ScriptBeat(beat_id="02_mechanism", role="mechanism", narration_text="Следующий слой требует пять клеток. Потом семь.", math_claim_ids=["odd_layer_difference"], visual_intents=["reveal five and seven cell layers"], target_min_seconds=2.0, target_max_seconds=3.8, emphasis_words=["пять", "семь"]),
        ScriptBeat(beat_id="03_proof", role="proof", narration_text="У нового слоя два плеча одинаковой длины, а общий угол считаем только один раз.", math_claim_ids=["odd_layer_difference"], visual_intents=["highlight two legs and shared corner before formula"], target_min_seconds=3.2, target_max_seconds=5.0, emphasis_words=["два плеча", "один раз"]),
        ScriptBeat(beat_id="04_payoff", role="payoff", narration_text="Каждый нечётный слой достраивает следующий идеальный квадрат.", math_claim_ids=["odd_sum_identity"], visual_intents=["zoom out and morph completed square into identity"], target_min_seconds=3.0, target_max_seconds=4.8, emphasis_words=["достраивает", "идеальный квадрат"], optional_pause_after_seconds=.22),
    ]
    return ScriptPlan(script_id=f"script.{concept.slug}.{hook.hook_id.split('.')[-1]}.v1", concept_id=concept.concept_id,
                      hook_id=hook.hook_id, language="ru", target_duration_seconds=concept.target_duration_seconds,
                      narration_style=concept.narration_style, beats=beats)
