from manim import *


def big_text(value: str, size=64, color=WHITE):
    return Text(value, font_size=size, color=color, weight=BOLD)


def glowing_gap():
    return VGroup(*[Dot(radius=0.04 + i*0.025, color=YELLOW, fill_opacity=0.8/(i+1)) for i in range(5)])


def safe_frame():
    return Rectangle(width=5.6, height=9.4, color=RED, stroke_opacity=0.45)

