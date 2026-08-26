from app.content.schemas import ScriptPlan, StoryboardIR
from app.storyboard.compiler import validate_vocabulary

def run_storyboard_qa(board: StoryboardIR,script: ScriptPlan)->dict:
    validate_vocabulary(board); entity_ids={e.entity_id for e in board.entities}; script_claims={c for b in script.beats for c in b.math_claim_ids}; visual_claims={c for b in board.beats for c in b.math_claim_ids}
    checks={"valid_ranges":all(b.end_seconds>b.start_seconds for b in board.beats),"entities_resolve":all(a.entity_id in entity_ids for b in board.beats for a in b.actions),"math_claims_have_visual_evidence":script_claims<=visual_claims,"safe_area_declared":set(board.safe_area)=={"left","right","top","bottom"},"first_frame_not_empty":bool(board.beats[0].actions),"hook_motion":board.beats[0].actions[0].duration>0}
    return {"status":"PASS" if all(checks.values()) else "FAIL","checks":checks}
