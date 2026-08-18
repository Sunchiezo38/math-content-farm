import json, os
from math import cos, radians, sin
from pathlib import Path
from manim import *
from app.content.missing_square import (ARRANGEMENT_A,ARRANGEMENT_B,PIECES,arrangement_polygons,
    choose_presentation_angle,discrepancy_region,magnified_discrepancy_points)

BG="#07090D"; COLORS={"red":"#FF5A67","blue":"#53B8FF","yellow":"#FFD84D","green":"#65F58B"}
BASE_FRAME_WIDTH=8.0; PRESENTATION_ANGLE, PRESENTATION_SCALE, ROTATED_WIDTH, ROTATED_HEIGHT=choose_presentation_angle()
SCREEN_ANCHOR=LEFT*.35+DOWN*.25; CANONICAL_CENTER=(6.5,2.5)
def txt(s,size=64,color=WHITE): return Text(s,font="Arial",font_size=size,color=color,weight=BOLD)
def presentation_xy(x,y):
    a=radians(PRESENTATION_ANGLE); x-=CANONICAL_CENTER[0]; y-=CANONICAL_CENTER[1]
    return (PRESENTATION_SCALE*(x*cos(a)-y*sin(a))-.35,PRESENTATION_SCALE*(x*sin(a)+y*cos(a))-.25)

