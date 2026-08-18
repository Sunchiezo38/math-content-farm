from math import cos, pi, sin
import numpy as np
from manim import *

from app.manim_engine.reuleaux_geometry import ARC_SPECS, SIDE, VERTICES, arc_angles, support_corrected

BG="#07090D"; BLUE="#53B8FF"; YELLOW="#FFD84D"; WHITE2="#E8EDF5"; CYAN="#68F5D2"; SCALE=3.05
config.frame_width=8.0
config.frame_height=8.0*16/9


def headline(text, size=48):
    mob=Text(text, font="Arial", font_size=size, weight=BOLD, color=YELLOW)
    if mob.width > 5.8: mob.set_width(5.8)
    return mob


class ReuleauxShort(Scene):
    def construct(self):
        self.camera.background_color=BG
        angle=ValueTracker(0.0)
        rails=VGroup(Line(LEFT*3.05+DOWN*5.6, LEFT*3.05+UP*5.6, color=WHITE2, stroke_width=7), Line(RIGHT*3.05+DOWN*5.6, RIGHT*3.05+UP*5.6, color=WHITE2, stroke_width=7))

        def state(): return support_corrected(angle.get_value(), SCALE, 540)
        def hero():
            p,_,_,_=state(); mob=VMobject(fill_color=BLUE, fill_opacity=.92, stroke_color=WHITE2, stroke_width=5)
            mob.set_points_as_corners([RIGHT*x+UP*y for x,y in p]+[RIGHT*p[0,0]+UP*p[0,1]])
            return mob
        def contacts():
            _,_,left,right=state()
            return VGroup(Dot(RIGHT*left[0]+UP*left[1], radius=.12, color=YELLOW), Dot(RIGHT*right[0]+UP*right[1], radius=.12, color=YELLOW))
        hero_m=always_redraw(hero); contact_m=always_redraw(contacts)
        self.add(rails, hero_m, contact_m)

        # 0.00–1.55: the paradox is already visible on frame zero.
        not_circle=headline("ЭТО НЕ КРУГ", 54).move_to(UP*5.72)
        self.play(angle.animate.set_value(pi/6), run_time=.25, rate_func=linear)
        self.play(angle.animate.set_value(2*pi/3), FadeIn(not_circle, shift=DOWN*.2), run_time=.90, rate_func=linear)
        self.play(angle.animate.set_value(pi), FadeOut(not_circle, shift=UP*.15), run_time=.40, rate_func=linear)

        # 1.55–2.75: fixed bracket and continuously moving contacts.
        bracket=DoubleArrow(LEFT*3.0+DOWN*5.0, RIGHT*3.0+DOWN*5.0, color=CYAN, stroke_width=5, buff=0, tip_length=.18)
        width_text=headline("ШИРИНА НЕ МЕНЯЕТСЯ", 43).move_to(UP*5.72)
        self.play(angle.animate.set_value(4*pi/3), GrowFromCenter(bracket), FadeIn(width_text), run_time=.85, rate_func=linear)
        self.play(angle.animate.set_value(3*pi/2), FadeOut(width_text), run_time=.35, rate_func=linear)

        # 2.75–3.75: reveal the canonical equilateral triangle without a cut.
        theta=3*pi/2
        _,shift,_,_=support_corrected(theta, SCALE, 720)
        rot=np.array([[cos(theta),-sin(theta)],[sin(theta),cos(theta)]])
        verts=VERTICES@rot.T*SCALE; verts[:,0]+=shift
        skeleton=Polygon(*[RIGHT*x+UP*y for x,y in verts], color=CYAN, stroke_width=5, fill_opacity=0)
        vertex_dots=VGroup(*[Dot(RIGHT*x+UP*y, radius=.105, color=YELLOW) for x,y in verts])
        ghost=hero().set_fill(opacity=.18).set_stroke(opacity=.35)
        self.remove(hero_m); self.add(ghost)
        self.play(FadeOut(bracket), Create(skeleton), LaggedStart(*[GrowFromCenter(d) for d in vertex_dots], lag_ratio=.15), run_time=1.0)

        # 3.75–5.45: each true circular arc is drawn from its true center.
        arcs=VGroup(); guides=VGroup()
        for spec in ARC_SPECS:
            c,i,_=spec; start,delta=arc_angles(spec)
            raw=[]
            for a in np.linspace(start,start+delta,100): raw.append(VERTICES[c]+SIDE*np.array([cos(a),sin(a)]))
            q=np.asarray(raw)@rot.T*SCALE; q[:,0]+=shift
            arc=VMobject(color=WHITE2, stroke_width=8).set_points_as_corners([RIGHT*x+UP*y for x,y in q])
            guide=Line(RIGHT*verts[c,0]+UP*verts[c,1], RIGHT*verts[i,0]+UP*verts[i,1], color=YELLOW, stroke_width=5)
            arcs.add(arc); guides.add(guide)
        for i in range(3):
            self.play(Indicate(vertex_dots[ARC_SPECS[i][0]], color=YELLOW), Create(guides[i]), Create(arcs[i]), run_time=.5)
        self.play(FadeOut(guides), run_time=.2)

        # 5.45–7.15: one radius spans the fixed support width, then the role switches.
        radius=Line(LEFT*3.05, RIGHT*3.05, color=YELLOW, stroke_width=8)
        s_label=headline("ОДИН РАДИУС", 42).next_to(radius, UP, buff=.28)
        self.play(GrowFromCenter(radius), FadeIn(s_label), run_time=.45)
        self.play(Indicate(vertex_dots, color=YELLOW), arcs.animate.set_color(CYAN), run_time=.55)
        self.play(FadeOut(radius,s_label,skeleton,vertex_dots,arcs,ghost), run_time=.30)
        angle.set_value(3*pi/2); self.add(hero_m)
        self.play(angle.animate.set_value(13*pi/6), run_time=.40, rate_func=linear)

        # 7.15–9.65: return to lively support-correct motion.
        payoff=headline("ВОТ ПОЧЕМУ", 52).move_to(UP*5.72)
        self.play(angle.animate.set_value(19*pi/6), FadeIn(payoff), run_time=1.75, rate_func=linear)
        self.play(angle.animate.set_value(7*pi/2), FadeOut(payoff), run_time=.75, rate_func=linear)

        # 9.65–11.40: finish at an equivalent boundary state modulo 120°; clear text before end.
        final=headline("НЕ КРУГ.\nНО ШИРИНА ПОСТОЯННА.", 43).set_line_spacing(.85).move_to(UP*5.6)
        self.play(angle.animate.set_value(23*pi/6), FadeIn(final), run_time=1.05, rate_func=linear)
        self.play(angle.animate.set_value(47*pi/12), FadeOut(final), run_time=.45, rate_func=linear)
        self.play(angle.animate.set_value(4*pi), run_time=.25, rate_func=linear)
