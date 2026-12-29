from manim import *
import numpy as np

# ------------------------------------------------------------------
# Shared geometry (style guide): plane origin at screen (-2, -0.2),
# 1 plane unit = 1 screen unit.
# ------------------------------------------------------------------
O = np.array([-2.0, -0.2, 0.0])
A_MAT = np.array([[2.0, 2.0], [-1.0, 2.0]])
S5 = np.sqrt(5.0)
V1 = np.array([1.0, 2.0]) / S5      # (0.447, 0.894)
V2 = np.array([-2.0, 1.0]) / S5     # (-0.894, 0.447)
U1 = np.array([2.0, 1.0]) / S5      # (0.894, 0.447)
U2 = np.array([-1.0, 2.0]) / S5     # (-0.447, 0.894)
AV1 = A_MAT @ V1                    # (6, 3)/sqrt5 = (2.683, 1.342) = 3 u1
AV2 = A_MAT @ V2                    # (-2, 4)/sqrt5 = (-0.894, 1.789) = 2 u2
SIG1 = float(np.linalg.norm(AV1))   # 3
SIG2 = float(np.linalg.norm(AV2))   # 2
assert np.allclose(AV1, 3 * U1) and np.allclose(AV2, 2 * U2)
assert abs(V1 @ V2) < 1e-12 and abs(AV1 @ AV2) < 1e-12

Z_GRID, Z_OUTLINE, Z_CURVE, Z_ARROW, Z_DOT, Z_BAND, Z_TEXT = 0, 1, 2, 3, 4, 5, 6
SIDEBAR_X = 4.55
GRID_R = 10


def P(v):
    """Plane coordinates -> screen point."""
    return O + np.array([v[0], v[1], 0.0])


def M_of(s):
    """Linear interpolation between I and A (what ApplyMatrix does)."""
    return (1 - s) * np.eye(2) + s * A_MAT


def make_plane(color, width, opacity, axis_color, axis_width, axis_opacity):
    plane = NumberPlane(
        x_range=[-GRID_R, GRID_R, 1],
        y_range=[-GRID_R, GRID_R, 1],
        x_length=2 * GRID_R,
        y_length=2 * GRID_R,
        background_line_style={
            "stroke_color": color,
            "stroke_width": width,
            "stroke_opacity": opacity,
        },
        axis_config={"include_ticks": False, "include_tip": False},
        faded_line_ratio=1,
    )
    plane.shift(O - plane.c2p(0, 0))
    plane.background_lines.set_stroke(color, width, opacity=opacity)
    VGroup(plane.x_axis, plane.y_axis).set_stroke(
        axis_color, axis_width, opacity=axis_opacity
    )
    plane.set_z_index(Z_GRID)
    return plane


def make_bands():
    fw, fh = config.frame_width, config.frame_height
    title_band = Rectangle(width=fw, height=fh / 2 - 3.0).move_to(
        [0, (fh / 2 + 3.0) / 2, 0]
    )
    caption_band = Rectangle(width=fw, height=fh / 2 - 2.8).move_to(
        [0, (-fh / 2 - 2.8) / 2, 0]
    )
    side_band = Rectangle(width=fw / 2 - 2.0, height=fh).move_to(
        [(fw / 2 + 2.0) / 2, 0, 0]
    )
    bands = VGroup(title_band, caption_band, side_band)
    bands.set_stroke(width=0).set_fill(BLACK, opacity=1).set_z_index(Z_BAND)
    return bands


def make_arrow(vec, color):
    arr = Arrow(
        O,
        P(vec),
        buff=0,
        stroke_width=6,
        tip_length=0.2,
        max_tip_length_to_length_ratio=0.25,
        max_stroke_width_to_length_ratio=20,
        color=color,
    )
    arr.set_z_index(Z_ARROW)
    return arr


