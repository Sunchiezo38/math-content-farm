import json,os
from pathlib import Path
from manim import *
from app.manim_engine.primitives import SafeAreaFrame

COLORS=["#FFD84D","#53B8FF","#68F5D2","#FF7A90","#B47CFF","#FF9F43"]
class GeometricSeriesHalfShort(MovingCameraScene):
    def construct(self):
        self.camera.background_color="#07090D";data=json.loads(Path(os.environ["MCF_STORYBOARD"]).read_text(encoding="utf-8"));self.add(SafeAreaFrame(debug=os.getenv("MCF_DEBUG_SAFE")=="1"))
        outline=Square(4.65,color=WHITE,stroke_width=6).shift(UP*.20);left=-2.325;widths=[2.325,1.1625,.58125,.290625,.1453125,.07265625];pieces=[]
        for i,w in enumerate(widths):
            rect=Rectangle(width=w,height=4.65,stroke_color="#07090D",stroke_width=3,fill_color=COLORS[i],fill_opacity=.88).move_to([left+w/2,.20,0]);left+=w
            label=Text(("1/2","1/4","1/8","1/16","1/32","1/64")[i],font_size=max(16,34-i*3),weight=BOLD).move_to(rect) if i<4 else VGroup();pieces.append(VGroup(rect,label))
        question=Text("ОСТАНЕТСЯ ЛИ ПУСТОЕ МЕСТО?",font_size=34,weight=BOLD).to_edge(UP,buff=.62);gap=Rectangle(width=2.325,height=4.65,color=WHITE,stroke_width=5).move_to([1.1625,.2,0]);gap_label=Text("осталось 1/2",font_size=30,color=WHITE).move_to(gap);proof=None
        def wait_to(start,duration,relative):
            target=start+duration*relative
            if target-self.time>.02:self.wait(target-self.time)
        for index,beat in enumerate(data["beats"]):
            start=self.time;duration=beat["end_seconds"]-beat["start_seconds"]
            if index==0:
                self.play(Create(outline),run_time=.18);self.play(GrowFromEdge(pieces[0],LEFT),run_time=.55)
                wait_to(start,duration,.32);self.play(FadeIn(question,shift=DOWN*.15),run_time=.4)
                wait_to(start,duration,.42);gap.shift(RIGHT*.16);self.play(pieces[0].animate.shift(LEFT*.16),FadeIn(gap,gap_label),run_time=.55)
                wait_to(start,duration,.68);self.play(pieces[0].animate.shift(RIGHT*.16),gap.animate.shift(LEFT*.16),FadeOut(gap_label),Indicate(gap,color="#FF5C7A"),run_time=.6)
            elif index==1:
                self.play(FadeOut(question),self.camera.frame.animate.scale(.9).move_to([.75,.2,0]),run_time=.55)
                wait_to(start,duration,.38);self.play(GrowFromEdge(pieces[1],LEFT),run_time=.55)
                wait_to(start,duration,.72);self.play(Indicate(pieces[1],color=WHITE,scale_factor=1.05),run_time=.45)
            elif index==2:
                self.play(GrowFromEdge(pieces[2],LEFT),run_time=.48)
                wait_to(start,duration,.30);self.play(GrowFromEdge(pieces[3],LEFT),run_time=.38)
                wait_to(start,duration,.58);self.play(self.camera.frame.animate.scale(.55).move_to([2.08,.2,0]),run_time=.65)
                wait_to(start,duration,.82);self.play(Indicate(VGroup(pieces[2],pieces[3]),scale_factor=1.08),run_time=.42)
            elif index==3:
                self.play(GrowFromEdge(pieces[4],LEFT),run_time=.42)
                wait_to(start,duration,.25);self.play(GrowFromEdge(pieces[5],LEFT),run_time=.34)
                wait_to(start,duration,.52);self.play(self.camera.frame.animate.scale(1.8).move_to(ORIGIN),run_time=.72)
                wait_to(start,duration,.77);proof=Text("rₙ = 1/2ⁿ",font_size=48,weight=BOLD,color=WHITE).to_edge(DOWN,buff=.72);self.play(FadeIn(proof,shift=UP*.15),run_time=.5)
            else:
                self.play(self.camera.frame.animate.set(width=config.frame_width).move_to(ORIGIN),run_time=.55)
                wait_to(start,duration,.30);self.play(*[p[0].animate.set_fill("#65F58B",opacity=.9) for p in pieces],Flash(outline,color="#65F58B"),run_time=.62)
                wait_to(start,duration,.62);final=Text("1/2 + 1/4 + 1/8 + ... = 1",font_size=39,weight=BOLD,color="#65F58B").to_edge(DOWN,buff=.72);self.play(ReplacementTransform(proof,final) if proof else FadeIn(final),run_time=.6)
            remaining=start+duration-self.time
            if remaining>.02:self.wait(remaining)
