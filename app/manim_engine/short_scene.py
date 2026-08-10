from manim import *
from app.manim_engine.components import big_text, glowing_gap, safe_frame


class MathShort(Scene):
    def construct(self):
        self.camera.background_color = "#07090D"
        debug = bool(self.renderer.file_writer.output_name and "debug" in self.renderer.file_writer.output_name)
        if debug:
            self.add(safe_frame())
        left = big_text("0.999...", 70, BLUE_B).shift(LEFT*1.6)
        right = big_text("1", 86, YELLOW).shift(RIGHT*1.6)
        gap = glowing_gap()
        self.play(GrowFromCenter(left), GrowFromCenter(right), FadeIn(gap), run_time=.7)
        label = big_text("ЗАЗОР?", 38, YELLOW).next_to(gap, UP, buff=.4)
        self.play(gap.animate.scale(1.8), FadeIn(label), run_time=.6)
        self.wait(1.7)
        question = big_text("Найди число между ними", 42).move_to(DOWN*2)
        self.play(Write(question), gap.animate.scale(.35), run_time=.6)
        self.wait(1.5)
        self.play(FadeOut(VGroup(left, right, gap, label, question)), run_time=.4)

        eq1 = big_text("x = 0.999...", 65, BLUE_B)
        eq2 = big_text("10x = 9.999...", 65, BLUE_B)
        self.play(Write(eq1), run_time=.7); self.wait(.8)
        self.play(Transform(eq1, eq2), run_time=.8); self.wait(.8)
        pair = VGroup(big_text("10x = 9.999...", 54), big_text("−  x = 0.999...", 54)).arrange(DOWN, aligned_edge=LEFT).move_to(ORIGIN)
        line = Line(pair.get_left()+DOWN*1.1, pair.get_right()+DOWN*1.1, color=YELLOW)
        self.play(ReplacementTransform(eq1, pair), Create(line), run_time=.8); self.wait(1.2)
        result = big_text("9x = 9", 78, YELLOW).move_to(DOWN*2)
        self.play(Write(result), run_time=.6); self.wait(1)
        final_x = big_text("x = 1", 98, GREEN)
        self.play(FadeOut(pair), FadeOut(line), Transform(result, final_x), run_time=.8); self.wait(1.5)
        self.play(FadeOut(result), run_time=.4)

        axis = NumberLine(x_range=[0.998, 1.001, .001], length=5.2, include_numbers=False, color=GRAY)
        point_a = Dot(axis.n2p(.999), color=BLUE_B); point_b = Dot(axis.n2p(1), color=YELLOW)
        labels = VGroup(big_text("0.999...", 36, BLUE_B).next_to(point_a, UP), big_text("1", 42, YELLOW).next_to(point_b, UP))
        self.play(Create(axis), FadeIn(point_a, point_b, labels), run_time=.7)
        self.play(point_a.animate.move_to(point_b), labels[0].animate.move_to(labels[1]), run_time=1.2)
        reveal = big_text("0.999... = 1", 76, GREEN).shift(DOWN*2.2)
        self.play(Write(reveal), Flash(point_b, color=GREEN), run_time=.7)
        self.wait(2.3)

