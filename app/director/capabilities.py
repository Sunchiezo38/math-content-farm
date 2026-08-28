from app.director.contracts import RenderCapability

IDS=["GRID_CELLS","RECT_PARTITION","STACKED_BARS","POINTS_AND_SEGMENTS","NUMBER_LABELS","EQUATION_TRANSFORM","HIGHLIGHT_REGION","MEASURE_SEGMENT","CAMERA_ZOOM","CAMERA_PAN","LAYER_ASSEMBLY","LAYER_DECOMPOSITION","SEQUENCE_ESCALATION","AREA_ACCUMULATION"]
FULL=set(IDS)-{"POINTS_AND_SEGMENTS"};PREVIEW=set(IDS)
REGISTRY={x:RenderCapability(capability_id=x,supported_primitives=["GROUP","MATH_LABEL"],supported_actions=["create","reveal","transform","highlight"],supported_visual_strategies=["ASSEMBLE","ACCUMULATE","PAYOFF_TRANSFORM"],complexity_score=3,preview_supported=x in PREVIEW,full_render_supported=x in FULL,limitations=["2D only","bounded object count"]) for x in IDS}
def route(requirements,verifier_ready=True):
    unknown=[x for x in requirements if x not in REGISTRY]
    if unknown:return {"decision":"PLAN_ONLY","reason":f"unsupported capabilities: {', '.join(unknown)}"}
    if not verifier_ready:return {"decision":"PLAN_ONLY","reason":"blocking verifier unavailable"}
    if all(REGISTRY[x].full_render_supported for x in requirements):return {"decision":"FULL_RENDER_READY","reason":"all requirements supported"}
    if all(REGISTRY[x].preview_supported for x in requirements):return {"decision":"HOOKLAB_READY_ONLY","reason":"preview supported but full render capability incomplete"}
    return {"decision":"REJECT_UNSUPPORTED","reason":"no safe preview path"}
