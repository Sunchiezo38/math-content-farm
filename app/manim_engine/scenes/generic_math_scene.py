import json,os
from pathlib import Path
from manim import *
from app.manim_engine.primitives import SafeAreaFrame

def _base(m,s):
    style=s.get("style",{});m.set_stroke(style.get("stroke_color",WHITE),width=style.get("stroke_width",3))
    if hasattr(m,"set_fill"):m.set_fill(style.get("fill_color",BLUE),opacity=style.get("fill_opacity",.75))
    p=s.get("position",[0,0,0]);m.move_to([p[0],p[1],p[2] if len(p)>2 else 0]);m.scale(s.get("scale",1));return m
def build_rect(s):return _base(Rectangle(width=s["geometry"].get("width",4),height=s["geometry"].get("height",2)),s)
def build_square(s):return _base(Square(s["geometry"].get("side",1)),s)
def build_cell(s):return build_square({**s,"geometry":{"side":s["geometry"].get("size",1)}})
def build_grid(s):
    g=s["geometry"];size=g.get("cell_size",.7);coords=g.get("active_cells");rows=g.get("rows",1);cols=g.get("columns",1)
    if coords is None:
        lengths=g.get("row_lengths");coords=[[r,c] for r,n in enumerate(lengths) for c in range(n)] if lengths else [[r,c] for r in range(rows) for c in range(cols)]
    cells=[Square(size).move_to([(c-(cols-1)/2)*size,((rows-1)/2-r)*size,0]) for r,c in coords]
    return _base(VGroup(*cells),s)
def build_bar(s):return build_rect({**s,"geometry":{"width":s["geometry"].get("length",3),"height":s["geometry"].get("height",.7)}})
def build_point(s):return _base(Dot(radius=s["geometry"].get("radius",.1)),s)
def build_segment(s):return _base(Line(s["geometry"].get("start",[-1,0,0]),s["geometry"].get("end",[1,0,0])),s)
def build_polyline(s):return _base(VMobject().set_points_as_corners([[*x,0] if len(x)==2 else x for x in s["geometry"]["points"]]),s)
def build_text(s):return _base(Text(s["geometry"].get("text",""),font_size=s["geometry"].get("font_size",42),weight=BOLD),s)
def build_math(s):return build_text(s)
def build_guide(s):return build_segment(s)
def build_group(s):return _base(VGroup(),s)
ENTITY_BUILDERS={"RECT":build_rect,"SQUARE":build_square,"CELL":build_cell,"GRID":build_grid,"BAR":build_bar,"POINT":build_point,"SEGMENT":build_segment,"POLYLINE":build_polyline,"TEXT":build_text,"MATH_TEXT":build_math,"GUIDE":build_guide,"GROUP":build_group}
def build_entity(spec):
    if spec["type"] not in ENTITY_BUILDERS:raise ValueError(f"unsupported declarative entity: {spec['type']}")
    return ENTITY_BUILDERS[spec["type"]](spec)

class GenericMathScene(MovingCameraScene):
    """Strict entity/action interpreter; content strings are never executed."""
    def construct(self):
        self.camera.background_color="#07090D";data=json.loads(Path(os.environ["MCF_STORYBOARD"]).read_text(encoding="utf-8"));self.add(SafeAreaFrame(debug=os.getenv("MCF_DEBUG_SAFE")=="1"))
        specs={e["entity_id"]:e["initial_properties"]["scene_entity"] for e in data["entities"]};objects={k:build_entity(v) for k,v in specs.items()}
        for key,spec in specs.items():
            members=spec.get("geometry",{}).get("members")
            if spec["type"]=="GROUP" and members:objects[key]=VGroup(*[objects[x] for x in members])
        for key,spec in specs.items():
            if spec.get("initial_visibility"):self.add(objects[key])
        origin=self.camera.frame.copy()
        for beat in data["beats"]:
            beat_start=self.time
            for action in sorted(beat["actions"],key=lambda a:a["start_offset"]):
                wait=beat_start+action["start_offset"]-self.time
                if wait>0:self.wait(wait)
                self.dispatch(action,objects,specs,origin)
            tail=beat["end_seconds"]-beat["start_seconds"]-(self.time-beat_start)
            if tail>0:self.wait(tail)
    def dispatch(self,a,objects,specs,origin):
        kind=a["action_type"];target=a["entity_id"];m=objects.get(target);p=a.get("params",{});run=min(a["duration"],1.4)
        if kind in {"create","reveal","fade_in"}:self.play(Create(m) if kind=="create" else FadeIn(m),run_time=run)
        elif kind=="fade_out":self.play(FadeOut(m),run_time=run)
        elif kind=="move":self.play(m.animate.move_to(p["position"]),run_time=run)
        elif kind=="scale":self.play(m.animate.scale(p.get("factor",1)),run_time=run)
        elif kind=="recolor":self.play(m.animate.set_color(p["color"]),run_time=run)
        elif kind in {"highlight","pulse"}:self.play(Indicate(m,color=p.get("color",YELLOW),scale_factor=p.get("factor",1.08)),run_time=run)
        elif kind in {"transform","set_value","assemble","decompose"}:
            state=p.get("target_state");override=specs[target].get("states",{}).get(state,{})
            if specs[target]["type"]=="GROUP" and not state:self.play(m.animate.arrange(RIGHT if kind=="assemble" else DOWN,buff=.12),run_time=run)
            else:
                merged={**specs[target],**override,"geometry":{**specs[target].get("geometry",{}),**override.get("geometry",{})},"style":{**specs[target].get("style",{}),**override.get("style",{})}};self.play(Transform(m,build_entity(merged)),run_time=run)
        elif kind=="CAMERA_RESET":self.play(self.camera.frame.animate.become(origin),run_time=run)
        elif kind in {"CAMERA_FOCUS","CAMERA_ZOOM_IN","CAMERA_ZOOM_OUT","CAMERA_PAN"}:
            animation=self.camera.frame.animate
            if m is not None:animation=animation.move_to(m)
            if kind=="CAMERA_ZOOM_IN":animation=animation.scale(p.get("factor",.82))
            elif kind=="CAMERA_ZOOM_OUT":animation=animation.scale(p.get("factor",1.18))
            elif kind=="CAMERA_PAN":animation=animation.shift(p.get("delta",[0,0,0]))
            self.play(animation,run_time=run)
        else:raise ValueError(f"unsupported declarative action: {kind}")
