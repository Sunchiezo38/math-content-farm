from app.content.schemas import Action, Entity, ScriptPlan, StoryboardBeat, StoryboardIR
from app.storyboard.timing import ChunkTiming

SUPPORTED_ACTIONS = {"create", "fade_in", "fade_out", "move", "rotate", "scale", "set_value", "highlight", "trace", "reveal", "transform", "pulse"}
SUPPORTED_PRIMITIVES = {"SafeAreaFrame", "HeroGeometry", "FixedGuides", "PointMarker", "SegmentMeasure", "AngleOrArcMarker", "TracePath", "MathLabel", "ProofHighlight"}

def validate_vocabulary(board: StoryboardIR) -> None:
    entity_ids = {e.entity_id for e in board.entities}
    for entity in board.entities:
        if entity.primitive_type not in SUPPORTED_PRIMITIVES:
            raise ValueError(f"unsupported primitive: {entity.primitive_type}")
    for beat in board.beats:
        for action in beat.actions:
            if action.action_type not in SUPPORTED_ACTIONS:
                raise ValueError(f"unsupported action: {action.action_type}")
            if action.entity_id not in entity_ids:
                raise ValueError(f"unknown entity: {action.entity_id}")

def compile_storyboard(script: ScriptPlan, timings: list[ChunkTiming], *, width=1080, height=1920, fps=60) -> StoryboardIR:
    entities = [
        Entity(entity_id="square_grid", primitive_type="HeroGeometry", initial_properties={"max_stage": 4, "safe_bbox": [-0.78, -0.48, .78, .48]}, layer="geometry", semantic_role="primary proof object"),
        Entity(entity_id="grid_guides", primitive_type="FixedGuides", initial_properties={}, layer="guides", semantic_role="cell boundaries"),
        Entity(entity_id="equation", primitive_type="MathLabel", initial_properties={"safe_bbox": [-.9, -.78, .9, -.55]}, layer="labels", semantic_role="displayed equality"),
        Entity(entity_id="active_layer", primitive_type="ProofHighlight", initial_properties={}, layer="proof", semantic_role="new odd layer"),
    ]
    stages = [1, 2, 3, 4, 4]
    beats = []
    for plan, timing, stage in zip(script.beats, timings, stages):
        actions = [Action(action_type="reveal" if stage > 1 else "create", entity_id="square_grid", start_offset=0, duration=min(.65, timing.duration*.4), params={"stage": stage}),
                   Action(action_type="highlight", entity_id="active_layer", start_offset=min(.55, timing.duration*.25), duration=min(.65, timing.duration*.35), params={"stage": stage})]
        beats.append(StoryboardBeat(beat_id=plan.beat_id, start_seconds=timing.start, end_seconds=timing.end + timing.gap_after,
                                    narration_chunk_id=timing.chunk_id, actions=actions, overlays=[{"stage": stage, "equality": f"1 + 3 + 5 + 7 = 4²" if stage == 4 else f"Σ нечётных = {stage}²"}], math_claim_ids=plan.math_claim_ids))
    board = StoryboardIR(storyboard_id=f"storyboard.{script.script_id}.v1", concept_id=script.concept_id, hook_id=script.hook_id, script_id=script.script_id,
                         recipe_id="odd_squares_v1", width=width, height=height, fps=fps, background="#07090D",
                         safe_area={"left": .07, "right": .93, "top": .08, "bottom": .90}, entities=entities, beats=beats,
                         audio_plan={"lead_seconds": .15, "chunks": [t.__dict__ for t in timings]}, loop_plan={"strategy": "fade equation, retain seed cell", "tail_seconds": .35})
    validate_vocabulary(board)
    return board
