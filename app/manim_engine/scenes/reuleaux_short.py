from math import cos, pi, sin
import numpy as np
from manim import *

from app.manim_engine.reuleaux_geometry import ARC_SPECS, SIDE, VERTICES, active_support_pair, arc_angles, support_corrected

BG="#07090D"; BLUE="#53B8FF"; YELLOW="#FFD84D"; WHITE2="#E8EDF5"; CYAN="#68F5D2"; SCALE=3.05
config.frame_width=8.0; config.frame_height=8.0*16/9


def headline(text, size=48):
    mob=Text(text,font="Arial",font_size=size,weight=BOLD,color=YELLOW)
    if mob.width>5.8: mob.set_width(5.8)
    return mob


def transformed_vertices(theta,shift):
    matrix=np.array([[cos(theta),-sin(theta)],[sin(theta),cos(theta)]])
    points=VERTICES@matrix.T*SCALE; points[:,0]+=shift
    return points


def transformed_arc(index,theta,shift,color=WHITE2,width=5,opacity=1):
    center,_,_=ARC_SPECS[index]; start,delta=arc_angles(ARC_SPECS[index])
    raw=np.array([VERTICES[center]+SIDE*np.array([cos(a),sin(a)]) for a in np.linspace(start,start+delta,120)])
    matrix=np.array([[cos(theta),-sin(theta)],[sin(theta),cos(theta)]])
    points=raw@matrix.T*SCALE; points[:,0]+=shift
    return VMobject(color=color,stroke_width=width,stroke_opacity=opacity).set_points_as_corners([RIGHT*x+UP*y for x,y in points])