def right_mark(d1, d2, size=0.2):
    a = np.array([d1[0], d1[1], 0.0]) / np.linalg.norm(d1)
    b = np.array([d2[0], d2[1], 0.0]) / np.linalg.norm(d2)
    mark = VMobject()
    mark.set_points_as_corners([O + size * a, O + size * (a + b), O + size * b])
    mark.set_stroke(WHITE, 2).set_fill(opacity=0)
    mark.set_z_index(Z_ARROW)
    return mark


def tip_label(tex, color):
    lab = MathTex(tex, font_size=26, color=color)
    lab.add_background_rectangle(color=BLACK, opacity=0.7, buff=0.06)
    lab.set_z_index(Z_TEXT)
    return lab


def label_center(lab, vec, gap=0.2):
    """Centre for a tip label: just beyond the tip of vec, along vec."""
    vec = np.asarray(vec, dtype=float)
    u = vec / np.linalg.norm(vec)
    r = abs(u[0]) * lab.width / 2 + abs(u[1]) * lab.height / 2
    return P(vec + u * (gap + r))


def side(mob, y):
    if mob.width > 4.6:
        mob.scale_to_fit_width(4.6)
    mob.move_to([SIDEBAR_X, y, 0])
    mob.set_z_index(Z_TEXT)
    return mob


def caption(parts, colors=()):
    cap = Tex(*parts, font_size=30)
    for idx, sl, col in colors:
        target = cap[idx] if sl is None else cap[idx][sl]
        target.set_color(col)
    if cap.width > 13.4:
        cap.scale_to_fit_width(13.4)
    cap.move_to([0, -3.3, 0]).set_z_index(Z_TEXT)
    return cap


