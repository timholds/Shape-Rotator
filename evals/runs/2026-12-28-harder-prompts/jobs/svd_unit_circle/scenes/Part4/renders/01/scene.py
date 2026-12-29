from manim import *
import numpy as np

# ---------------------------------------------------------------- data
O = np.array([-2.0, -0.2, 0.0])          # plane origin on screen
A = np.array([[2.0, 2.0], [-1.0, 2.0]])
S5 = np.sqrt(5.0)
V = np.array([[1.0, -2.0], [2.0, 1.0]]) / S5    # columns v1, v2
U = np.array([[2.0, -1.0], [1.0, 2.0]]) / S5    # columns u1, u2
SIG = np.diag([3.0, 2.0])
assert np.allclose(U @ SIG @ V.T, A)
assert np.allclose(U.T @ A @ V, SIG)

v1, v2 = V[:, 0], V[:, 1]
u1, u2 = U[:, 0], U[:, 1]
Av1, Av2 = A @ v1, A @ v2
assert np.allclose(Av1, 3 * u1) and np.allclose(Av2, 2 * u2)
assert np.allclose(Av1, [2.683, 1.342], atol=1e-3)
assert np.allclose(Av2, [-0.894, 1.789], atol=1e-3)

FW, FH = config.frame_width, config.frame_height
SIDE_X = 4.55
TEXT_Z, BAND_Z = 6, 5


def P(p):
    """plane coordinates -> screen point"""
    return O + np.array([p[0], p[1], 0.0])


def make_arrow(end, color, opacity=1.0):
    a = Arrow(O, P(end), buff=0, stroke_width=6, tip_length=0.2,
              max_stroke_width_to_length_ratio=10, color=color)
    a.set_opacity(opacity)
    a.set_z_index(3)
    return a


def band(x0, x1, y0, y1):
    r = Rectangle(width=x1 - x0, height=y1 - y0, stroke_width=0,
                  fill_color=BLACK, fill_opacity=1)
    r.move_to([(x0 + x1) / 2, (y0 + y1) / 2, 0])
    return r


def caption(mob):
    mob.move_to([0, -3.3, 0])
    if mob.width > FW - 0.8:
        mob.scale_to_fit_width(FW - 0.8)
    mob.set_z_index(TEXT_Z)
    return mob


