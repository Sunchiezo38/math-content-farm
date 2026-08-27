from __future__ import annotations
import json,os
from pathlib import Path
from manim import *
from app.manim_engine.primitives import SafeAreaFrame

BG="#07090D";COLORS=["#FFD84D","#53B8FF","#68F5D2","#FF7A90"]
class OddSquaresShort(Scene):
    def construct(self):
        self.camera.background_color=BG;data=json.loads(Path(os.environ["MCF_STORYBOARD"]).read_text(encoding="utf-8"));self.add(SafeAreaFrame(debug=os.getenv("MCF_DEBUG_SAFE")=="1"))
        title=Text("ПОЧЕМУ НЕЧЁТНЫЕ ЧИСЛА\nСОБИРАЮТ КВАДРАТ?",font_size=34,weight=BOLD,color=WHITE,line_spacing=.85).to_edge(UP,buff=.55)
        self.play(FadeIn(title,shift=DOWN*.2),run_time=.20)
        cell_size=1.20;cells={};group=VGroup();equation=Text("1",font_size=48,weight=BOLD,color=COLORS[0]).to_edge(DOWN,buff=.72)
        def additions(n): return [(x,y) for y in range(n) for x in range(n) if (x,y) not in cells]
        for index,beat in enumerate(data["beats"]):
            stage=int(beat["overlays"][0]["stage"]);started=self.time;new=[]
            for x,y in additions(stage):
                sq=Square(cell_size,stroke_width=5,color=COLORS[stage-1],fill_color=COLORS[stage-1],fill_opacity=.72)
                sq.move_to([(x-(stage-1)/2)*cell_size,(y-(stage-1)/2)*cell_size+.25,0]);cells[(x,y)]=sq;new.append(sq)
            if new:
                group.add(*new);group.move_to([0,.25,0]);self.play(LaggedStart(*[GrowFromCenter(c) for c in new],lag_ratio=.07),run_time=min(.72,max(.32,beat["end_seconds"]-beat["start_seconds"]-.3)))
                if stage>1:
                    count=Text(str(2*stage-1),font_size=58,weight=BOLD,color=COLORS[stage-1]).next_to(group,RIGHT,buff=.28)
                    brace=Brace(VGroup(*new),RIGHT,color=COLORS[stage-1]);self.play(GrowFromCenter(brace),FadeIn(count,shift=LEFT*.15),run_time=.28);self.play(Indicate(VGroup(*new),color=WHITE,scale_factor=1.025),run_time=.28);self.play(FadeOut(brace,count),run_time=.18)
            if index==1:self.play(FadeOut(title,shift=UP*.15),run_time=.22)
            replacement=Text(" + ".join(str(2*k-1) for k in range(1,stage+1))+f" = {stage}²",font_size=42,weight=BOLD,color=WHITE).to_edge(DOWN,buff=.72)
            if index==4: replacement=Text("1 + 3 + 5 + ... + (2n − 1) = n²",font_size=40,weight=BOLD,color="#65F58B").to_edge(DOWN,buff=.72)
            self.play(ReplacementTransform(equation,replacement),run_time=.30 if index==4 else .20);equation=replacement
            if index==4:self.play(Flash(group,color="#65F58B",line_length=.3),Indicate(group,color="#65F58B",scale_factor=1.025),run_time=.65)
            if index==3:
                top=VGroup(*[cells[(x,stage-1)] for x in range(stage)]);right=VGroup(*[cells[(stage-1,y)] for y in range(stage-1)])
                proof=Text("k  +  k − 1  =  2k − 1",font_size=40,weight=BOLD,color="#FFD84D").to_edge(UP,buff=.78)
                self.play(top.animate.set_fill("#FFD84D",opacity=.95),run_time=.75);self.play(right.animate.set_fill("#53B8FF",opacity=.95),run_time=.75);self.play(FadeIn(proof),run_time=.45)
                corner=SurroundingRectangle(cells[(stage-1,stage-1)],color="#FF5C7A",buff=.05);self.play(Create(corner),Indicate(cells[(stage-1,stage-1)],color="#FF5C7A"),run_time=.55);self.play(FadeOut(corner),run_time=.20)
            remaining=beat["end_seconds"]-beat["start_seconds"]-(self.time-started)
            if remaining>.05:self.wait(remaining)
        self.wait(.25)
