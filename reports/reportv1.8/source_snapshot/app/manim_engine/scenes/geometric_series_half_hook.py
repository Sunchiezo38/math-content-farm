import json,os
from pathlib import Path
from manim import *

COLORS=["#FFD84D","#53B8FF","#68F5D2","#FF7A90"]
class GeometricSeriesHalfHook(Scene):
    def construct(self):
        self.camera.background_color="#07090D";h=json.loads(Path(os.environ["MCF_HOOK"]).read_text(encoding="utf-8"));a=h["archetype"]
        outline=Square(4.4,color=WHITE,stroke_width=6).shift(DOWN*.15);self.add(outline)
        title=Text(h["on_screen_text"],font_size=31,weight=BOLD).set_width(6).to_edge(UP,buff=.5)
        badges={"CONTRADICTION":("∞",LEFT*2.2+DOWN*2.8),"IMPOSSIBLE_MOTION":("→",RIGHT*2.2+DOWN*2.8),"QUESTION":("?",LEFT*2.2+UP*2.25),"HIDDEN_MECHANISM":("½",RIGHT*2.2+UP*2.25),"PATTERN_PAYOFF":("= 1",DOWN*2.8)}
        badge_text,badge_position=badges[a];badge=Text(badge_text,font_size=58,weight=BOLD,color=COLORS[list(badges).index(a)%len(COLORS)]).move_to(badge_position);self.add(badge)
        widths=[2.2,1.1,.55,.275];left=-2.2;parts=[]
        for i,w in enumerate(widths):
            r=Rectangle(width=w,height=4.4,stroke_width=2,stroke_color="#07090D",fill_color=COLORS[i],fill_opacity=.85).move_to([left+w/2,-.15,0]);left+=w;parts.append(r)
        if a=="CONTRADICTION": self.play(LaggedStart(*[GrowFromEdge(p,LEFT) for p in parts],lag_ratio=.18),run_time=1.2)
        elif a=="IMPOSSIBLE_MOTION": self.play(*[FadeIn(p,shift=LEFT*(i+1)) for i,p in enumerate(parts)],run_time=1.0)
        elif a=="QUESTION": self.play(GrowFromEdge(parts[0],LEFT),run_time=.45);self.play(FadeIn(title),run_time=.25)
        elif a=="HIDDEN_MECHANISM": self.add(*parts[:2]);self.play(ShowPassingFlash(SurroundingRectangle(VGroup(*parts[:2]),color=COLORS[2])),FadeIn(parts[2]),run_time=.8)
        else: self.play(Succession(*[FadeIn(p,scale=.7,run_time=.25) for p in parts]),run_time=1.0)
        if title not in self.mobjects:self.play(FadeIn(title),run_time=.2)
        self.wait(.65)
