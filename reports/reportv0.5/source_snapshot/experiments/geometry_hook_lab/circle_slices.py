from manim import *
from experiments.geometry_hook_lab.common import *

N=16; R=2.75
def sector_area(): return PI*R*R/N

class CircleSlicesHook(PortraitHook):
    def construct(self):
        sectors=VGroup(*[AnnularSector(inner_radius=0,outer_radius=R,angle=TAU/N,start_angle=i*TAU/N,fill_color=COLORS[i%4],fill_opacity=.95,stroke_color=WHITE2,stroke_width=2) for i in range(N)]).shift(UP*2.4)
        cuts=VGroup(*[Line(UP*2.4,UP*2.4+R*rotate_vector(RIGHT,i*TAU/N),color=WHITE2,stroke_width=1.2) for i in range(N)])
        self.add(sectors,cuts); self.wait(.2); self.play(sectors.animate.scale(.96),run_time=.22); self.remove(cuts)
        targets=[]
        spacing=.39
        for i in range(N):
            target=sectors[i].copy(); target.rotate((PI/2 if i%2==0 else -PI/2)-(i+.5)*TAU/N); target.move_to(LEFT*2.92+RIGHT*i*spacing+DOWN*2.15+UP*(.42 if i%2==0 else -.42)); targets.append(target)
        self.play(*[Transform(sectors[i],targets[i],path_arc=(-.28 if i%2 else .28)) for i in range(N)],run_time=2.1,lag_ratio=.025)
        refs=VGroup(Line(LEFT*3.35+DOWN*.7,RIGHT*3.35+DOWN*.7,color=WHITE2,stroke_width=3),Line(LEFT*3.35+DOWN*3.6,RIGHT*3.35+DOWN*3.6,color=WHITE2,stroke_width=3))
        self.play(Create(refs),run_time=.3); text=title("КРУГ → ПРЯМОУГОЛЬНИК?",48,YELLOW).set_width(7).move_to(UP*5.8); self.play(GrowFromCenter(text),run_time=.28); self.wait(.75)