class ReuleauxShort(Scene):
    def construct(self):
        self.camera.background_color=BG; angle=ValueTracker(0.0)
        rails=VGroup(Line(LEFT*3.05+DOWN*5.6,LEFT*3.05+UP*5.6,color=WHITE2,stroke_width=7),Line(RIGHT*3.05+DOWN*5.6,RIGHT*3.05+UP*5.6,color=WHITE2,stroke_width=7))

        def state(): return support_corrected(angle.get_value(),SCALE,540)
        def hero(opacity=.92):
            points,_,_,_=state(); mob=VMobject(fill_color=BLUE,fill_opacity=opacity,stroke_color=WHITE2,stroke_width=5)
            return mob.set_points_as_corners([RIGHT*x+UP*y for x,y in points]+[RIGHT*points[0,0]+UP*points[0,1]])
        def contacts():
            _,_,left,right=state()
            return VGroup(Dot(RIGHT*left[0]+UP*left[1],radius=.095,color=YELLOW),Dot(RIGHT*right[0]+UP*right[1],radius=.095,color=YELLOW))
        hero_m=always_redraw(hero); contact_m=always_redraw(contacts)
        self.add(rails,hero_m,contact_m)

        # Beat 1, 0.00–1.35: immediate paradox motion; first 0.20 s is text-free.
        not_circle=headline("ЭТО НЕ КРУГ",54).move_to(UP*5.72)
        self.play(angle.animate.set_value(pi/12),run_time=.20,rate_func=linear)
        self.play(angle.animate.set_value(4*pi/9),FadeIn(not_circle,shift=DOWN*.15),run_time=.75,rate_func=linear)
        self.play(angle.animate.set_value(5*pi/9),FadeOut(not_circle),run_time=.40,rate_func=linear)

        # Beat 2, 1.35–2.35: fixed rail span is explicit while the object continues.
        bracket=DoubleArrow(LEFT*3.0+DOWN*5.0,RIGHT*3.0+DOWN*5.0,color=CYAN,stroke_width=5,buff=0,tip_length=.18)
        width_text=headline("ШИРИНА НЕ МЕНЯЕТСЯ",43).move_to(UP*5.72)
        self.play(angle.animate.set_value(3*pi/4),GrowFromCenter(bracket),FadeIn(width_text),run_time=.70,rate_func=linear)
        self.play(angle.animate.set_value(5*pi/6),FadeOut(width_text,bracket),run_time=.30,rate_func=linear)

        # Beat 3, 2.35–3.75: fast rhythmic reveal of the true equal-radius construction.
        theta=5*pi/6; _,shift,_,_=support_corrected(theta,SCALE,720); verts=transformed_vertices(theta,shift)
        ghost=hero(.17).set_stroke(opacity=.30); skeleton=Polygon(*[RIGHT*x+UP*y for x,y in verts],color=CYAN,stroke_width=4,fill_opacity=0)
        vertices=VGroup(*[Dot(RIGHT*x+UP*y,radius=.075,color=WHITE2) for x,y in verts]); arcs=VGroup(*[transformed_arc(i,theta,shift) for i in range(3)])
        self.remove(hero_m); self.add(ghost)
        self.play(Create(skeleton),LaggedStart(*[GrowFromCenter(d) for d in vertices],lag_ratio=.12),run_time=.50)
        for i in range(3):
            self.play(vertices[ARC_SPECS[i][0]].animate.set_color(YELLOW).scale(1.35),Create(arcs[i]),run_time=.25)
            vertices[ARC_SPECS[i][0]].set_color(WHITE2).scale(1/1.35)
        guide=Line(RIGHT*verts[0,0]+UP*verts[0,1],RIGHT*verts[1,0]+UP*verts[1,1],color=YELLOW,stroke_width=4)
        s0=Text("s",font="Arial",font_size=34,color=YELLOW).next_to(guide,UP,buff=.08)
        self.play(Create(guide),FadeIn(s0),run_time=.15)

        # Beat 4, 3.75–6.55: the causal support pair rotates and switches center twice.
        self.remove(ghost,skeleton,guide,s0,*vertices,*arcs); angle.set_value(5*pi/6); contact_m.set_opacity(.65)
        def proof():
            theta=angle.get_value(); _,shift,_,_=support_corrected(theta,SCALE,720); verts=transformed_vertices(theta,shift); pair=active_support_pair(theta,SCALE)
            base=hero(.13).set_stroke(opacity=.20)
            tri=Polygon(*[RIGHT*x+UP*y for x,y in verts],color=WHITE2,stroke_width=3,stroke_opacity=.22,fill_opacity=0)
            dim_arcs=VGroup(*[transformed_arc(i,theta,shift,color=WHITE2,width=4,opacity=.12) for i in range(3)])
            dots=VGroup(*[Dot(RIGHT*x+UP*y,radius=.055,color=WHITE2,fill_opacity=.28) for x,y in verts])
            active_arc=transformed_arc(pair["opposite_arc_index"],theta,shift,color=CYAN,width=9)
            v=pair["vertex_point"]; q=pair["opposite_contact_point"]
            center=Dot(RIGHT*v[0]+UP*v[1],radius=.145,color=YELLOW); endpoint=Dot(RIGHT*q[0]+UP*q[1],radius=.115,color=YELLOW)
            radius=Line(RIGHT*v[0]+UP*v[1],RIGHT*q[0]+UP*q[1],color=YELLOW,stroke_width=8)
            label=Text("s",font="Arial",font_size=38,color=YELLOW).next_to(radius,UP,buff=.10)
            return VGroup(base,tri,dim_arcs,dots,active_arc,radius,center,endpoint,label)
        proof_m=always_redraw(proof); self.add(proof_m)
        self.play(angle.animate.set_value(29*pi/18),run_time=2.80,rate_func=linear)

        # Beat 5, 6.55–10.20: remove scaffolding, accelerate, and restore loop state.
        self.remove(proof_m); contact_m.set_opacity(1); self.add(hero_m)
        self.play(angle.animate.set_value(5*pi/2),run_time=1.20,rate_func=linear)
        final=headline("НЕ КРУГ.\nНО ШИРИНА ПОСТОЯННА.",43).set_line_spacing(.85).move_to(UP*5.6)
        self.play(angle.animate.set_value(65*pi/18),FadeIn(final),run_time=1.50,rate_func=linear)
        self.play(angle.animate.set_value(23*pi/6),FadeOut(final),run_time=.60,rate_func=linear)
        self.play(angle.animate.set_value(4*pi),run_time=.35,rate_func=linear)
