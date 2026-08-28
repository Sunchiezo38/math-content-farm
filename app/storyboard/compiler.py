from app.content.schemas import StoryboardIR

SUPPORTED_ACTIONS = {"create", "fade_in", "fade_out", "move", "rotate", "scale", "set_value", "highlight", "trace", "reveal", "transform", "pulse", "recolor", "assemble", "decompose", "CAMERA_FOCUS", "CAMERA_ZOOM_IN", "CAMERA_ZOOM_OUT", "CAMERA_PAN", "CAMERA_RESET"}
SUPPORTED_PRIMITIVES = {"SafeAreaFrame", "HeroGeometry", "FixedGuides", "PointMarker", "SegmentMeasure", "MathLabel", "ProofHighlight"}
DECLARATIVE_PRIMITIVES = {"GRID", "RECTANGLE", "PARTITIONED_RECTANGLE", "CELL_GROUP", "BAR", "POINT", "SEGMENT", "POLYLINE", "MATH_LABEL", "TEXT_LABEL", "HIGHLIGHT_REGION", "GUIDE_LINE", "BRACE_OR_MEASURE", "GROUP"}
DECLARATIVE_PRIMITIVES |= {"RECT","SQUARE","CELL","TEXT","MATH_TEXT","GUIDE"}

def validate_vocabulary(board: StoryboardIR) -> None:
    entity_ids = {e.entity_id for e in board.entities}
    for entity in board.entities:
        if entity.primitive_type not in SUPPORTED_PRIMITIVES | DECLARATIVE_PRIMITIVES:
            raise ValueError(f"unsupported primitive: {entity.primitive_type}")
    for beat in board.beats:
        for action in beat.actions:
            if action.action_type not in SUPPORTED_ACTIONS:
                raise ValueError(f"unsupported action: {action.action_type}")
            if action.entity_id not in entity_ids:
                raise ValueError(f"unknown entity: {action.entity_id}")
