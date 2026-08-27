import json,os
from pathlib import Path
from manim import *
from app.manim_engine.primitives import SafeAreaFrame

COLORS=["#FFD84D","#53B8FF","#68F5D2","#FF7A90"]
class GeometricSeriesHalfShort(Scene):
    def construct(self):
        self.camera.background_color="#07090D";data=json.loads(Path(os.environ["MCF_STORYBOARD"]).read_text(encoding="utf-8"));self.add(SafeAreaFrame(debug=os.getenv("MCF_DEBUG_SAFE")=="1"))
        outline=Square(4.25,color=WHITE,stroke_width=6).shift(UP*.35);title=Text("БЕСКОНЕЧНО МНОГО ЧАСТЕЙ",font_size=34,weight=BOLD).to_edge(UP,buff=.65)
        self.play(Create(outline),FadeIn(title),run_time=.22)
        pieces=[]
        # Vertical strips of widths 1/2, 1/4, 1/8, 1/16; the rightmost gap stays empty.
        left=-2.125; widths=[2.125,1.0625,.53125,.265625]
        for i,w in enumerate(widths):
            rect=Rectangle(width=w,height=4.25,stroke_color="#07090D",stroke_width=3,fill_color=COLORS[i],fill_opacity=.84).move_to([left+w/2,.35,0]);left+=w
            label=Text(("1/2","1/4","1/8","1/16")[i],font_size=max(18,30-i*3),weight=BOLD,color=WHITE).move_to(rect)
            pieces.append(VGroup(rect,label))
        tail=[]
        for color,w in zip(("#B47CFF","#FF9F43"),(.1328125,.06640625)):
            rect=Rectangle(width=w,height=4.25,stroke_color="#07090D",stroke_width=2,fill_color=color,fill_opacity=.88).move_to([left+w/2,.35,0]);left+=w;tail.append(rect)
        for index,beat in enumerate(data["beats"]):
            started=self.time
            if index==0:self.play(GrowFromEdge(pieces[0],LEFT),run_time=.55)
            elif index==1:self.play(FadeOut(title),run_time=.22)
            elif index==2:self.play(LaggedStart(*[GrowFromEdge(x,LEFT) for x in pieces[1:]],lag_ratio=.22),run_time=1.25)
            elif index==3:
                proof=Text("Sₙ = 1 − 1/2ⁿ     rₙ = 1/2ⁿ",font_size=36,weight=BOLD).to_edge(DOWN,buff=.75);gap=Rectangle(width=.265625,height=4.25,color=WHITE,stroke_width=5).move_to([left+.1328125,.35,0]);self.play(FadeIn(proof),ShowPassingFlash(gap.copy().set_color("#FF5C7A")),run_time=.55)
            else:
                final=Text("1/2 + 1/4 + 1/8 + ... = 1",font_size=38,weight=BOLD,color="#65F58B").to_edge(DOWN,buff=.72)
                self.play(LaggedStart(*[GrowFromEdge(x,LEFT) for x in tail],lag_ratio=.35),run_time=1.25)
                self.play(FadeOut(*[m for m in self.mobjects if m is not outline and m not in pieces and m not in tail]),FadeIn(final),Flash(outline,color="#65F58B"),run_time=.55)
            remaining=beat["end_seconds"]-beat["start_seconds"]-(self.time-started)
            if remaining>.05:self.wait(remaining)
        self.wait(.2)
