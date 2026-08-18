from manim import *
from experiments.geometry_hook_lab.common import *

A=3;B=4;C=5;OUTER=7
def triangle_area(): return A*B/2
def leftover_areas(): return OUTER*OUTER-4*triangle_area(),A*A+B*B

class PythagoreanHook(PortraitHook):
    def tri(self,color): return Polygon(ORIGIN,RIGHT*3,UP*4,fill_color=color,fill_opacity=.96,stroke_color=WHITE2,stroke_width=3)
    def construct(self):
        box=Square(6.8,color=WHITE2,stroke_width=5).shift(UP*.65)
        base=[self.tri(COLORS[i]).scale(.97) for i in range(4)]
        starts=[LEFT*3.4+DOWN*2.75,RIGHT*3.4+DOWN*2.75,RIGHT*3.4+UP*4.05,LEFT*3.4+UP*4.05]
        angles=[0,PI/2,PI,3*PI/2]
        for t,p,a in zip(base,starts,angles):t.rotate(a).move_to(p)
        tris=VGroup(*base); center=Square(3.35,color=YELLOW,fill_color="#111827",fill_opacity=1,stroke_width=6).shift(UP*.65); c2=title("c²",72,YELLOW).move_to(center)
        self.add(box,tris,center,c2);self.wait(.25)
        targets=[LEFT*2.3+UP*2.7,RIGHT*2.45+UP*2.8,RIGHT*2.4+DOWN*1.5,LEFT*2.45+DOWN*1.45]
        target_angles=[PI/2,PI,3*PI/2,0]
        self.play(FadeOut(center,c2),*[t.animate.rotate(target_angles[i]-angles[i]).move_to(targets[i]) for i,t in enumerate(tris)],run_time=1.85)
        a2=Square(2.35,color=YELLOW,fill_color="#111827",fill_opacity=1,stroke_width=5).move_to(LEFT*1.75+DOWN*1.55);b2=Square(3.15,color=YELLOW,fill_color="#111827",fill_opacity=1,stroke_width=5).move_to(RIGHT*1.55+UP*2.05)
        la=title("a²",58,YELLOW).move_to(a2);lb=title("b²",58,YELLOW).move_to(b2);self.play(GrowFromCenter(a2),GrowFromCenter(b2),FadeIn(la,lb),run_time=.38)
        eq=title("a² + b² = c²",66,WHITE2).to_edge(DOWN,buff=.7);self.play(GrowFromCenter(eq),run_time=.32);self.wait(.75)
