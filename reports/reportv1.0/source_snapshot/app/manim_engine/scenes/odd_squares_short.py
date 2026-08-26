from __future__ import annotations
import json, os
from pathlib import Path
from manim import *
from app.manim_engine.primitives import SafeAreaFrame

BG="#07090D"; COLORS=["#FFD84D","#53B8FF","#68F5D2","#FF7A90"]
class OddSquaresShort(Scene):
    def construct(self):
        self.camera.background_color=BG
        data=json.loads(Path(os.environ["MCF_STORYBOARD"]).read_text(encoding="utf-8"))
        self.add(SafeAreaFrame(debug=os.getenv("MCF_DEBUG_SAFE")=="1"))
        title=Text("ПОЧЕМУ КВАДРАТ?",font_size=42,weight=BOLD,color=WHITE).to_edge(UP,buff=.75)
        self.play(FadeIn(title,shift=DOWN*.2),run_time=.25)
        cells={}; group=VGroup(); cell_size=1.18
        def new_cells(n):
            return [(x,y) for y in range(n) for x in range(n) if (x,y) not in cells]
        equation=Text("1",font_size=50,weight=BOLD,color=COLORS[0]).to_edge(DOWN,buff=1.0)
        for index,beat in enumerate(data["beats"]):
            stage=int(beat["overlays"][0]["stage"]); started=self.time
            additions=[]
            for x,y in new_cells(stage):
                square=Square(cell_size,stroke_width=5,color=COLORS[stage-1],fill_color=COLORS[stage-1],fill_opacity=.68)
                square.move_to([(x-(stage-1)/2)*cell_size,(y-(stage-1)/2)*cell_size+.35,0]); cells[(x,y)]=square; additions.append(square)
            if additions:
                old_center=group.get_center() if len(group) else ORIGIN
                group.add(*additions); group.move_to([0,.35,0])
                if len(group)>len(additions): self.play(group.animate.move_to([0,.35,0]),run_time=.18)
                self.play(LaggedStart(*[GrowFromCenter(c) for c in additions],lag_ratio=.07),run_time=min(.7,max(.3,beat["end_seconds"]-beat["start_seconds"]-.2)))
            replacement=Text(" + ".join(str(2*k-1) for k in range(1,stage+1))+f" = {stage}²",font_size=45,weight=BOLD,color=WHITE).to_edge(DOWN,buff=1.0)
            self.play(ReplacementTransform(equation,replacement),run_time=.2); equation=replacement
            if index==3:
                label=Text(f"новый слой: 2·{stage}−1 = {2*stage-1}",font_size=34,color=COLORS[stage-1]).next_to(group,DOWN,buff=.28)
                self.play(FadeIn(label),run_time=.2)
            remaining=beat["end_seconds"]-beat["start_seconds"]-(self.time-started)
            if remaining>.05:self.wait(remaining)
        final=Text("1 + 3 + ··· + (2n−1) = n²",font_size=46,weight=BOLD,color="#65F58B").move_to(equation)
        self.play(ReplacementTransform(equation,final),Flash(group,color="#65F58B"),run_time=.35)
        self.wait(.25); self.play(FadeOut(final,title,group),run_time=.3)
