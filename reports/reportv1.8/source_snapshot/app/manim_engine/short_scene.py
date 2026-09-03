import json
import os
from pathlib import Path

from manim import *

from app.manim_engine.components import big_text, safe_frame


BG = "#07090D"
BLUE = "#53B8FF"
CYAN = "#68F5D2"
YELLOW = "#FFD84D"
GREEN = "#65F58B"
MUTED = "#667085"


class MathShort(MovingCameraScene):
    def construct(self):
        self.camera.background_color = BG
        self.durations = self._durations()
        if "debug" in str(self.renderer.file_writer.output_name or ""):
            self.add(safe_frame())
        self.hook()
        self.challenge()
        self.algebra()
        self.cancellation()
        self.payoff()

    def _durations(self):
        defaults = {"hook": 3.4, "challenge": 2.6, "algebra_a": 5.3, "algebra_b": 4.8, "payoff": 4.3}
        path = os.getenv("MCF_STORYBOARD")
        if not path:
            return defaults
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        return {scene["id"]: scene["duration"] for scene in data["scenes"]}

    def _finish(self, scene_id, started, minimum=0.05):
        remaining = self.durations[scene_id] - (self.time - started)
        if remaining > minimum:
            self.wait(remaining)

    def hook(self):
        started = self.time
        eyebrow = big_text("ГДЕ ЗАЗОР?", 42, YELLOW).to_edge(UP, buff=1.05)
        left = big_text("0.999...", 94, BLUE).shift(LEFT * 1.65 + UP * 0.3)
        right = big_text("1", 118, YELLOW).shift(RIGHT * 2.25 + UP * 0.3)
        gap_line = Line(left.get_right() + RIGHT * 0.2, right.get_left() + LEFT * 0.2, color=YELLOW, stroke_width=8)
        gap_line.set_stroke(opacity=0.75)
        question = big_text("?", 72, YELLOW).next_to(gap_line, UP, buff=0.28)
        bracket = BraceBetweenPoints(gap_line.get_start(), gap_line.get_end(), direction=DOWN, color=YELLOW)
        self.play(FadeIn(eyebrow, shift=DOWN * 0.25), GrowFromCenter(left), GrowFromCenter(right), run_time=0.55)
        self.play(Create(gap_line), GrowFromCenter(bracket), FadeIn(question), run_time=0.4)
        self.play(gap_line.animate.set_stroke(width=16, opacity=1), question.animate.scale(1.18), rate_func=there_and_back, run_time=0.7)
        self.hook_group = VGroup(eyebrow, left, right, gap_line, question, bracket)
        self.hook_gap = gap_line
        self._finish("hook", started)

    def challenge(self):
        started = self.time
        self.play(
            self.camera.frame.animate.scale(0.32).move_to(self.hook_gap),
            FadeOut(self.hook_group[0]),
            run_time=0.65,
        )
        probe = Circle(radius=0.32, color=CYAN, stroke_width=8).move_to(self.hook_gap)
        prompt = big_text("ЧИСЛО МЕЖДУ НИМИ?", 20, CYAN).next_to(probe, UP, buff=0.18)
        cross = VGroup(
            Line(UL, DR, color=YELLOW, stroke_width=10),
            Line(DL, UR, color=YELLOW, stroke_width=10),
        ).scale(0.18).move_to(probe)
        self.play(Create(probe), FadeIn(prompt), run_time=0.35)
        self.play(Rotate(probe, angle=TAU), self.hook_gap.animate.scale(0.08), run_time=0.65)
        self.play(GrowFromCenter(cross), Flash(cross, color=YELLOW, flash_radius=0.4), run_time=0.35)
        self.challenge_group = VGroup(self.hook_group, probe, prompt, cross)
        self._finish("challenge", started)

    def algebra(self):
        started = self.time
        self.play(self.camera.frame.animate.set(width=config.frame_width).move_to(ORIGIN), FadeOut(self.challenge_group), run_time=0.55)
        mode = big_text("АЛГЕБРА", 40, CYAN).to_edge(UP, buff=0.9)
        card = RoundedRectangle(corner_radius=0.22, width=6.3, height=3.0, color=BLUE, fill_color="#101A26", fill_opacity=0.92, stroke_width=3).shift(UP * 0.45)
        eq = big_text("x = 0.999...", 82, WHITE).move_to(card)
        times_ten = big_text("× 10", 48, YELLOW).next_to(card, DOWN, buff=0.45)
        self.play(FadeIn(card, scale=0.94), FadeIn(mode), Write(eq), run_time=0.65)
        self.play(FadeIn(times_ten, shift=UP * 0.2), run_time=0.3)
        shifted = big_text("10x = 9.999...", 76, WHITE).move_to(card)
        dot = Dot(radius=0.07, color=YELLOW).move_to(eq.get_center() + LEFT * 0.08)
        arrow = Arrow(LEFT * 0.4, RIGHT * 0.4, color=YELLOW, stroke_width=8).next_to(eq, DOWN, buff=0.35)
        self.play(FadeIn(dot), GrowArrow(arrow), run_time=0.3)
        self.play(TransformMatchingShapes(eq, shifted), dot.animate.shift(LEFT * 0.55), run_time=0.75)
        shift_label = big_text("ЗАПЯТАЯ СДВИНУЛАСЬ", 32, YELLOW).next_to(card, DOWN, buff=0.42)
        self.play(FadeOut(times_ten, arrow, dot), FadeIn(shift_label), run_time=0.35)
        self.algebra_group = VGroup(mode, card, shifted, shift_label)
        self._finish("algebra_a", started)

    def cancellation(self):
        started = self.time
        top_head = big_text("10x = 9", 68, WHITE)
        top_tail = big_text(".999...", 68, CYAN)
        bottom_head = big_text("−  x = 0", 68, WHITE)
        bottom_tail = big_text(".999...", 68, CYAN)
        top = VGroup(top_head, top_tail).arrange(RIGHT, buff=0.02)
        bottom = VGroup(bottom_head, bottom_tail).arrange(RIGHT, buff=0.02)
        pair = VGroup(top, bottom).arrange(DOWN, aligned_edge=LEFT, buff=0.5).shift(UP * 0.55)
        rule = Line(pair.get_left() + DOWN * 0.75, pair.get_right() + DOWN * 0.75, color=YELLOW, stroke_width=6)
        self.play(FadeOut(self.algebra_group), run_time=0.2)
        self.play(FadeIn(pair), Create(rule), run_time=0.35)
        tail_top = SurroundingRectangle(top_tail, color=CYAN, buff=0.08, stroke_width=6)
        tail_bottom = SurroundingRectangle(bottom_tail, color=CYAN, buff=0.08, stroke_width=6)
        cancel_word = big_text("СОКРАЩАЮТСЯ", 34, CYAN).next_to(rule, DOWN, buff=0.35)
        self.play(Create(tail_top), Create(tail_bottom), FadeIn(cancel_word), run_time=0.4)
        self.play(
            tail_top.animate.move_to(tail_bottom),
            top_tail.animate.set_opacity(0).scale(0.2),
            bottom_tail.animate.set_opacity(0).scale(0.2),
            run_time=0.7,
        )
        result = big_text("9x = 9", 108, YELLOW).shift(DOWN * 0.55)
        self.play(FadeOut(pair, rule, tail_top, tail_bottom, cancel_word), run_time=0.18)
        self.add(result)
        self.play(Flash(result, color=YELLOW), run_time=0.32)
        final_x = big_text("x = 1", 126, GREEN).move_to(result)
        self.play(TransformMatchingShapes(result, final_x), run_time=0.55)
        self.final_x = final_x
        self._finish("algebra_b", started)

    def payoff(self):
        started = self.time
        anchor = big_text("1", 120, GREEN).move_to(self.final_x)
        self.play(TransformMatchingShapes(self.final_x, anchor), run_time=0.2)
        axis = NumberLine(x_range=[0.9985, 1.0005, 0.0005], length=6.1, include_ticks=False, color=MUTED, stroke_width=7).shift(UP * 0.55)
        point_a = Dot(axis.n2p(0.999), radius=0.16, color=BLUE)
        point_b = Dot(axis.n2p(1), radius=0.18, color=YELLOW)
        label_a = big_text("0.999...", 50, BLUE).next_to(point_a, UP, buff=0.35)
        label_b = big_text("1", 62, YELLOW).next_to(point_b, UP, buff=0.35)
        self.play(FadeOut(anchor), Create(axis), FadeIn(point_a, point_b, label_a, label_b), run_time=0.3)
        self.play(
            point_a.animate.move_to(point_b),
            label_a.animate.move_to(label_b),
            run_time=0.35,
        )
        merged = Dot(point_b.get_center(), radius=0.25, color=GREEN)
        self.play(ReplacementTransform(VGroup(point_a, point_b), merged), FadeOut(label_a, label_b), Flash(merged, color=GREEN, flash_radius=0.7), run_time=0.25)
        reveal = big_text("0.999... = 1", 96, GREEN)
        reveal.set_width(min(reveal.width, 6.4)).shift(DOWN * 0.7)
        tag = big_text("ОДНО ЧИСЛО · ДВЕ ЗАПИСИ", 34, WHITE).next_to(reveal, DOWN, buff=0.45)
        self.play(FadeOut(axis, merged), GrowFromCenter(reveal), run_time=0.3)
        self.play(FadeIn(tag, shift=UP * 0.2), run_time=0.2)
        self._finish("payoff", started, minimum=1.2)
