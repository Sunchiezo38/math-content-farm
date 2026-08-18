from manim import *
from experiments.geometry_hook_lab.common import *

A=3;B=4;C=5;OUTER=7
def triangle_area(): return A*B/2
def leftover_areas(): return OUTER*OUTER-4*triangle_area(),A*A+B*B

ARR1=[[(0,0),(3,0),(0,4)],[(3,0),(7,0),(7,3)],[(7,3),(7,7),(4,7)],[(4,7),(0,7),(0,4)]]
ARR2=[[(0,4),(4,4),(0,7)],[(0,7),(4,4),(4,7)],[(4,0),(7,0),(4,4)],[(7,0),(7,4),(4,4)]]

class PythagoreanHook(PortraitHook):
    def p(self,pts,color):
        s=.91;off=LEFT*3.185+DOWN*2.55
        return Polygon(*[off+RIGHT*x*s+UP*y*s for x,y in pts],fill_color=color,fill_opacity=.96,stroke_color=WHITE2,stroke_width=3)
    def construct(self):
        off=LEFT*3.185+DOWN*2.55; box=Square(6.37,color=WHITE2,stroke_width=5).move_to(off+RIGHT*3.5*.91+UP*3.5*.91)
        tris=VGroup(*[self.p(pts,COLORS[i]) for i,pts in enumerate(ARR1)]); center=self.p([(3,0),(7,3),(4,7),(0,4)],YELLOW).set_fill("#111827",1);c2=title("c²",72,YELLOW).move_to(center)
        self.add(box,tris,center,c2);self.wait(.25)
        targets=[self.p(pts,COLORS[i]) for i,pts in enumerate(ARR2)];self.play(FadeOut(center,c2),*[Transform(tris[i],targets[i],path_arc=.25*(-1 if i%2 else 1)) for i in range(4)],run_time=1.8)
        a2=self.p([(4,4),(7,4),(7,7),(4,7)],YELLOW).set_fill("#111827",1);b2=self.p([(0,0),(4,0),(4,4),(0,4)],YELLOW).set_fill("#111827",1);la=title("a²",58,YELLOW).move_to(a2);lb=title("b²",58,YELLOW).move_to(b2)
        self.play(GrowFromCenter(a2),GrowFromCenter(b2),FadeIn(la,lb),run_time=.38);eq=title("a² + b² = c²",66,WHITE2).to_edge(DOWN,buff=.7);self.play(GrowFromCenter(eq),run_time=.32);self.wait(.75)
