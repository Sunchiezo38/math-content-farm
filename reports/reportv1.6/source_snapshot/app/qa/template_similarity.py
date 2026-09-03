from itertools import combinations

def structural_signature(board,creative=None):
    return {"beats":len(board.beats),"actions":[a.action_type for b in board.beats for a in b.actions if not a.params.get("pacing_guard")],"camera":[a.action_type for b in board.beats for a in b.actions if a.action_type.startswith("CAMERA_")],"timing":[round(b.end_seconds-b.start_seconds,1) for b in board.beats],"labels":[round(a.start_offset,1) for b in board.beats for a in b.actions if board.entities and next((e.primitive_type for e in board.entities if e.entity_id==a.entity_id),"") in {"TEXT","MATH_TEXT"}]}
def sequence_similarity(a,b):
    if not a and not b:return 1.0
    length=max(len(a),len(b));return sum(x==y for x,y in zip(a,b))/length
def compare_signatures(name_a,a,name_b,b):
    scores={"action_sequence":sequence_similarity(a["actions"],b["actions"]),"camera_sequence":sequence_similarity(a["camera"],b["camera"]),"beat_timing":sequence_similarity(a["timing"],b["timing"]),"label_timing":sequence_similarity(a["labels"],b["labels"])};return {"a":name_a,"b":name_b,"scores":scores,"near_clone":scores["action_sequence"]>.85 and scores["camera_sequence"]>.85 and scores["beat_timing"]>.85}
def cross_concept_template_qa(signatures):
    pairs=[compare_signatures(a,signatures[a],b,signatures[b]) for a,b in combinations(signatures,2)];return {"status":"PASS" if not any(x["near_clone"] for x in pairs) else "FAIL","signatures":signatures,"pairs":pairs}
