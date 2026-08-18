import json, os
from pathlib import Path
from manim import *
from app.content.missing_square import ARRANGEMENT_A, ARRANGEMENT_B, PIECES, arrangement_polygons, discrepancy_region, magnified_discrepancy_points

BG="#07090D"; COLORS={"red":"#FF5A67","blue":"#53B8FF","yellow":"#FFD84D","green":"#65F58B"}
BASE_FRAME_WIDTH=8.0; TARGET_PUZZLE_FRACTION=.88
def screen_scale(frame_width=BASE_FRAME_WIDTH,occupancy=TARGET_PUZZLE_FRACTION): return frame_width*occupancy/13
S=screen_scale(); OFFSET=LEFT*(13*S/2)+DOWN*.8
def txt(s,size=64,color=WHITE): return Text(s,font="Arial",font_size=size,color=color,weight=BOLD)

class MissingSquareShort(MovingCameraScene):
    def gp(self,x,y): return OFFSET+RIGHT*x*S+UP*y*S
    def polygon(self,coords,color,opacity=.96): return Polygon(*[self.gp(x,y) for x,y in coords],fill_color=color,fill_opacity=opacity,stroke_color="#EDF5FF",stroke_width=3)
    def arrangement(self,a):
        ps=arrangement_polygons(a); return VGroup(*[self.polygon(list(ps[n].exterior.coords)[:-1],COLORS[n]) for n in PIECES])
    def grid(self): return VGroup(*[Line(self.gp(x,0),self.gp(x,5),color="#40546A",stroke_width=1.8) for x in range(14)],*[Line(self.gp(0,y),self.gp(13,y),color="#40546A",stroke_width=1.8) for y in range(6)]).set_opacity(.62)
    def finish(self,key,start):
        remain=self.d[key]-(self.time-start)
        if remain>.01:self.wait(remain)
    def move(self,a,b,duration):
        aa={t.piece_id:t for t in a.transforms}; bb={t.piece_id:t for t in b.transforms}
        self.play(*[self.p[i].animate.shift(RIGHT*(bb[n].translation_x-aa[n].translation_x)*S+UP*(bb[n].translation_y-aa[n].translation_y)*S) for i,n in enumerate(PIECES)],run_time=duration,rate_func=smooth)
    def hole_outline(self):
        x0,y0,x1,y1=ARRANGEMENT_B.expected_hole; return Polygon(self.gp(x0,y0),self.gp(x1,y0),self.gp(x1,y1),self.gp(x0,y1),color=WHITE,stroke_width=10,fill_opacity=0)
    def construct(self):
        self.camera.background_color=BG; self.camera.frame.set(width=BASE_FRAME_WIDTH)
        self.base_frame_width=self.camera.frame.get_width(); self.base_frame_height=self.camera.frame.get_height()
        data=json.loads(Path(os.environ["MCF_STORYBOARD"]).read_text(encoding="utf-8")); self.d={s["id"]:s["duration"] for s in data["scenes"]}
        self.g=self.grid(); self.p=self.arrangement(ARRANGEMENT_A); self.add(self.g,self.p)
        st=self.time; self.play(self.camera.frame.animate.scale(.992),run_time=.28); self.finish("assembled",st)
        self.rearrange(); self.hole(); self.same(); self.kink(); self.slopes(); self.boundaries(); self.sliver(); self.reconstruct(); self.final()
    def rearrange(self):
        st=self.time; c=self.p.get_center(); self.play(*[p.animate.shift((p.get_center()-c)*.025) for p in self.p],run_time=.1); self.play(*[p.animate.shift((c-p.get_center())*.025) for p in self.p],run_time=.07); self.move(ARRANGEMENT_A,ARRANGEMENT_B,.95); self.wait(.16); self.finish("rearrange",st)
    def hole(self):
        st=self.time; self.h=self.hole_outline(); self.wait(.15); self.play(Create(self.h),run_time=.18); q=txt("ОТКУДА ДЫРКА?",70,"#FFD84D").set_width(6.8).to_edge(UP,buff=.7); self.play(GrowFromCenter(q),self.h.animate.set_stroke(width=15),run_time=.28); self.q=q; self.finish("hole",st)
    def same(self):
        st=self.time; tag=txt("ТЕ ЖЕ 4 ДЕТАЛИ",66,WHITE).set_width(6.6).to_edge(UP,buff=.7); self.play(ReplacementTransform(self.q,tag),FadeOut(self.h),run_time=.15); self.move(ARRANGEMENT_B,ARRANGEMENT_A,.28); self.move(ARRANGEMENT_A,ARRANGEMENT_B,.28); self.h=self.hole_outline(); self.add(self.h); self.q=tag; self.finish("same",st)
    def kink(self):
        st=self.time; self.play(FadeOut(self.q,self.h),self.p[2:].animate.set_opacity(.25),run_time=.18); j=self.gp(5,2)
        blue=Line(self.gp(0,0),j,color=COLORS["blue"],stroke_width=12); red=Line(j,self.gp(13,5),color=COLORS["red"],stroke_width=12); ref=DashedLine(self.gp(0,0),self.gp(13,5),color=WHITE,stroke_width=3)
        self.play(Create(blue),Create(red),Create(ref),self.camera.frame.animate.scale(.66).move_to(j),run_time=.38); label=txt("ОНА НЕ ПРЯМАЯ",58,"#FFD84D").set_width(5.0).move_to(j+UP*3.65); x20=txt("×20",32,WHITE).next_to(j,UP,buff=.22); dot=Dot(j,color="#FFD84D",radius=.11)
        self.play(FadeIn(label,x20),GrowFromCenter(dot),run_time=.25); self.play(dot.animate.scale(1.6),rate_func=there_and_back,run_time=.25); self.k=VGroup(blue,red,ref,label,x20,dot); self.finish("kink",st)
    def slopes(self):
        st=self.time; self.play(FadeOut(self.k,self.p,self.g),self.camera.frame.animate.set(width=self.base_frame_width).move_to(ORIGIN),run_time=.22)
        red=Polygon(LEFT*3.4+UP*.8,RIGHT*2.5+UP*.8,RIGHT*2.5+UP*3,color=COLORS["red"],fill_opacity=.85); blue=Polygon(LEFT*3+DOWN*2.8,RIGHT*.8+DOWN*2.8,RIGHT*.8+DOWN*1.28,color=COLORS["blue"],fill_opacity=.85)
        guides=VGroup(Line(red.get_left(),red.get_right(),color=WHITE),Line(red.get_right(),red.get_corner(UR),color=WHITE),Line(blue.get_left(),blue.get_right(),color=WHITE),Line(blue.get_right(),blue.get_corner(UR),color=WHITE))
        nums=VGroup(txt("8",40).next_to(red,DOWN),txt("3",40).next_to(red,RIGHT),txt("5",40).next_to(blue,DOWN),txt("2",40).next_to(blue,RIGHT)); eq=txt("3/8  ≠  2/5",82,"#FFD84D").to_edge(DOWN,buff=.65)
        self.play(GrowFromEdge(red,LEFT),GrowFromEdge(blue,LEFT),Create(guides),run_time=.48); self.play(FadeIn(nums),GrowFromCenter(eq),run_time=.3); self.sg=VGroup(red,blue,guides,nums,eq); self.finish("slopes",st)
    def boundaries(self):
        st=self.time; context=self.arrangement(ARRANGEMENT_B).set_opacity(.3); grid=self.grid().set_opacity(.4); self.play(FadeOut(self.sg),FadeIn(context,grid),run_time=.22)
        a=VMobject(color=COLORS["green"],stroke_width=10).set_points_as_corners([self.gp(0,0),self.gp(8,3),self.gp(13,5)]); b=VMobject(color=COLORS["blue"],stroke_width=10).set_points_as_corners([self.gp(0,0),self.gp(5,2),self.gp(13,5)]); region=self.polygon(list(discrepancy_region().exterior.coords)[:-1],"#FFD84D",.78)
        self.play(Create(a),run_time=.28); self.play(Create(b),run_time=.28); self.play(FadeIn(region),run_time=.25); self.wait(.2)
        inset=self.polygon(magnified_discrepancy_points(5),"#FFD84D",.9).move_to(UP*3.55); frame=RoundedRectangle(width=7,height=3.2,corner_radius=.2,color="#8293A6",stroke_width=3).move_to(UP*3.55); callout=Line(self.gp(6.5,2.5),frame.get_bottom(),color="#AAB7C4",stroke_width=2); area=txt("ПЛОЩАДЬ = 1",54).next_to(frame,UP,buff=.2); zoom=txt("×5",28,"#B9C4D0").move_to(frame.get_corner(DR)+UL*.35)
        self.play(Create(frame),Create(callout),FadeIn(inset,area,zoom),run_time=.38); self.play(inset.animate.set_fill(opacity=1),rate_func=there_and_back,run_time=.42); self.bounds=VGroup(a,b,frame,callout,inset,area,zoom); self.context=VGroup(context,grid); self.region=region; self.finish("boundaries",st)
    def sliver(self):
        st=self.time; x0,y0,x1,y1=ARRANGEMENT_B.expected_hole; unit=Polygon(self.gp(x0,y0),self.gp(x1,y0),self.gp(x1,y1),self.gp(x0,y1),fill_color="#FFD84D",fill_opacity=.9,color="#FFD84D")
        self.play(FadeOut(self.bounds,self.context),Transform(self.region,unit),run_time=.38); b=self.arrangement(ARRANGEMENT_B); g=self.grid(); self.play(FadeIn(b,g),self.region.animate.set_fill(opacity=.12),run_time=.28); self.play(self.region.animate.set_stroke(width=13),run_time=.18); self.p=b; self.g=g; self.finish("sliver",st)
    def reconstruct(self):
        st=self.time; self.play(FadeOut(self.region),run_time=.08); self.move(ARRANGEMENT_B,ARRANGEMENT_A,.42); self.move(ARRANGEMENT_A,ARRANGEMENT_B,.42); self.h=self.hole_outline(); self.add(self.h); self.finish("reconstruct",st)
    def final(self):
        st=self.time; title=txt("ЭТО НЕ ТРЕУГОЛЬНИК",68,"#FFD84D").set_width(7.1).to_edge(UP,buff=.58); sub=txt("3/8 ≠ 2/5",76).to_edge(DOWN,buff=.65); j=Dot(self.gp(5,2),color="#FFD84D",radius=.12)
        self.play(FadeIn(title),GrowFromCenter(sub),GrowFromCenter(j),run_time=.35); self.play(Indicate(j),run_time=.25); self.finish("final",st)