class Part4(Scene):
    def construct(self):
        # ------------------------------------------------ frame layout
        hx, hy = FW / 2, FH / 2
        bands = VGroup(
            band(-hx, hx, 3.0, hy),        # title band
            band(-hx, hx, -hy, -2.8),      # caption band
            band(2.0, hx, -hy, hy),        # sidebar
        ).set_z_index(BAND_Z)

        static = NumberPlane(
            x_range=[-8, 10, 1], y_range=[-8, 8, 1], x_length=18, y_length=16,
            background_line_style={"stroke_color": GREY, "stroke_width": 1,
                                   "stroke_opacity": 0.3},
            axis_config={"stroke_color": GREY_B, "stroke_opacity": 0.6},
        )
        static.shift(O - static.c2p(0, 0))
        static.set_z_index(0)

        moving = NumberPlane(
            x_range=[-8, 8, 1], y_range=[-8, 8, 1], x_length=16, y_length=16,
            background_line_style={"stroke_color": BLUE_D, "stroke_width": 1.5,
                                   "stroke_opacity": 0.6},
            axis_config={"stroke_color": BLUE_D, "stroke_width": 1.5,
                         "stroke_opacity": 0.6},
        )
        moving.shift(O - moving.c2p(0, 0))
        moving.apply_matrix(A, about_point=O)
        moving.set_z_index(0)

        # ------------------------------------------------ plane picture
        ellipse = Circle(radius=1, color=YELLOW, stroke_width=4).move_to(O)
        ellipse.apply_matrix(A, about_point=O)
        ellipse.set_z_index(2)

        t_arrow = make_arrow(Av1, TEAL)     # A v1 = 3 u1
        p_arrow = make_arrow(Av2, PINK)     # A v2 = 2 u2

        unit_dashed = DashedVMobject(Circle(radius=1, stroke_width=3).move_to(O),
                                     num_dashes=24)
        unit_dashed.set_stroke(YELLOW, width=3, opacity=0.5)
        unit_dashed.set_z_index(1)
        v1_dim = make_arrow(v1, TEAL, opacity=0.45)
        v2_dim = make_arrow(v2, PINK, opacity=0.45)

        teal_axis = Line(P(-4 * u1), P(4 * u1), color=TEAL, stroke_width=2)
        teal_axis.set_stroke(opacity=0.6).set_z_index(1)
        pink_axis = Line(P(-2.8 * u2), P(2.8 * u2), color=PINK, stroke_width=2)
        pink_axis.set_stroke(opacity=0.6).set_z_index(1)

        # ------------------------------------------------ text
        title = Text("What the SVD says", font_size=40).move_to([0, 3.4, 0])
        title.set_z_index(TEXT_Z)

        formula = MathTex("A", "=", "U", r"\,\Sigma\,", r"V^{\top}", font_size=44)
        formula.move_to([SIDE_X, 2.2, 0]).set_z_index(TEXT_Z)

        formula2 = MathTex(r"U^{\top}", "A", r"\,V", "=", r"\Sigma", "=",
                           r"\begin{bmatrix} 3 & 0 \\ 0 & 2 \end{bmatrix}",
                           font_size=36)
        if formula2.width > 4.5:
            formula2.scale_to_fit_width(4.5)
        formula2.move_to([SIDE_X, 2.2, 0]).set_z_index(TEXT_Z)

        line_v = MathTex(r"V:\ \text{input directions }", r"\mathbf{v}_1",
                         r",\ ", r"\mathbf{v}_2", font_size=28)
        line_s = MathTex(r"\Sigma:\ \text{stretches }", r"\sigma_1", r"= 3,\ ",
                         r"\sigma_2", r"= 2", font_size=28)
        line_u = MathTex(r"U:\ \text{output directions }", r"\mathbf{u}_1",
                         r",\ ", r"\mathbf{u}_2", font_size=28)
        for ln in (line_v, line_s, line_u):
            ln[1].set_color(TEAL)
            ln[3].set_color(PINK)
        role_lines = [line_v, line_s, line_u]
        max_w = max(l.width for l in role_lines)
        if max_w > 4.45:
            for l in role_lines:
                l.scale(4.45 / max_w)
        for l, y in zip(role_lines, (1.1, 0.2, -0.7)):
            l.move_to([2.3 + l.width / 2, y, 0])
            l.set_z_index(TEXT_Z)

        cap1 = caption(Text("Rotate, stretch along perpendicular axes, rotate.",
                            font_size=30))
        cap2 = Tex(r"In the axes ", r"$\mathbf{v}_1$", r", ", r"$\mathbf{v}_2$",
                   r" and ", r"$\mathbf{u}_1$", r", ", r"$\mathbf{u}_2$",
                   r", $A$ is just a stretch.", font_size=30)
        cap2[1].set_color(TEAL)
        cap2[3].set_color(PINK)
        cap2[5].set_color(TEAL)
        cap2[7].set_color(PINK)
        caption(cap2)
        cap3 = caption(Tex(r"Every matrix has an SVD, though $U$ or $V$ may also "
                           r"flip the plane.", font_size=30))

        # ------------------------------------------------ pulses
        def pulse_dim():
            return [a.animate(rate_func=there_and_back)
                    .scale(1.3, about_point=O).set_opacity(1)
                    for a in (v1_dim, v2_dim)]

        def pulse_bright():
            return [
                t_arrow.animate(rate_func=there_and_back)
                .scale(1.15, about_point=O)
                .set_color(interpolate_color(TEAL, WHITE, 0.5)),
                p_arrow.animate(rate_func=there_and_back)
                .scale(1.15, about_point=O)
                .set_color(interpolate_color(PINK, WHITE, 0.5)),
            ]

        # ================================================ beat 1 (12 s)
        self.add(static, moving, ellipse, t_arrow, p_arrow, bands, formula)
        self.play(FadeIn(title), FadeIn(unit_dashed), FadeIn(v1_dim),
                  FadeIn(v2_dim), run_time=1)
        self.wait(0.5)
        self.play(FadeIn(line_v), *pulse_dim(), run_time=1)
        self.play(FadeIn(line_s), Indicate(ellipse, scale_factor=1.1), run_time=1)
        self.play(FadeIn(line_u), *pulse_bright(), run_time=1)
        self.wait(0.5)
        self.play(FadeIn(cap1), run_time=0.5)
        self.wait(6.5)

        # ================================================ beat 2 (9 s)
        self.play(FadeOut(cap1), run_time=0.5)
        self.play(FadeIn(cap2), run_time=0.5)
        self.play(Create(teal_axis), Create(pink_axis), run_time=1)
        self.wait(0.5)
        self.play(
            TransformMatchingTex(
                formula, formula2,
                key_map={"U": r"U^{\top}", r"\,\Sigma\,": r"\Sigma",
                         r"V^{\top}": r"\,V"},
            ),
            run_time=1.5,
        )
        self.wait(5)

        # ================================================ beat 3 (8 s)
        self.play(Indicate(formula2, scale_factor=1.1), run_time=1)
        self.play(FadeOut(cap2), run_time=0.5)
        self.play(FadeIn(cap3), run_time=0.5)
        self.wait(6)