class Part2(Scene):
    def construct(self):
        # ---------------- picture carried over from scene 1 ----------------
        static_grid = make_plane(GREY, 1, 0.3, GREY_B, 1.5, 0.6)
        moving_grid = make_plane(BLUE_D, 1.5, 0.6, BLUE_D, 1.5, 0.6)
        bands = make_bands()

        circle = Circle(radius=1, color=YELLOW, stroke_width=4).move_to(O)
        circle.set_fill(opacity=0).set_z_index(Z_CURVE)

        ell = Circle(radius=1).move_to(O)
        ell.apply_matrix(A_MAT, about_point=O)
        outline = DashedVMobject(ell, num_dashes=60)
        outline.set_stroke(YELLOW, 3, opacity=0.5).set_fill(opacity=0)
        outline.set_z_index(Z_OUTLINE)

        half1 = Line(O, P(AV1)).set_stroke(TEAL, 5, opacity=0.4).set_z_index(Z_OUTLINE)
        half2 = Line(O, P(AV2)).set_stroke(PINK, 5, opacity=0.4).set_z_index(Z_OUTLINE)

        self.add(static_grid, moving_grid, outline, half1, half2, circle, bands)

        # ---------------- beat 1: v1, v2 ----------------
        title = Text("Two directions that stay perpendicular", font_size=40)
        if title.width > 13.4:
            title.scale_to_fit_width(13.4)
        title.move_to([0, 3.4, 0]).set_z_index(Z_TEXT)

        a1 = make_arrow(V1, TEAL)
        a2 = make_arrow(V2, PINK)
        lab1 = tip_label(r"\mathbf{v}_1", TEAL)
        lab1.move_to(label_center(lab1, V1))
        lab2 = tip_label(r"\mathbf{v}_2", PINK)
        lab2.move_to(label_center(lab2, V2))

        def1 = MathTex(r"\mathbf{v}_1", r"= \tfrac{1}{\sqrt{5}}(1,\ 2)", font_size=34)
        def1[0].set_color(TEAL)
        side(def1, 1.6)
        def2 = MathTex(r"\mathbf{v}_2", r"= \tfrac{1}{\sqrt{5}}(-2,\ 1)", font_size=34)
        def2[0].set_color(PINK)
        side(def2, 0.6)

        mark1 = right_mark(V1, V2)

        cap1 = caption(
            [
                "Try a different perpendicular pair of unit vectors: ",
                r"$\mathbf{v}_1$",
                " and ",
                r"$\mathbf{v}_2$",
                ".",
            ],
            [(1, None, TEAL), (3, None, PINK)],
        )

        self.play(FadeIn(title), run_time=1)
        self.play(GrowArrow(a1), run_time=1)
        self.play(FadeIn(lab1), Write(def1), run_time=0.75)
        self.play(GrowArrow(a2), run_time=1)
        self.play(FadeIn(lab2), Write(def2), run_time=0.75)
        self.play(Create(mark1), run_time=0.5)
        self.play(FadeIn(cap1), run_time=0.5)
        self.wait(4.5)

        # ---------------- beat 2: apply A ----------------
        s_tr = ValueTracker(0.0)

        def arrow_updater(vec, color):
            def upd(m):
                m.become(make_arrow(M_of(s_tr.get_value()) @ vec, color))
            return upd

        def label_updater(vec):
            def upd(m):
                m.move_to(label_center(m, M_of(s_tr.get_value()) @ vec))
            return upd

        self.play(FadeOut(mark1), run_time=0.5)

        a1.add_updater(arrow_updater(V1, TEAL))
        a2.add_updater(arrow_updater(V2, PINK))
        lab1.add_updater(label_updater(V1))
        lab2.add_updater(label_updater(V2))

        self.play(
            ApplyMatrix(A_MAT, moving_grid, about_point=O),
            ApplyMatrix(A_MAT, circle, about_point=O),
            s_tr.animate.set_value(1.0),
            run_time=3,
            rate_func=smooth,
        )
        for m in (a1, a2, lab1, lab2):
            m.clear_updaters()
        a1.become(make_arrow(AV1, TEAL))
        a2.become(make_arrow(AV2, PINK))
        lab1.move_to(label_center(lab1, AV1))
        lab2.move_to(label_center(lab2, AV2))

        labA1 = tip_label(r"A\mathbf{v}_1", TEAL)
        labA1.move_to(label_center(labA1, AV1))
        labA2 = tip_label(r"A\mathbf{v}_2", PINK)
        labA2.move_to(label_center(labA2, AV2))
        mark2 = right_mark(U1, U2)

        cap2 = caption(
            ["They stay perpendicular, and land exactly on the ellipse's axes."]
        )

        self.play(
            FadeTransform(lab1, labA1),
            FadeTransform(lab2, labA2),
            Create(mark2),
            run_time=1,
        )
        self.play(FadeOut(cap1), run_time=0.5)
        self.play(FadeIn(cap2), run_time=0.5)
        self.wait(4.5)

        # ---------------- beat 3: A v = sigma u ----------------
        eq1 = MathTex("A", r"\mathbf{v}_1", r"= 3\,", r"\mathbf{u}_1", font_size=34)
        eq1[1].set_color(TEAL)
        eq1[3].set_color(TEAL)
        side(eq1, 1.8)
        eq2 = MathTex("A", r"\mathbf{v}_2", r"= 2\,", r"\mathbf{u}_2", font_size=34)
        eq2[1].set_color(PINK)
        eq2[3].set_color(PINK)
        side(eq2, 1.0)
        u1def = MathTex(r"\mathbf{u}_1", r"= \tfrac{1}{\sqrt{5}}(2,\ 1)", font_size=28)
        u1def[0].set_color(TEAL)
        side(u1def, 0.0)
        u2def = MathTex(r"\mathbf{u}_2", r"= \tfrac{1}{\sqrt{5}}(-1,\ 2)", font_size=28)
        u2def[0].set_color(PINK)
        side(u2def, -0.7)

        cap3 = caption(
            [
                "The stretch factors ",
                r"$\sigma_1 = 3$",
                " and ",
                r"$\sigma_2 = 2$",
                " are the singular values.",
            ],
            [(1, slice(0, 2), TEAL), (3, slice(0, 2), PINK)],
        )

        teal_glow = interpolate_color(ManimColor(TEAL), ManimColor(WHITE), 0.5)
        pink_glow = interpolate_color(ManimColor(PINK), ManimColor(WHITE), 0.5)

        self.play(FadeOut(labA1), FadeOut(labA2), run_time=0.5)
        self.play(
            FadeTransform(def1, eq1),
            Indicate(a1, color=teal_glow, scale_factor=1.15),
            run_time=1,
        )
        self.play(
            FadeTransform(def2, eq2),
            Indicate(a2, color=pink_glow, scale_factor=1.15),
            run_time=1,
        )
        self.play(FadeIn(u1def), FadeIn(u2def), run_time=0.75)
        self.play(FadeOut(cap2), run_time=0.5)
        self.play(FadeIn(cap3), run_time=0.5)
        self.wait(6.5)

        # ---------------- beat 4: ||Ax|| between 2 and 3 ----------------
        t0 = float(np.arctan2(V1[1], V1[0]))  # 63.43 degrees
        t_tr = ValueTracker(t0)

        def x_now():
            tt = t_tr.get_value()
            return np.array([np.cos(tt), np.sin(tt)])

        faint = DashedVMobject(Circle(radius=1).move_to(O), num_dashes=24)
        faint.set_stroke(YELLOW, 3, opacity=0.4).set_fill(opacity=0)
        faint.set_z_index(Z_OUTLINE)

        wdot = Dot(P(x_now()), radius=0.06, color=WHITE).set_z_index(Z_DOT)
        wdot.add_updater(lambda m: m.move_to(P(x_now())))
        ydot = Dot(P(A_MAT @ x_now()), radius=0.08, color=YELLOW).set_z_index(Z_DOT)
        ydot.add_updater(lambda m: m.move_to(P(A_MAT @ x_now())))
        rline = Line(O, P(A_MAT @ x_now()), color=WHITE, stroke_width=2)
        rline.set_z_index(2.5)  # under the arrows, over the ellipse
        rline.add_updater(lambda m: m.put_start_and_end_on(O, P(A_MAT @ x_now())))

        ro_label = MathTex(r"\lVert", r"A\mathbf{x}", r"\rVert", "=", font_size=34)
        ro_num = DecimalNumber(
            float(np.linalg.norm(A_MAT @ x_now())), num_decimal_places=2, font_size=34
        )
        ro_num.next_to(ro_label, RIGHT, buff=0.18)
        ro_num.align_to(ro_label[1], DOWN)
        readout = VGroup(ro_label, ro_num)
        readout.move_to([SIDEBAR_X, 0.0, 0])
        readout.set_z_index(Z_TEXT)

        def num_upd(m):
            m.set_value(float(np.linalg.norm(A_MAT @ x_now())))
            m.set_z_index(Z_TEXT)

        ro_num.add_updater(num_upd)

        cap4 = caption(
            [
                "As unit ",
                r"$\mathbf{x}$",
                " circles, ",
                r"$\lVert A\mathbf{x} \rVert$",
                " swings between ",
                r"$\sigma_2 = 2$",
                " and ",
                r"$\sigma_1 = 3$",
                ".",
            ],
            [(5, slice(0, 2), PINK), (7, slice(0, 2), TEAL)],
        )

        self.play(FadeOut(u1def), FadeOut(u2def), FadeOut(cap3), run_time=0.5)
        self.play(
            FadeIn(readout),
            Create(faint),
            FadeIn(rline),
            FadeIn(wdot),
            FadeIn(ydot),
            FadeIn(cap4),
            run_time=1,
        )
        self.wait(1.5)
        self.play(t_tr.animate.set_value(t0 + TAU), run_time=8, rate_func=linear)
        self.wait(1.5)
