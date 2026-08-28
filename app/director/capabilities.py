from app.director.contracts import RenderCapability

SPECS={
"GRID_CELLS":(["GRID","CELL","GROUP"],["create","reveal","highlight","assemble","decompose"],["ASSEMBLE","DECOMPOSE","TRANSFORM_PROOF"],True),
"RECT_PARTITION":(["RECT","GROUP"],["create","transform","reveal","highlight"],["DECOMPOSE","ACCUMULATE"],True),
"STACKED_BARS":(["BAR","GRID"],["create","reveal","scale","assemble"],["ESCALATE_SEQUENCE","ACCUMULATE"],True),
"POINTS_AND_SEGMENTS":(["POINT","SEGMENT","POLYLINE"],["create","move","highlight"],["TRACK_INVARIANT","COMPARE"],False),
"NUMBER_LABELS":(["TEXT","MATH_TEXT"],["reveal","set_value","transform"],["PAYOFF_TRANSFORM"],True),
"EQUATION_TRANSFORM":(["MATH_TEXT"],["reveal","transform","set_value"],["TRANSFORM_PROOF","PAYOFF_TRANSFORM"],True),
"HIGHLIGHT_REGION":(["RECT","GRID","GROUP"],["highlight","recolor","pulse"],["COMPARE","TRANSFORM_PROOF"],True),
"MEASURE_SEGMENT":(["SEGMENT","GUIDE","TEXT"],["create","reveal","set_value"],["TRANSFORM_PROOF"],True),
"CAMERA_ZOOM":([], ["CAMERA_FOCUS","CAMERA_ZOOM_IN","CAMERA_ZOOM_OUT","CAMERA_RESET"],["ZOOM_INTO_PATTERN","ZOOM_OUT_REVEAL"],True),
"CAMERA_PAN":([], ["CAMERA_PAN","CAMERA_RESET"],["COMPARE","ESCALATE_SEQUENCE"],True),
"LAYER_ASSEMBLY":(["GROUP","GRID","CELL"],["assemble","move","transform"],["ASSEMBLE"],True),
"LAYER_DECOMPOSITION":(["GROUP","GRID","CELL"],["decompose","fade_out","transform"],["DECOMPOSE"],True),
"SEQUENCE_ESCALATION":(["BAR","GRID","TEXT"],["reveal","scale","set_value"],["ESCALATE_SEQUENCE"],True),
"AREA_ACCUMULATION":(["RECT","BAR","GRID"],["assemble","reveal","transform"],["ACCUMULATE"],True)}
IDS=list(SPECS);REGISTRY={k:RenderCapability(capability_id=k,supported_primitives=v[0],supported_actions=v[1],supported_visual_strategies=v[2],complexity_score=3 if v[3] else 6,preview_supported=True,full_render_supported=v[3],limitations=["bounded 2D declarative geometry"]) for k,v in SPECS.items()}

def route(requirements,verifier_ready=True,declarative_spec=True,specialized_recipe=False):
    missing=[x for x in requirements if x not in REGISTRY]
    if not verifier_ready:return {"decision":"PLAN_ONLY","render_path":None,"missing_capabilities":missing,"reason":"blocking verifier unavailable"}
    if not missing and declarative_spec and all(REGISTRY[x].full_render_supported for x in requirements):return {"decision":"FULL_RENDER_READY","render_path":"declarative","missing_capabilities":[],"reason":"validated scene spec and all full capabilities available"}
    if specialized_recipe:return {"decision":"FULL_RENDER_READY","render_path":"specialized","missing_capabilities":missing,"reason":"registered specialized recipe available"}
    known=[x for x in requirements if x in REGISTRY]
    if not missing and all(REGISTRY[x].preview_supported for x in known):return {"decision":"HOOKLAB_READY_ONLY","render_path":None,"missing_capabilities":[],"reason":"preview capabilities available but no full render path"}
    return {"decision":"PLAN_ONLY","render_path":None,"missing_capabilities":missing,"reason":"missing capabilities or safe render path"}