class MissingSquareShort(MovingCameraScene):
    def gp(self,x,y):
        sx,sy=presentation_xy(float(x),float(y)); return RIGHT*sx+UP*sy
    def dv(self,x,y): return self.gp(x,y)-self.gp(0,0)
    def polygon(self,coords,color,opacity=.96): return Polygon(*[self.gp(x,y) for x,y in coords],fill_color=color,fill_opacity=opacity,stroke_color="#EDF5FF",stroke_width=3)
    def arrangement(self,a):
        ps=arrangement_polygons(a); return VGroup(*[self.polygon(list(ps[n].exterior.coords)[:-1],COLORS[n]) for n in PIECES])
    def grid(self): return VGroup(*[Line(self.gp(x,0),self.gp(x,5),color="#40546A",stroke_width=1.5) for x in range(14)],*[Line(self.gp(0,y),self.gp(13,y),color="#40546A",stroke_width=1.5) for y in range(6)]).set_opacity(.52)
    def portrait_full_puzzle_camera(self): return self.camera.frame.animate.set(width=self.base_frame_width).move_to(ORIGIN)
    def hole_camera(self): return self.camera.frame.animate.set(width=7.45).move_to(self.gp(8.0,2.4))
    def junction_camera(self): return self.camera.frame.animate.set(width=6.0).move_to(self.gp(5,2))
    def return_to_full_camera(self): return self.portrait_full_puzzle_camera()
    def finish(self,key,start):
        remain=self.d[key]-(self.time-start)
        if remain>.01:self.wait(remain)
    def move(self,a,b,duration):
        aa={t.piece_id:t for t in a.transforms}; bb={t.piece_id:t for t in b.transforms}
        self.play(*[self.p[i].animate.shift(self.dv(bb[n].translation_x-aa[n].translation_x,bb[n].translation_y-aa[n].translation_y)) for i,n in enumerate(PIECES)],run_time=duration,rate_func=smooth)
    def hole_outline(self):
        x0,y0,x1,y1=ARRANGEMENT_B.expected_hole; return Polygon(self.gp(x0,y0),self.gp(x1,y0),self.gp(x1,y1),self.gp(x0,y1),color=WHITE,stroke_width=10,fill_opacity=0)
    def construct(self):
        self.camera.background_color=BG; self.camera.frame.set(width=BASE_FRAME_WIDTH); self.base_frame_width=self.camera.frame.get_width(); self.base_frame_height=self.camera.frame.get_height()
        data=json.loads(Path(os.environ["MCF_STORYBOARD"]).read_text(encoding="utf-8")); self.d={s["id"]:s["duration"] for s in data["scenes"]}
        self.g=self.grid(); self.p=self.arrangement(ARRANGEMENT_A); self.add(self.g,self.p)
        st=self.time; self.play(self.camera.frame.animate.scale(.996),run_time=.2); self.finish("assembled",st)
        self.rearrange(); self.hole(); self.same(); self.kink(); self.slopes(); self.boundaries(); self.sliver(); self.reconstruct(); self.final()
    def rearrange(self):
        st=self.time; c=self.p.get_center(); self.play(*[p.animate.shift((p.get_center()-c)*.018) for p in self.p],run_time=.08); self.play(*[p.animate.shift((c-p.get_center())*.018) for p in self.p],run_time=.05); self.move(ARRANGEMENT_A,ARRANGEMENT_B,.82); self.wait(.12); self.finish("rearrange",st)
    def hole(self):
        st=self.time; self.h=self.hole_outline(); self.wait(.12); self.play(Create(self.h),self.hole_camera(),run_time=.2); q=txt("ОТКУДА ДЫРКА?",64,"#FFD84D").set_width(4.8).move_to(LEFT*1.35+UP*5.5); self.play(GrowFromCenter(q),self.h.animate.set_stroke(width=15),run_time=.24); self.q=q; self.finish("hole",st)
    def same(self):
        st=self.time; tag=txt("ТЕ ЖЕ 4 ДЕТАЛИ",58).set_width(4.6).move_to(LEFT*1.5+UP*5.5); self.play(ReplacementTransform(self.q,tag),FadeOut(self.h),self.return_to_full_camera(),run_time=.12); self.move(ARRANGEMENT_B,ARRANGEMENT_A,.22); self.move(ARRANGEMENT_A,ARRANGEMENT_B,.22); self.h=self.hole_outline(); self.add(self.h); self.q=tag; self.finish("same",st)
    def kink(self):
        st=self.time; self.play(FadeOut(self.q,self.h),self.p[2:].animate.set_opacity(.22),run_time=.14); j=self.gp(5,2); blue=Line(self.gp(0,0),j,color=COLORS["blue"],stroke_width=11); red=Line(j,self.gp(13,5),color=COLORS["red"],stroke_width=11); ref=DashedLine(self.gp(0,0),self.gp(13,5),color=WHITE,stroke_width=3)
        self.play(Create(blue),Create(red),Create(ref),self.junction_camera(),run_time=.34); dot=Dot(j,color="#FFD84D",radius=.1); label=txt("ОНА НЕ ПРЯМАЯ",54,"#FFD84D").set_width(4.7).move_to(LEFT*1.45+UP*5.0)
        lens=Circle(radius=.7,color=WHITE,stroke_width=3).move_to(j); self.play(GrowFromCenter(dot),Create(lens),FadeIn(label),run_time=.22); self.play(lens.animate.scale(1.15),rate_func=there_and_back,run_time=.22); self.k=VGroup(blue,red,ref,dot,lens,label); self.finish("kink",st)
    def slopes(self):
        st=self.time; self.play(FadeOut(self.k),self.return_to_full_camera(),self.p.animate.set_opacity(.42),run_time=.2)
        red_base=Line(self.gp(5,2),self.gp(13,2),color=COLORS["red"],stroke_width=8); red_rise=Line(self.gp(13,2),self.gp(13,5),color=COLORS["red"],stroke_width=8); blue_base=Line(self.gp(0,0),self.gp(5,0),color=COLORS["blue"],stroke_width=8); blue_rise=Line(self.gp(5,0),self.gp(5,2),color=COLORS["blue"],stroke_width=8)
        labels=VGroup(txt("8",40).move_to(red_base.get_center()+RIGHT*.35),txt("3",40).move_to(red_rise.get_center()+RIGHT*.38),txt("5",40).move_to(blue_base.get_center()+LEFT*.35),txt("2",40).move_to(blue_rise.get_center()+LEFT*.38)); eq=txt("3/8 ≠ 2/5",68,"#FFD84D").move_to(RIGHT*1.65+DOWN*5.55)
        guides=VGroup(red_base,red_rise,blue_base,blue_rise); self.play(Create(guides),FadeIn(labels),run_time=.38); self.play(GrowFromCenter(eq),run_time=.22); self.sg=VGroup(guides,labels,eq); self.finish("slopes",st)
    def boundaries(self):
        st=self.time; self.play(FadeOut(self.sg),self.p.animate.set_opacity(.3),run_time=.15); a=VMobject(color=COLORS["green"],stroke_width=10).set_points_as_corners([self.gp(0,0),self.gp(8,3),self.gp(13,5)]); b=VMobject(color=COLORS["blue"],stroke_width=10).set_points_as_corners([self.gp(0,0),self.gp(5,2),self.gp(13,5)]); region=self.polygon(list(discrepancy_region().exterior.coords)[:-1],"#FFD84D",.82)
        self.play(Create(a),run_time=.24); self.play(Create(b),run_time=.24); self.play(FadeIn(region),run_time=.22); self.wait(.16)
        lens_center=LEFT*2.15+UP*4.65; lens=Circle(radius=1.45,color="#AAB7C4",stroke_width=4).move_to(lens_center); inset=self.polygon(magnified_discrepancy_points(5),"#FFD84D",.92).scale(.38).move_to(lens_center); callout=Line(self.gp(6.5,2.5),lens.get_bottom(),color="#AAB7C4",stroke_width=2); area=txt("ПЛОЩАДЬ = 1",48).move_to(LEFT*1.6+UP*6.35)
        self.play(Create(lens),Create(callout),FadeIn(inset,area),run_time=.34); self.play(inset.animate.set_fill(opacity=1),rate_func=there_and_back,run_time=.34); self.bounds=VGroup(a,b,lens,callout,inset,area); self.region=region; self.finish("boundaries",st)
    def sliver(self):
        st=self.time; x0,y0,x1,y1=ARRANGEMENT_B.expected_hole; unit=Polygon(self.gp(x0,y0),self.gp(x1,y0),self.gp(x1,y1),self.gp(x0,y1),fill_color="#FFD84D",fill_opacity=.92,color="#FFD84D")
        self.play(FadeOut(self.bounds),self.region.animate.set_fill(opacity=1),run_time=.2); self.play(Transform(self.region,unit,path_arc=-.55),run_time=.58); self.play(self.p.animate.set_opacity(1),self.region.animate.set_fill(opacity=.12).set_stroke(width=13),run_time=.24); self.finish("sliver",st)
    def reconstruct(self):
        st=self.time; self.play(FadeOut(self.region),run_time=.06); self.move(ARRANGEMENT_B,ARRANGEMENT_A,.38); self.move(ARRANGEMENT_A,ARRANGEMENT_B,.38); self.h=self.hole_outline(); self.add(self.h); self.finish("reconstruct",st)
    def final(self):
        st=self.time; title=txt("ЭТО НЕ\nТРЕУГОЛЬНИК",66,"#FFD84D").set_width(4.6).move_to(LEFT*1.55+UP*5.45); ratio=txt("3/8 ≠ 2/5",62).move_to(RIGHT*1.8+DOWN*5.65); j=Dot(self.gp(5,2),color="#FFD84D",radius=.12)
        self.play(FadeIn(title),GrowFromCenter(ratio),GrowFromCenter(j),run_time=.3); self.play(Indicate(j),run_time=.22); self.finish("final",st)
