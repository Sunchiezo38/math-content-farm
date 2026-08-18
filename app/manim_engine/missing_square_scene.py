import json, os
from pathlib import Path
from manim import *

from app.manim_engine.components import big_text

BG="#07090D"; COLORS=["#FF5A67","#53B8FF","#FFD84D","#65F58B"]

class MissingSquareShort(MovingCameraScene):
    def construct(self):
        self.camera.background_color=BG
        data=json.loads(Path(os.environ["MCF_STORYBOARD"]).read_text(encoding="utf-8"))
        self.d={s["id"]:s["duration"] for s in data["scenes"]}
        self.pieces=self.make_pieces().scale(.48).shift(DOWN*.5)
        self.add(self.pieces)
        self.play(self.camera.frame.animate.scale(.985),run_time=self.d["cold_open"])
        self.rearrange(); self.hole(); self.same(); self.compare(); self.kink(); self.slopes(); self.sliver(); self.reconstruct(); self.final()

    def poly(self, pts, color):
        return Polygon(*[RIGHT*x+UP*y for x,y in pts],fill_color=color,fill_opacity=.94,stroke_color=WHITE,stroke_width=3)

    def make_pieces(self):
        red=self.poly([(0,0),(8,0),(8,3)],COLORS[0]).shift(LEFT*3.25+DOWN*1.25)
        blue=self.poly([(0,0),(5,0),(5,2)],COLORS[1]).rotate(PI).shift(RIGHT*3.25+UP*1.25)
        yellow=self.poly([(0,0),(5,0),(5,1),(3,1),(3,2),(0,2)],COLORS[2]).shift(LEFT*3.25+UP*.25)
        green=self.poly([(0,0),(2,0),(2,1),(5,1),(5,2),(0,2)],COLORS[3]).shift(RIGHT*.6+DOWN*1.25)
        return VGroup(red,blue,yellow,green)

    def targets(self):
        return [LEFT*1.15+UP*1.45, RIGHT*.9+DOWN*1.5, RIGHT*.65+UP*.35, LEFT*.55+DOWN*.25]

    def rearrange(self):
        self.play(*[p.animate.move_to(t) for p,t in zip(self.pieces,self.targets())],run_time=self.d["rearrange"],rate_func=smooth)

    def hole_mark(self):
        return Square(.62,color=WHITE,stroke_width=10,fill_color=BG,fill_opacity=1).move_to(RIGHT*.05+DOWN*.15)

    def hole(self):
        h=self.hole_mark(); self.wait(.2); self.play(Create(h),Flash(h,color="#FFD84D",flash_radius=.65),self.camera.frame.animate.scale(.94).move_to(h),run_time=.45)
        q=big_text("ОТКУДА ВЗЯЛАСЬ ДЫРКА?",38,"#FFD84D").set_width(6.3).to_edge(UP,buff=.75)
        self.play(GrowFromCenter(q),run_time=.3); self.wait(max(.05,self.d["hole_reveal"]-.95)); self.h=h; self.q=q

    def same(self):
        label=big_text("ТЕ ЖЕ 4 ДЕТАЛИ",44,WHITE).to_edge(UP,buff=.75)
        self.play(FadeOut(self.q),Transform(self.q,label),*[p.animate.shift((p.get_center()-ORIGIN)*.08) for p in self.pieces],run_time=.45)
        self.play(*[p.animate.shift((ORIGIN-p.get_center())*.08) for p in self.pieces],run_time=.35)
        self.play(*[p.animate.rotate(.05).rotate(-.05) for p in self.pieces],Flash(self.h,color=WHITE),run_time=.55); self.wait(max(.05,self.d["same_pieces"]-1.35))

    def compare(self):
        a=self.make_pieces().scale(.38).shift(UP*3.1); b=self.pieces.copy().scale(.76).shift(DOWN*2.15)
        ah=big_text("A",38,WHITE).next_to(a,LEFT); bh=big_text("B",38,WHITE).next_to(b,LEFT); hh=Square(.28,color="#FFD84D",stroke_width=6).move_to(b.get_center())
        self.play(FadeOut(self.pieces,self.h,self.q),FadeIn(a,b,ah,bh,hh),self.camera.frame.animate.set(width=config.frame_width).move_to(ORIGIN),run_time=.55)
        self.play(Indicate(a),Indicate(b),run_time=.55); self.wait(max(.05,self.d["compare"]-1.1)); self.ab=VGroup(a,b,ah,bh,hh)

    def kink(self):
        self.play(FadeOut(self.ab),self.camera.frame.animate.scale(.55).move_to(UP*.5),run_time=.45)
        left=Line(LEFT*3+DOWN*.58,ORIGIN,color=COLORS[0],stroke_width=12); right=Line(ORIGIN,RIGHT*3+UP*.62,color=COLORS[1],stroke_width=12)
        ref=DashedLine(left.get_start(),right.get_end(),color=WHITE,stroke_width=3); dot=Dot(ORIGIN,color="#FFD84D",radius=.12)
        text=big_text("ЭТА ЛИНИЯ НЕ ПРЯМАЯ",34,"#FFD84D").next_to(VGroup(left,right),UP,buff=.6)
        self.play(Create(left),Create(right),run_time=.45); self.play(FadeIn(ref),GrowFromCenter(dot),FadeIn(text),run_time=.55); self.play(dot.animate.scale(1.7),rate_func=there_and_back,run_time=.5); self.wait(max(.05,self.d["kink"]-1.5)); self.k=VGroup(left,right,ref,dot,text)

    def slopes(self):
        self.play(FadeOut(self.k),self.camera.frame.animate.set(width=config.frame_width).move_to(ORIGIN),run_time=.4)
        r=Polygon(LEFT*2+DOWN,RIGHT*1+DOWN,RIGHT*1+UP*.2,color=COLORS[0],fill_opacity=.75); b=Polygon(LEFT*2+UP*.5,RIGHT*1+UP*.5,RIGHT*1+UP*1.625,color=COLORS[1],fill_opacity=.75)
        eq=big_text("2/5  ≠  3/8",72,"#FFD84D").shift(DOWN*2.7)
        self.play(GrowFromEdge(r,LEFT),GrowFromEdge(b,LEFT),run_time=.65); self.play(GrowFromCenter(eq),run_time=.45); self.play(r.animate.shift(UP*.15),b.animate.shift(DOWN*.15),rate_func=there_and_back,run_time=.55); self.wait(max(.05,self.d["slopes"]-1.65)); self.s=VGroup(r,b,eq)

    def sliver(self):
        self.play(FadeOut(self.s),run_time=.3)
        sl=Polygon(LEFT*3+DOWN*.58,ORIGIN,RIGHT*3+UP*.62,ORIGIN+UP*.16,fill_color="#FFD84D",fill_opacity=.8,stroke_width=2)
        unit=Square(1.2,color="#FFD84D",fill_color="#FFD84D",fill_opacity=.85).shift(DOWN*1.8)
        self.play(GrowFromCenter(sl),run_time=.55); self.play(sl.animate.scale(1.5),rate_func=there_and_back,run_time=.65); self.play(Transform(sl,unit),run_time=.8); one=big_text("1",72,BG).move_to(unit); self.play(FadeIn(one),run_time=.25); self.wait(max(.05,self.d["sliver"]-2.25)); self.unit=VGroup(sl,one)

    def reconstruct(self):
        p=self.make_pieces().scale(.48).shift(DOWN*.5); h=self.hole_mark()
        self.play(FadeOut(self.unit),FadeIn(p),run_time=.35); self.play(*[x.animate.move_to(t) for x,t in zip(p,self.targets())],run_time=.75); self.play(Create(h),Flash(h,color="#FFD84D"),run_time=.45); self.wait(max(.05,self.d["reconstruct"]-1.55)); self.pieces=p; self.h=h

    def final(self):
        title=big_text("ЭТО НЕ ТРЕУГОЛЬНИК",52,"#FFD84D").set_width(6.3).to_edge(UP,buff=.65); sub=big_text("2/5 ≠ 3/8",54,WHITE).to_edge(DOWN,buff=1.0)
        self.play(FadeIn(title,shift=DOWN*.2),run_time=.35); self.play(GrowFromCenter(sub),Indicate(self.h),run_time=.45); self.wait(max(1.2,self.d["final"]-.8))
