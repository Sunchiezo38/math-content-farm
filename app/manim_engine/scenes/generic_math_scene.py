import json,os
from pathlib import Path
from manim import *
from app.manim_engine.primitives import SafeAreaFrame

COLORS=["#FFD84D","#53B8FF","#68F5D2","#FF7A90","#B47CFF"]
class GenericMathScene(MovingCameraScene):
    """Strict dispatcher for bounded declarative blueprints; content strings are never executed."""
    def construct(self):
        self.camera.background_color="#07090D";data=json.loads(Path(os.environ["MCF_STORYBOARD"]).read_text(encoding="utf-8"));self.add(SafeAreaFrame(debug=os.getenv("MCF_DEBUG_SAFE")=="1"));props=next(x["initial_properties"] for x in data["entities"] if x["entity_id"]=="hero");kind=props["blueprint"];payoff=next(x["initial_properties"]["text"] for x in data["entities"] if x["entity_id"]=="equation")
        if kind=="triangular_pair":states=self.triangular_states()
        elif kind=="doubling_bars":states=self.power_states()
        elif kind=="odd_layers":states=self.odd_states()
        else:raise ValueError(f"unsupported declarative blueprint: {kind}")
        current=states[0];equation=None
        for i,beat in enumerate(data["beats"]):
            start=self.time;duration=beat["end_seconds"]-beat["start_seconds"]
            if i==0:self.play(LaggedStart(*[GrowFromCenter(x) for x in current],lag_ratio=.06),run_time=.65)
            else:
                target=states[min(i,len(states)-1)];self.play(ReplacementTransform(current,target),run_time=.7);current=target
            self.wait(max(.02,duration*.30-(self.time-start)));self.play(self.camera.frame.animate.scale(.94 if i in {1,3} else 1.04).move_to(current),run_time=.55)
            self.wait(max(.02,duration*.32-(self.time-start-duration*.30)));label=Text(("?","КОПИЯ","БЫСТРЕЕ","МЕХАНИЗМ","ИТОГ")[i],font_size=34,weight=BOLD,color=COLORS[i]).to_edge(UP,buff=.68);self.play(FadeIn(label),current.animate.shift(RIGHT*.22),run_time=.45)
            if i==4:
                equation=Text(payoff,font_size=38,weight=BOLD,color="#65F58B").set_width(6.4).to_edge(DOWN,buff=.7);self.play(FadeIn(equation),Flash(current,color="#65F58B"),run_time=.65)
            remaining=start+duration-self.time
            if remaining>1.15:
                self.wait(remaining*.42);self.play(current.animate.shift(LEFT*.22),Indicate(current,color=COLORS[(i+1)%len(COLORS)],scale_factor=1.045),run_time=.42);remaining=start+duration-self.time
            if remaining>.05:self.play(FadeOut(label),run_time=min(.35,remaining));remaining=start+duration-self.time
            if remaining>.02:self.wait(remaining)
    def triangular_states(self):
        size=.72;a=VGroup(*[Square(size,fill_color=COLORS[r],fill_opacity=.85,color=COLORS[r]).move_to([(c-2)*size,(1.5-r)*size+.25,0]) for r in range(4) for c in range(r+1)]);b=a.copy().set_opacity(.5).shift(RIGHT*3);pair=VGroup(a.copy().shift(LEFT*1.35),b.copy().rotate(PI).shift(LEFT*.15));rect=VGroup(*[Square(size,fill_color=COLORS[(r+c)%4],fill_opacity=.82,color=WHITE).move_to([(c-2)*size,(1.5-r)*size+.25,0]) for r in range(4) for c in range(5)]);return [a,VGroup(a.copy(),b),pair,rect.copy().scale(1.08),rect]
    def power_states(self):
        unit=.52;blocks=[]
        for i,n in enumerate((1,2,4,8)):
            g=VGroup(*[Square(unit,fill_color=COLORS[i],fill_opacity=.9,color=COLORS[i]).move_to([(j-(n-1)/2)*unit,(1.5-i)*.82,0]) for j in range(n)]);blocks.append(g)
        guide=Rectangle(width=8*unit,height=.64,color=WHITE,stroke_width=4).move_to([0,1.5*.82,0]);missing=Square(unit,color="#FF5C7A",stroke_width=5).next_to(blocks[3],RIGHT,buff=0)
        final=VGroup(*[b.copy().set_fill("#65F58B",opacity=.9) for b in blocks],missing.copy()).scale(1.08)
        return [VGroup(blocks[0],guide),VGroup(*blocks[:2]),VGroup(*blocks[:3]),VGroup(*blocks,missing),final]
    def odd_states(self):
        size=1.05;layers=[]
        for n in range(1,5):layers.append(VGroup(*[Square(size,fill_color=COLORS[n-1],fill_opacity=.85,color=COLORS[n-1]).move_to([(x-1.5)*size,(y-1.5)*size+.2,0]) for y in range(n) for x in range(n) if max(x,y)==n-1]))
        return [VGroup(*[x.copy().shift((i-1.5)*RIGHT*.18) for i,x in enumerate(layers)]),VGroup(*layers[:2]),VGroup(*layers[:3]),VGroup(*layers),VGroup(*layers).scale(1.06)]
