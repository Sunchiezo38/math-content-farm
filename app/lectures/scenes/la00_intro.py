from manim import *


BG = "#07111F"
GRID = "#2A5675"
CYAN = "#67E8F9"
GOLD = "#FACC5C"
GREEN = "#79F2A7"
PINK = "#FC7E9B"


def soft_grid(step: float = 0.5, extent: float = 8.5) -> VGroup:
    lines = VGroup()
    values = [round(-extent + i * step, 3) for i in range(int(2 * extent / step) + 1)]
    for value in values:
        major = abs(value % 2) < 0.01
        opacity = 0.26 if major else 0.09
        width = 1.4 if major else 0.65
        lines.add(Line([value, -5, 0], [value, 5, 0], color=GRID, stroke_opacity=opacity, stroke_width=width))
        lines.add(Line([-9, value, 0], [9, value, 0], color=GRID, stroke_opacity=opacity, stroke_width=width))
    return lines


def pixel_mosaic() -> VGroup:
    palette = [CYAN, "#3489D1", GOLD, "#F5815C", PINK, "#A78BFA"]
    pixels = VGroup()
    for row in range(7):
        for col in range(11):
            color = palette[(row * 3 + col * 2 + (row // 2)) % len(palette)]
            if 3 < col < 8 and 1 < row < 6:
                color = GOLD if (row + col) % 3 else "#FFF2B3"
            square = Square(side_length=0.18, stroke_width=0, fill_color=color, fill_opacity=0.92)
            square.move_to([col * 0.19 - 1.0, 0.2 - row * 0.19, 0])
            pixels.add(square)
    return pixels


class LinearAlgebraIntroHook(MovingCameraScene):
    """LA00-01: a single visual rule changes space, image and data."""

    def construct(self):
        self.camera.background_color = BG
        grid = soft_grid()
        axes = VGroup(
            Arrow([-7, 0, 0], [7, 0, 0], buff=0, color="#6A97B6", stroke_opacity=0.75, stroke_width=2),
            Arrow([0, -4.4, 0], [0, 4.4, 0], buff=0, color="#6A97B6", stroke_opacity=0.75, stroke_width=2),
        )
        self.camera.frame.set(width=11.5).move_to([0.5, 0.0, 0])
        self.add(grid, axes)

        circle = Circle(radius=1.05, color=CYAN, stroke_width=5).shift(LEFT * 2.4 + DOWN * 0.15)
        vector = Arrow(circle.get_center(), circle.get_center() + RIGHT * 1.2 + UP * 0.55, buff=0, color=GOLD, stroke_width=7)
        self.play(Create(circle), GrowArrow(vector), run_time=1.1)
        self.play(self.camera.frame.animate.scale(0.82).move_to(circle.get_center()), run_time=2.2, rate_func=smooth)

        matrix_badge = RoundedRectangle(width=1.5, height=0.85, corner_radius=0.15, stroke_color=CYAN, stroke_width=2, fill_color="#0C2338", fill_opacity=0.96)
        matrix_text = Text("A", font_size=42, color=CYAN, weight=BOLD).move_to(matrix_badge)
        matrix = VGroup(matrix_badge, matrix_text).move_to([2.5, 2.55, 0])
        pulse = Circle(radius=0.55, color=CYAN, stroke_opacity=0.45).move_to(matrix)
        self.play(FadeIn(matrix, scale=0.7), Create(pulse), run_time=0.8)
        self.play(Flash(matrix, color=CYAN, flash_radius=1.1, line_length=0.22), pulse.animate.scale(2.3).set_stroke(opacity=0), run_time=0.7)

        affine = [[1.22, 0.48], [0.12, 0.86]]
        transformed_grid = grid.copy().apply_matrix(affine)
        transformed_axes = axes.copy().apply_matrix(affine)
        ellipse = circle.copy().apply_matrix(affine)
        transformed_vector = vector.copy().apply_matrix(affine)
        self.play(
            Transform(grid, transformed_grid), Transform(axes, transformed_axes),
            Transform(circle, ellipse), Transform(vector, transformed_vector),
            run_time=2.4, rate_func=there_and_back_with_pause,
        )
        self.play(
            Transform(grid, transformed_grid), Transform(axes, transformed_axes),
            Transform(circle, ellipse), Transform(vector, transformed_vector),
            run_time=1.3,
        )

        label = Text("ОДНО ПРАВИЛО  ·  МНОГО МИРОВ", font_size=26, color=WHITE, weight=BOLD)
        label.move_to([0.2, 2.9, 0])
        self.play(FadeIn(label, shift=UP * 0.15), run_time=0.65)
        self.wait(0.6)

        mosaic = pixel_mosaic().scale(1.75).move_to([3.3, -1.0, 0])
        mosaic_frame = RoundedRectangle(width=4.3, height=3.0, corner_radius=0.18, stroke_color="#315C76", stroke_opacity=0.9)
        mosaic_frame.move_to(mosaic)
        data_dots = VGroup(*[
            Dot([3.0 + 0.18 * (i % 7), -3.1 + 0.22 * (i // 7), 0], radius=0.04, color=[CYAN, GOLD, PINK][i % 3])
            for i in range(42)
        ])
        self.play(FadeIn(mosaic_frame), LaggedStart(*[FadeIn(pixel, scale=0.3) for pixel in mosaic], lag_ratio=0.015), run_time=1.2)
        self.play(mosaic.animate.apply_matrix(affine), mosaic_frame.animate.apply_matrix(affine), run_time=1.55)
        self.play(ReplacementTransform(mosaic, data_dots), FadeOut(mosaic_frame), run_time=0.9)
        self.play(data_dots.animate.apply_matrix(affine), run_time=1.25)

        title = Text("ЛИНЕЙНАЯ АЛГЕБРА", font_size=43, color=WHITE, weight=BOLD)
        title.move_to([-1.85, -1.72, 0])
        accent = Line(title.get_left() + LEFT * 0.25, title.get_left() + LEFT * 0.25 + UP * 1.35, color=GREEN, stroke_width=7)
        subtitle = Text("язык направлений, преобразований и данных", font_size=19, color="#B8D6E8")
        subtitle.next_to(title, DOWN, aligned_edge=LEFT, buff=0.3)
        self.play(FadeIn(accent, shift=UP * 0.2), FadeIn(title, shift=RIGHT * 0.2), run_time=0.9)
        self.play(FadeIn(subtitle, shift=UP * 0.1), run_time=0.55)
        self.play(self.camera.frame.animate.set(width=13.0).move_to([0.25, -0.3, 0]), run_time=2.2, rate_func=smooth)
        self.wait(2.0)
