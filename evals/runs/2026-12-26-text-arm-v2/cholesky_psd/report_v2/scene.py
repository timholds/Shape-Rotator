from manim import *
import numpy as np

A = np.array([[4.0, 2.0], [2.0, 3.0]])
R = np.array([[2.0, 1.0], [0.0, np.sqrt(2.0)]])
R_INV = np.linalg.inv(R)
UNIT = 1.6  # scene units per plane unit


class CholeskyUniqueness(Scene):
    def construct(self):
        self.title = Tex(r"Why is the Cholesky factorization $A = R^\top R$ unique?", font_size=40)
        self.title.to_edge(UP, buff=0.25).add_background_rectangle(opacity=0.85)
        self.play(Write(self.title))
        self.geometry()
        self.solve_entries()
        self.singular_contrast()

    # ------------------------------------------------------------------ geometry
    def geometry(self):
        plane = NumberPlane(
            x_range=[-6, 6, 1], y_range=[-4, 4, 1],
            x_length=12 * UNIT, y_length=8 * UNIT,
            background_line_style={"stroke_color": BLUE_D, "stroke_opacity": 0.6},
        )
        origin = plane.c2p(0, 0)
        ellipse = ParametricFunction(
            lambda t: plane.c2p(*(R_INV @ np.array([np.cos(t), np.sin(t)]))),
            t_range=[0, TAU], color=YELLOW, stroke_width=5,
        )

        a_tex = MathTex(r"A = \begin{bmatrix} 4 & 2 \\ 2 & 3 \end{bmatrix}", font_size=40)
        q_tex = MathTex(r"x^\top A x = 4x_1^2 + 4x_1x_2 + 3x_2^2", font_size=36)
        info = VGroup(a_tex, q_tex).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        info.to_corner(UL, buff=0.4).shift(DOWN * 0.7)
        for m in info:
            m.add_background_rectangle(opacity=0.85)

        self.add(plane, self.title)
        self.play(FadeIn(plane), FadeIn(info, shift=RIGHT))

        pd = Tex(r"Positive definite: $x^\top A x > 0$ for every $x \neq 0$,\\"
                 r"so the level set $x^\top A x = 1$ is an ellipse.", font_size=34)
        pd.to_edge(DOWN, buff=0.35).add_background_rectangle(opacity=0.85)
        self.play(Create(ellipse), Write(pd), run_time=2)
        self.wait(1.5)

        identity = MathTex(r"x^\top A x", "=", r"x^\top R^\top R\, x", "=", r"\|R x\|^2", font_size=44)
        identity.to_edge(DOWN, buff=0.5).add_background_rectangle(opacity=0.85)
        self.play(FadeOut(pd), Write(identity))
        self.wait(1)
        maps = Tex(r"So $R$ maps this ellipse onto the unit circle.", font_size=34)
        maps.next_to(identity, UP, buff=0.3).add_background_rectangle(opacity=0.85)
        self.play(FadeIn(maps))
        # animate plane and ellipse separately: wrapping them in a fresh VGroup re-adds them
        # on top of the draw order, so the grid would be drawn over the text boxes
        self.play(ApplyMatrix(R, plane, about_point=origin),
                  ApplyMatrix(R, ellipse, about_point=origin), run_time=3)
        circle = DashedVMobject(Circle(radius=UNIT, color=WHITE).move_to(origin), num_dashes=40)
        self.play(Create(circle))
        self.wait(1)

        rot = Tex(r"Any rotation $Q$ afterwards keeps the circle: "
                  r"$(QR)^\top (QR) = R^\top Q^\top Q R = A$", font_size=32)
        rot.move_to(maps).add_background_rectangle(opacity=0.85)
        self.play(FadeOut(maps), FadeIn(rot))
        self.play(Rotate(plane, angle=PI / 5, about_point=origin),
                  Rotate(ellipse, angle=PI / 5, about_point=origin), run_time=2)
        self.play(Rotate(plane, angle=-PI / 5, about_point=origin),
                  Rotate(ellipse, angle=-PI / 5, about_point=origin), run_time=1.5)

        pin = Tex(r"So $A$ has many ``square roots''. Requiring $R$ upper triangular\\"
                  r"with a positive diagonal pins down exactly one.", font_size=34)
        pin.to_edge(DOWN, buff=0.35).add_background_rectangle(opacity=0.85)
        self.play(FadeOut(rot), FadeOut(identity), FadeIn(pin))
        self.wait(2.5)
        self.play(*[FadeOut(m) for m in (plane, ellipse, circle, info, pin)])

    # ------------------------------------------------------------------ algebra
    def solve_entries(self):
        unknown = MathTex(r"R = \begin{bmatrix} a & b \\ 0 & c \end{bmatrix},\qquad a > 0,\ c > 0", font_size=40)
        product = MathTex(r"R^\top R = \begin{bmatrix} a^2 & ab \\ ab & b^2 + c^2 \end{bmatrix}", "=",
                          r"\begin{bmatrix} 4 & 2 \\ 2 & 3 \end{bmatrix}", font_size=40)
        top = VGroup(unknown, product).arrange(DOWN, buff=0.45).next_to(self.title, DOWN, buff=0.45)
        self.play(Write(unknown))
        self.play(Write(product))
        self.wait(1)

        steps = VGroup(
            MathTex(r"a^2 = 4", r"\;\Rightarrow\;", r"a = 2", font_size=40),
            MathTex(r"a\,b = 2", r"\;\Rightarrow\;", r"b = 1", font_size=40),
            MathTex(r"b^2 + c^2 = 3", r"\;\Rightarrow\;", r"c = \sqrt{2}", font_size=40),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        steps.next_to(top, DOWN, buff=0.5).shift(LEFT * 2)
        notes = VGroup(
            Tex(r"$a > 0$ picks the root", font_size=30, color=GREEN),
            Tex(r"forced: divide by $a \neq 0$", font_size=30, color=GREEN),
            Tex(r"$c > 0$ picks the root", font_size=30, color=GREEN),
        )
        note_x = steps.get_right()[0] + 0.7
        for note, step in zip(notes, steps):
            note.move_to([note_x + note.width / 2, step.get_y(), 0])

        for step, note in zip(steps, notes):
            self.play(Write(step))
            self.play(FadeIn(note, shift=LEFT * 0.3))
            self.wait(0.5)

        pivot = MathTex(r"c^2 = 3 - \tfrac{2^2}{4} = \tfrac{\det A}{a_{11}} = 2 > 0", font_size=38)
        pivot_note = Tex(r"the second pivot of Gaussian elimination, positive because $A$ is positive definite",
                         font_size=28, color=BLUE_B)
        VGroup(pivot, pivot_note).arrange(DOWN, buff=0.2).to_edge(DOWN, buff=0.35)
        self.play(Indicate(steps[2]))
        self.play(Write(pivot), FadeIn(pivot_note))
        self.wait(2)

        unique = Tex(r"Each entry is forced in turn $\Rightarrow$ $R$ is unique", font_size=40, color=YELLOW)
        unique.move_to(VGroup(pivot, pivot_note))
        self.play(FadeOut(pivot), FadeOut(pivot_note), Write(unique))
        self.play(Circumscribe(unique))
        self.wait(2)
        self.play(*[FadeOut(m) for m in (top, steps, notes, unique)])

    # ------------------------------------------------------------------ contrast
    def singular_contrast(self):
        header = MathTex(r"A' = \begin{bmatrix} 0 & 0 \\ 0 & 1 \end{bmatrix}", font_size=40)
        header_note = Tex("positive semidefinite, but singular", font_size=32, color=GREY_B)
        head = VGroup(header, header_note).arrange(RIGHT, buff=0.5).next_to(self.title, DOWN, buff=0.5)
        self.play(Write(header), FadeIn(header_note))

        lines = VGroup(
            MathTex(r"a^2 = 0 \;\Rightarrow\; a = 0", font_size=38),
            MathTex(r"a\,b = 0 \quad \text{holds for every } b", font_size=38),
            MathTex(r"b^2 + c^2 = 1 \;\Rightarrow\; c = \sqrt{1 - b^2}", font_size=38),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        lines.next_to(head, DOWN, buff=0.5).to_edge(LEFT, buff=0.8)
        for line in lines:
            self.play(Write(line))
        zero = Tex(r"zero pivot: nothing to divide by, so $b$ is free", font_size=32, color=RED)
        zero.next_to(lines, DOWN, buff=0.45).align_to(lines, LEFT)
        self.play(FadeIn(zero))

        # the closing summary strip sits at the bottom edge; build it now (shown later, unchanged)
        # so the circle figure can be stacked in the free band between header_note and the strip
        summary = Tex(r"Positive definite $\Rightarrow$ every pivot $> 0$ $\Rightarrow$ "
                      r"every entry forced $\Rightarrow$ unique $R$", font_size=34, color=YELLOW)
        summary.to_edge(DOWN, buff=0.3).add_background_rectangle(opacity=0.9)

        b = ValueTracker(0.8)
        col_label = Tex(r"second column $(b, c)$ of $R$", font_size=30)
        readout = VGroup(MathTex("b =", font_size=36), DecimalNumber(0.8, num_decimal_places=2, font_size=36))
        readout.arrange(RIGHT, buff=0.15)
        check = MathTex(r"R^\top R = A' \text{ for every one}", font_size=34, color=GREEN)
        label_buff, readout_buff, check_buff = 0.25, 0.25, 0.2
        band_top = header_note.get_bottom()[1] - 0.35
        band_bottom = summary.get_top()[1] + 0.35
        others_h = col_label.height + label_buff + readout_buff + readout.height + check_buff + check.height
        radius = min(1.5, (band_top - band_bottom - others_h) / 2)
        stack_top = (band_top + band_bottom) / 2 + (others_h + 2 * radius) / 2
        center = np.array([4.2, stack_top - col_label.height - label_buff - radius, 0])
        unit_circle = Circle(radius=radius, color=GREY_B).move_to(center)
        column = always_redraw(lambda: Arrow(
            center, center + radius * np.array([b.get_value(), np.sqrt(1 - b.get_value() ** 2), 0]),
            buff=0, color=YELLOW))
        col_label.next_to(unit_circle, UP, buff=label_buff)
        readout.next_to(unit_circle, DOWN, buff=readout_buff)
        readout[1].add_updater(lambda m: m.set_value(b.get_value()))
        check.next_to(readout, DOWN, buff=check_buff)

        self.play(Create(unit_circle), FadeIn(col_label), GrowArrow(column), FadeIn(readout))
        self.play(b.animate.set_value(-0.8), run_time=3)
        self.play(FadeIn(check))
        self.play(b.animate.set_value(0.3), run_time=2)
        self.wait(1)

        self.play(Write(summary))
        self.wait(3)
