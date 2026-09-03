from pathlib import Path

from app.content.schemas import Action, Entity, ScriptBeat, ScriptPlan, StoryboardBeat, StoryboardIR
from app.manim_engine.recipes.registry import register
from app.storyboard.compiler import validate_vocabulary


@register("geometric_series_half_v1")
class GeometricSeriesHalfRecipe:
    recipe_id="geometric_series_half_v1"

    def scene_file(self): return Path(__file__).resolve().parents[1]/"scenes"/"geometric_series_half.py"
    def scene_name(self): return "GeometricSeriesHalfShort"
    def hook_scene_file(self): return Path(__file__).resolve().parents[1]/"scenes"/"geometric_series_half_hook.py"
    def hook_scene_name(self): return "GeometricSeriesHalfHook"
    def hook_visual_spec(self,hook): return {"archetype":hook.archetype,"mode":hook.opening_visual_action,"mechanism":"halve_remainder"}

    def plan_creative_direction(self,concept,hook,script):
        from app.manim_engine.recipes.creative_plans import geometric_plan
        return geometric_plan(concept,hook,script)

    def plan_script(self,concept,hook):
        beats=[
            ScriptBeat(beat_id="00_hook",role="hook",narration_text="Если каждый раз забирать половину остатка — останется ли пустое место?",math_claim_ids=[],visual_intents=["half fills before question completes"],target_min_seconds=3.0,target_max_seconds=4.6,emphasis_words=["половину остатка","пустое место"]),
            ScriptBeat(beat_id="01_setup",role="setup",narration_text="После первой половины берём половину нового зазора.",math_claim_ids=["geometric_half_remainder"],visual_intents=["quarter appears inside remainder"],target_min_seconds=2.8,target_max_seconds=4.2,emphasis_words=["нового зазора"]),
            ScriptBeat(beat_id="02_mechanism",role="mechanism",narration_text="И снова: зазор делится пополам, всё быстрее и мельче.",math_claim_ids=["geometric_half_remainder"],visual_intents=["accelerating pieces then semantic zoom"],target_min_seconds=3.2,target_max_seconds=4.8,emphasis_words=["пополам","мельче"]),
            ScriptBeat(beat_id="03_proof",role="proof",narration_text="Внутри любого остатка повторяется тот же шаг. Поэтому он каждый раз уменьшается вдвое.",math_claim_ids=["geometric_half_partial_sum","geometric_half_remainder","geometric_half_limit"],visual_intents=["recursive halving before remainder formula"],target_min_seconds=4.0,target_max_seconds=5.8,emphasis_words=["тот же шаг","вдвое"]),
            ScriptBeat(beat_id="04_payoff",role="payoff",narration_text="Зазор стремится к нулю, а все части собираются в целое.",math_claim_ids=["geometric_half_partial_sum","geometric_half_limit"],visual_intents=["merge pieces then silent formula payoff"],target_min_seconds=3.2,target_max_seconds=4.8,emphasis_words=["к нулю","в целое"],optional_pause_after_seconds=.25),
        ]
        return ScriptPlan(script_id=f"script.{concept.slug}.{hook.hook_id.split('.')[-1]}.v1",concept_id=concept.concept_id,hook_id=hook.hook_id,language="ru",target_duration_seconds=concept.target_duration_seconds,narration_style=concept.narration_style,beats=beats)

    def build_storyboard(self,concept,hook,script,timings,render_profile,creative=None):
        entities=[
            Entity(entity_id="whole_region",primitive_type="HeroGeometry",initial_properties={"safe_bbox":[-.62,-.48,.62,.48],"semantic_bbox":[.21,.25,.79,.68],"width_fraction":.58},layer="geometry",semantic_role="one whole"),
            *[Entity(entity_id=f"filled_{name}",primitive_type="HeroGeometry",initial_properties={"fraction":fraction},layer="geometry",semantic_role=f"term {label}") for name,fraction,label in (("half","1/2","1/2"),("quarter","1/4","1/4"),("eighth","1/8","1/8"),("sixteenth","1/16","1/16"))],
            Entity(entity_id="remaining_region",primitive_type="ProofHighlight",initial_properties={"fraction":"1/16"},layer="proof",semantic_role="shrinking unfilled remainder"),
            Entity(entity_id="term_label",primitive_type="MathLabel",initial_properties={"semantic_bbox":[.23,.35,.77,.60]},layer="labels",semantic_role="labels adjacent to terms"),
            Entity(entity_id="partial_sum_label",primitive_type="MathLabel",initial_properties={"semantic_bbox":[.12,.75,.88,.82]},layer="labels",semantic_role="exact partial sum and remainder"),
            Entity(entity_id="final_equation",primitive_type="MathLabel",initial_properties={"safe_bbox":[-.9,-.82,.9,-.62],"semantic_bbox":[.07,.76,.93,.85]},layer="labels",semantic_role="payoff identity"),
            Entity(entity_id="hook_title",primitive_type="MathLabel",initial_properties={"semantic_bbox":[.08,.08,.92,.14]},layer="labels",semantic_role="temporary hook text"),
        ]
        plans=[
            [("create","whole_region",{}),("reveal","filled_half",{"fraction":"1/2"}),("fade_in","hook_title",{})],
            [("fade_out","hook_title",{}),("highlight","whole_region",{}),("set_value","term_label",{"text":"1/2"})],
            [("reveal","filled_quarter",{"fraction":"1/4"}),("reveal","filled_eighth",{"fraction":"1/8"}),("reveal","filled_sixteenth",{"fraction":"1/16"}),("set_value","term_label",{"text":"1/2, 1/4, 1/8, 1/16"})],
            [("transform","remaining_region",{"formula":"r_n = 1/2^n"}),("set_value","partial_sum_label",{"text":"S_n = 1 - 1/2^n"}),("pulse","remaining_region",{})],
            [("fade_out","partial_sum_label",{}),("fade_in","final_equation",{"text":"1/2 + 1/4 + 1/8 + ... = 1"}),("highlight","whole_region",{})],
        ]
        beats=[]
        for timing,plan in zip(timings,plans):
            available=max(.12,timing.duration*.7);duration=min(.55,available/max(1,len(plan)))
            actions=[Action(action_type=a,entity_id=e,start_offset=min(i*duration,timing.duration*.65),duration=duration,params=p) for i,(a,e,p) in enumerate(plan)]
            cb=next((x for x in creative.beats if x.beat_id==timing.chunk_id),None) if creative else None
            if cb:
                from app.creative.director import compile_creative_actions
                actions.extend(compile_creative_actions(cb,timing))
            beats.append(StoryboardBeat(beat_id=timing.chunk_id,start_seconds=timing.start,end_seconds=timing.end+timing.gap_after,narration_chunk_id=timing.chunk_id,actions=actions,overlays=[{"remainder_formula":"r_n = 2^-n","hero_width_fraction":.58,"creative_strategy":cb.visual_strategy if cb else None,"creative_events":[e.event_id for e in cb.visual_events] if cb else []}],math_claim_ids=next(x.math_claim_ids for x in script.beats if x.beat_id==timing.chunk_id)))
        board=StoryboardIR(storyboard_id=f"storyboard.{script.script_id}.v1",concept_id=concept.concept_id,hook_id=hook.hook_id,script_id=script.script_id,recipe_id=self.recipe_id,width=render_profile["width"],height=render_profile["height"],fps=render_profile["fps"],background="#07090D",safe_area={"left":.07,"right":.93,"top":.08,"bottom":.90},entities=entities,beats=beats,audio_plan={"lead_seconds":.15,"chunks":[t.__dict__ for t in timings]},loop_plan={"strategy":concept.loop_strategy,"tail_seconds":.35})
        validate_vocabulary(board);return board

    def run_math_visual_qa(self,board,run_context):
        ids={e.entity_id for e in board.entities};actions=[a for b in board.beats for a in b.actions]
        checks={"hero_region_large":next(e for e in board.entities if e.entity_id=="whole_region").initial_properties["width_fraction"]>=.45,
                "four_distinct_pieces":all(f"filled_{x}" in ids for x in ("half","quarter","eighth","sixteenth")),
                "remainder_visible":any(a.entity_id=="remaining_region" for a in actions),
                "hook_title_removed":any(a.entity_id=="hook_title" and a.action_type=="fade_out" for a in actions),
                "clean_payoff":any(a.entity_id=="final_equation" and a.action_type=="fade_in" for a in actions)}
        return {"recipe_id":self.recipe_id,"status":"PASS" if all(checks.values()) else "FAIL","checks":checks}

    @staticmethod
    def stage_state(n):
        if n<1: raise ValueError("stage must be positive")
        from fractions import Fraction
        return {"stage":n,"partial_sum":Fraction(1)-Fraction(1,2**n),"remaining_area":Fraction(1,2**n)}
