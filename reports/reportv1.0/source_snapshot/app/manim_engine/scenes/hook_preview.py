import json,os
from pathlib import Path
from manim import *
class HookPreview(Scene):
    def construct(self):
        self.camera.background_color="#07090D"; h=json.loads(Path(os.environ["MCF_HOOK"]).read_text(encoding="utf-8"))
        title=Text(h["on_screen_text"],font_size=38,weight=BOLD,color=WHITE).set_width(6).to_edge(UP,buff=.8)
        seed=Square(1.3,color="#FFD84D",fill_opacity=.75).shift(DOWN*.3)
        self.play(GrowFromCenter(seed),FadeIn(title,shift=DOWN*.2),run_time=.35)
        ring=VGroup(*[Square(1.3,color="#53B8FF",fill_opacity=.65).shift(v) for v in (RIGHT*1.3,UP*1.3,UP*1.3+RIGHT*1.3)])
        ring.shift(DOWN*.3+LEFT*.65); seed.shift(LEFT*.65+DOWN*.65)
        self.play(LaggedStart(*[GrowFromCenter(x) for x in ring],lag_ratio=.12),run_time=.65)
        self.play(VGroup(seed,ring).animate.scale(1.12),rate_func=there_and_back,run_time=.7);self.wait(.7)
