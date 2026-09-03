import json,os
from pathlib import Path
from manim import *

COLORS=["#FFD84D","#53B8FF","#68F5D2","#FF7A90"]
def grid(n,size=.72):
    return VGroup(*[Square(size,color=COLORS[max(x,y)],fill_color=COLORS[max(x,y)],fill_opacity=.7).move_to([(x-(n-1)/2)*size,(y-(n-1)/2)*size-.1,0]) for y in range(n) for x in range(n)])

class HookPreview(Scene):
    def construct(self):
        self.camera.background_color="#07090D";h=json.loads(Path(os.environ["MCF_HOOK"]).read_text(encoding="utf-8"));a=h["archetype"]
        title=Text(h["on_screen_text"],font_size=34,weight=BOLD,color=WHITE).set_width(6).to_edge(UP,buff=.65)
        if a=="CONTRADICTION":
            nums=VGroup(*[Text(x,font_size=58,color=c) for x,c in zip(("1","3","5","7"),COLORS)]).arrange(RIGHT,buff=.55).shift(DOWN*.2);self.play(LaggedStart(*[FadeIn(x,shift=UP) for x in nums]),run_time=.6);self.play(Transform(nums,grid(4)),run_time=.9)
        elif a=="QUESTION":
            hero=grid(4);self.play(FadeIn(hero),run_time=.25);self.play(hero.animate.arrange_in_grid(4,4,buff=.16),run_time=.8);self.play(FadeIn(title),run_time=.25)
        elif a=="HIDDEN_MECHANISM":
            hero=grid(4);latest=VGroup(*[hero[i] for i in range(len(hero)) if i//4==3 or i%4==3]);self.add(hero);self.play(latest.animate.set_fill(opacity=1).scale(1.08),rate_func=there_and_back,run_time=1.2);self.play(FadeIn(Text("7",font_size=70,color=COLORS[3]).next_to(hero,RIGHT)),run_time=.3)
        elif a=="PATTERN_PAYOFF":
            hero=grid(1);self.add(hero)
            for n in (2,3,4): new=grid(n);self.play(ReplacementTransform(hero,new),run_time=.38);hero=new
            self.play(FadeIn(title),run_time=.25)
        else:
            hero=grid(4);parts=list(hero);self.remove(hero)
            for i,p in enumerate(parts): p.shift((LEFT if i%2 else RIGHT)*4+DOWN*(i%3))
            self.play(LaggedStart(*[p.animate.move_to(grid(4)[i]) for i,p in enumerate(parts)],lag_ratio=.025),run_time=1.15);self.add(*parts);self.play(FadeIn(title),run_time=.25)
        if a not in {"QUESTION","PATTERN_PAYOFF","IMPOSSIBLE_MOTION"}: self.play(FadeIn(title),run_time=.2)
        self.wait(.65)
