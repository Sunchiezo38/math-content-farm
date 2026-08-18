import json, os
from pathlib import Path
from manim import *
from app.content.missing_square import ARRANGEMENT_A, ARRANGEMENT_B, PIECES, arrangement_polygons, discrepancy_region

BG="#07090D"; COLORS={"red":"#FF5A67","blue":"#53B8FF","yellow":"#FFD84D","green":"#65F58B"}
S=.48; OFFSET=LEFT*3.12+DOWN*1.1
def big_text(value,size=64,color=WHITE): return Text(value,font="Arial",font_size=size,color=color,weight=BOLD)

class MissingSquareShort(MovingCameraScene):
    def gp(self,x,y): return OFFSET+RIGHT*x*S+UP*y*S
    def poly(self,coords,color,opacity=.96): return Polygon(*[self.gp(x,y) for x,y in coords],fill_color=color,fill_opacity=opacity,stroke_color="#EAF2FF",stroke_width=3)
    def arrangement(self,a):
        ps=arrangement_polygons(a)
        return VGroup(*[self.poly(list(ps[name].exterior.coords)[:-1],COLORS[name]) for name in PIECES])
    def grid(self):
        lines=VGroup(*[Line(self.gp(x,0),self.gp(x,5),color="#304050",stroke_width=1.4) for x in range(14)],
                     *[Line(self.gp(0,y),self.gp(13,y),color="#304050",stroke_width=1.4) for y in range(6)])
        return lines.set_opacity(.55)
    def label(self,text,size=48,color=WHITE): return big_text(text,size,color).set_width(min(6.45,big_text(text,size,color).width)).to_edge(UP,buff=.75)
    def finish(self,key,start):
        left=self.d[key]-(self.time-start)
        if left>.02:self.wait(left)
    def construct(self):
        self.camera.background_color=BG
        data=json.loads(Path(os.environ["MCF_STORYBOARD"]).read_text(encoding="utf-8")); self.d={s["id"]:s["duration"] for s in data["scenes"]}
        self.g=self.grid(); self.p=self.arrangement(ARRANGEMENT_A); self.add(self.g,self.p)
        st=self.time; self.play(self.camera.frame.animate.scale(.99),run_time=.35); self.finish("assembled",st)
        self.rearrange(); self.hole(); self.same(); self.kink(); self.slopes(); self.boundaries(); self.sliver(); self.reconstruct(); self.final()
    def move(self,source,target,run_time):
        a={t.piece_id:t for t in source.transforms}; b={t.piece_id:t for t in target.transforms}
        self.play(*[self.p[i].animate.shift(RIGHT*(b[n].translation_x-a[n].translation_x)*S+UP*(b[n].translation_y-a[n].translation_y)*S) for i,n in enumerate(PIECES)],run_time=run_time,rate_func=smooth)
    def rearrange(self):
        st=self.time
        self.play(*[p.animate.shift((p.get_center()-self.p.get_center())*.035) for p in self.p],run_time=.12)
        self.play(*[p.animate.shift((self.p.get_center()-p.get_center())*.035) for p in self.p],run_time=.08)
        self.move(ARRANGEMENT_A,ARRANGEMENT_B,1.1); self.wait(.18); self.finish("rearrange",st)
    def hole_outline(self):
        x0,y0,x1,y1=ARRANGEMENT_B.expected_hole
        return Polygon(self.gp(x0,y0),self.gp(x1,y0),self.gp(x1,y1),self.gp(x0,y1),color=WHITE,stroke_width=8,fill_opacity=0)
    def hole(self):
        st=self.time; self.h=self.hole_outline(); self.play(Create(self.h),self.camera.frame.animate.scale(.96).move_to(self.gp(6.5,2.5)),run_time=.28)
        q=self.label("ОТКУДА ДЫРКА?",56,"#FFD84D"); self.play(GrowFromCenter(q),self.h.animate.set_stroke(width=13),run_time=.3); self.play(self.h.animate.set_stroke(width=8),run_time=.18); self.q=q; self.finish("hole",st)
    def same(self):
        st=self.time; tag=self.label("ТЕ ЖЕ 4 ДЕТАЛИ",52,WHITE); self.play(ReplacementTransform(self.q,tag),run_time=.18)
        self.move(ARRANGEMENT_B,ARRANGEMENT_A,.34); self.play(FadeOut(self.h),run_time=.08); self.move(ARRANGEMENT_A,ARRANGEMENT_B,.34); self.h=self.hole_outline(); self.add(self.h); self.q=tag; self.finish("same",st)
    def kink(self):
        st=self.time; self.play(FadeOut(self.q,self.h),self.p.animate.set_opacity(.3),run_time=.2)
        j=self.gp(5,2); red=Line(j,self.gp(13,5),color=COLORS["red"],stroke_width=10); blue=Line(self.gp(0,0),j,color=COLORS["blue"],stroke_width=10); ref=DashedLine(self.gp(0,0),self.gp(13,5),color=WHITE,stroke_width=3)
        self.play(Create(blue),Create(red),Create(ref),self.camera.frame.animate.scale(.62).move_to(j),run_time=.48)
        dot=Dot(j,color="#FFD84D",radius=.1); t=self.label("ОНА НЕ ПРЯМАЯ",48,"#FFD84D"); x20=big_text("×20",28,WHITE).next_to(dot,UP,buff=.25)
        self.play(GrowFromCenter(dot),FadeIn(t),FadeIn(x20),run_time=.3); self.play(dot.animate.scale(1.6),rate_func=there_and_back,run_time=.28); self.k=VGroup(red,blue,ref,dot,x20,t); self.finish("kink",st)
    def slopes(self):
        st=self.time; self.play(FadeOut(self.k,self.p,self.g),self.camera.frame.animate.set(width=config.frame_width).move_to(ORIGIN),run_time=.25)
        red=Polygon(LEFT*3+UP*.5,RIGHT*1+UP*.5,RIGHT*1+UP*2,color=COLORS["red"],fill_opacity=.8)
        blue=Polygon(LEFT*2.5+DOWN*1.8,ORIGIN+DOWN*1.8,ORIGIN+DOWN*.8,color=COLORS["blue"],fill_opacity=.8)
        rg=VGroup(Line(red.get_left(),red.get_right(),color=WHITE),Line(red.get_right(),red.get_corner(UR),color=WHITE)); bg=VGroup(Line(blue.get_left(),blue.get_right(),color=WHITE),Line(blue.get_right(),blue.get_corner(UR),color=WHITE))
        nums=VGroup(big_text("8",34,WHITE).next_to(red,DOWN),big_text("3",34,WHITE).next_to(red,RIGHT),big_text("5",34,WHITE).next_to(blue,DOWN),big_text("2",34,WHITE).next_to(blue,RIGHT))
        eq=big_text("3/8  ≠  2/5",72,"#FFD84D").to_edge(DOWN,buff=.85)
        self.play(GrowFromEdge(red,LEFT),GrowFromEdge(blue,LEFT),Create(rg),Create(bg),run_time=.55); self.play(FadeIn(nums),GrowFromCenter(eq),run_time=.35); self.sg=VGroup(red,blue,rg,bg,nums,eq); self.finish("slopes",st)
    def boundaries(self):
        st=self.time; self.play(FadeOut(self.sg),run_time=.18)
        a=VMobject(color=COLORS["green"],stroke_width=9).set_points_as_corners([self.gp(0,0),self.gp(8,3),self.gp(13,5)])
        b=VMobject(color=COLORS["blue"],stroke_width=9).set_points_as_corners([self.gp(0,0),self.gp(5,2),self.gp(13,5)])
        region=self.poly(list(discrepancy_region().exterior.coords)[:-1],"#FFD84D",.72)
        self.play(Create(a),run_time=.35); self.play(Create(b),run_time=.35); self.play(FadeIn(region),run_time=.35)
        true=big_text("ИСТИННЫЙ МАСШТАБ",28,WHITE).to_edge(UP,buff=.75); self.play(FadeIn(true),run_time=.18); self.play(region.animate.set_fill(opacity=1).scale(1.06),rate_func=there_and_back,run_time=.5); self.bounds=VGroup(a,b,true); self.region=region; self.finish("boundaries",st)
    def sliver(self):
        st=self.time; x0,y0,x1,y1=ARRANGEMENT_B.expected_hole; unit=Polygon(self.gp(x0,y0),self.gp(x1,y0),self.gp(x1,y1),self.gp(x0,y1),fill_color="#FFD84D",fill_opacity=.9,color="#FFD84D")
        self.play(FadeOut(self.bounds),self.camera.frame.animate.scale(.58).move_to(self.gp(6.5,2.5)),run_time=.28)
        self.play(Transform(self.region,unit),run_time=.48); one=big_text("= 1",52,WHITE).next_to(unit,UP,buff=.35); self.play(FadeIn(one),run_time=.18)
        b=self.arrangement(ARRANGEMENT_B); g=self.grid(); self.play(FadeIn(b,g),self.region.animate.set_fill(opacity=.15),self.camera.frame.animate.set(width=config.frame_width).move_to(ORIGIN),run_time=.35); self.play(self.region.animate.set_stroke(width=10),run_time=.2); self.p=b; self.g=g; self.one=one; self.finish("sliver",st)
    def reconstruct(self):
        st=self.time; self.play(FadeOut(self.one,self.region),run_time=.12); self.move(ARRANGEMENT_B,ARRANGEMENT_A,.55); self.move(ARRANGEMENT_A,ARRANGEMENT_B,.55); self.h=self.hole_outline(); self.add(self.h); self.finish("reconstruct",st)
    def final(self):
        st=self.time; title=self.label("ЭТО НЕ ТРЕУГОЛЬНИК",48,"#FFD84D"); sub=big_text("3/8 ≠ 2/5",54,WHITE).to_edge(DOWN,buff=.85)
        j=Dot(self.gp(5,2),color="#FFD84D",radius=.11); self.play(FadeIn(title),GrowFromCenter(sub),GrowFromCenter(j),run_time=.4); self.play(Indicate(j),run_time=.3); self.finish("final",st)
