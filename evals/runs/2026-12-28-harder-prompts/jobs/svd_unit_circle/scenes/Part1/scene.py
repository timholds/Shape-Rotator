from manim import *
import numpy as np

# ------------------------------------------------------------------
# Style-guide constants
# ------------------------------------------------------------------
O = np.array([-2.0, -0.2, 0.0])            # plane origin on screen
A_MAT = np.array([[2.0, 2.0], [-1.0, 2.0]])
I2 = np.eye(2)

TITLE_Y = 3.4
CAPTION_Y = -3.3
SIDEBAR_X = 4.55
GRID_HALF = 10        # grid lines every unit; wide enough to cover the frame

FW = config.frame_width
FH = config.frame_height


def scr(v):
    """Plane vector (p, q) -> screen point."""
    return O + np.array([v[0], v[1], 0.0])


def unit(v):
    v = np.asarray(v, dtype=float)
    return v / np.linalg.norm(v)


def d3(v):
    return np.array([v[0], v[1], 0.0])


# ------------------------------------------------------------------
# Derived numbers (checked against must_be_correct)
# ------------------------------------------------------------------
E1 = np.array([1.0, 0.0])
E2 = np.array([0.0, 1.0])
AE1 = A_MAT @ E1                                     # (2, -1)
AE2 = A_MAT @ E2                                     # (2, 2)
ANG_AE1 = np.degrees(np.arctan2(AE1[1], AE1[0]))     # -26.57
ANG_AE2 = np.degrees(np.arctan2(AE2[1], AE2[0]))     # 45
ANGLE_BETWEEN = np.degrees(
    np.arccos(AE1 @ AE2 / (np.linalg.norm(AE1) * np.linalg.norm(AE2)))
)                                                    # 71.57

evals, evecs = np.linalg.eigh(A_MAT.T @ A_MAT)       # ascending: 4, 9
SIG1, SIG2 = np.sqrt(evals[1]), np.sqrt(evals[0])
V1 = evecs[:, 1]
if V1[1] < 0:
    V1 = -V1
V2 = np.array([-V1[1], V1[0]])
LONG_END = A_MAT @ V1                                # (2.683, 1.342)
SHORT_END = A_MAT @ V2                               # (-0.894, 1.789)
U1 = LONG_END / SIG1
U2 = SHORT_END / SIG2

assert np.allclose(AE1, [2, -1]) and np.allclose(AE2, [2, 2])
assert abs(ANGLE_BETWEEN - 71.565) < 0.01
assert abs((ANG_AE2 - ANG_AE1) - ANGLE_BETWEEN) < 1e-9
assert np.isclose(SIG1, 3) and np.isclose(SIG2, 2)
assert np.allclose(LONG_END, np.array([6, 3]) / np.sqrt(5))
assert np.allclose(SHORT_END, np.array([-2, 4]) / np.sqrt(5))
assert abs(U1 @ U2) < 1e-9

ANGLE_STR = f"{ANGLE_BETWEEN:.1f}"                   # "71.6"
SIG1_STR = f"{SIG1:.0f}"                             # "3"
SIG2_STR = f"{SIG2:.0f}"                             # "2"


def fmt_int(x):
    return str(int(round(x)))


A_TEX = (
    r"A = \begin{bmatrix} "
    + fmt_int(A_MAT[0, 0]) + " & " + fmt_int(A_MAT[0, 1]) + r" \\ "
    + fmt_int(A_MAT[1, 0]) + " & " + fmt_int(A_MAT[1, 1])
    + r" \end{bmatrix}"
)


# ------------------------------------------------------------------
# Builders
# ------------------------------------------------------------------
def make_grid(line_color, line_width, line_opacity, axis_color, axis_width, axis_opacity):
    g = NumberPlane(
        x_range=[-GRID_HALF, GRID_HALF, 1],
        y_range=[-GRID_HALF, GRID_HALF, 1],
        x_length=2 * GRID_HALF,
        y_length=2 * GRID_HALF,
        background_line_style={
            "stroke_color": line_color,
            "stroke_width": line_width,
            "stroke_opacity": line_opacity,
        },
    )
    for ax in (g.x_axis, g.y_axis):
        ax.set_stroke(color=axis_color, width=axis_width, opacity=axis_opacity)
    g.shift(O - g.c2p(0, 0))
    g.set_z_index(0)
    return g


def vec_arrow(end_plane, color, opacity=1.0):
    a = Arrow(
        O, scr(end_plane), buff=0, stroke_width=6, tip_length=0.2,
        max_tip_length_to_length_ratio=0.25,
        max_stroke_width_to_length_ratio=20,
        color=color,
    )
    if opacity < 1:
        a.set_opacity(opacity)
    a.set_z_index(3)
    return a


def plane_label(tex, color):
    t = MathTex(tex, font_size=26, color=color)
    bg = BackgroundRectangle(t, color=BLACK, fill_opacity=0.7, buff=0.04)
    g = VGroup(bg, t)
    g.set_z_index(6)
    return g


def beyond(label, point, direction, gap=0.25):
    """Centre for `label` so that its box sits `gap` beyond `point` along `direction`."""
    d = unit(direction)
    hw, hh = label.width / 2, label.height / 2
    return point + d * (gap + abs(d[0]) * hw + abs(d[1]) * hh)


def right_angle_mark(d1, d2, size=0.2, opacity=1.0):
    a, b = unit(d1), unit(d2)
    m = VMobject()
    m.set_points_as_corners([scr(size * a), scr(size * (a + b)), scr(size * b)])
    m.set_stroke(WHITE, 2, opacity=opacity)
    m.set_z_index(3)
    return m


def caption(tex):
    c = Tex(tex, font_size=30)
    if c.width > 13.0:
        c.scale_to_fit_width(13.0)
    c.move_to([0, CAPTION_Y, 0])
    c.set_z_index(6)
    return c


def band(x0, x1, y0, y1):
    r = Rectangle(width=x1 - x0, height=y1 - y0, stroke_width=0,
                  fill_color=BLACK, fill_opacity=1)
    r.move_to([(x0 + x1) / 2, (y0 + y1) / 2, 0])
    return r


# ------------------------------------------------------------------
# Scene
# ------------------------------------------------------------------
class Part1(Scene):
    def construct(self):
        hw, hh = FW / 2, FH / 2

        # Frame layout: opaque bands above the grids
        bands = VGroup(
            band(-hw, hw, 3.0, hh),        # title band
            band(-hw, hw, -hh, -2.8),      # caption band
            band(2.0, hw, -hh, hh),        # right sidebar
        )
        bands.set_z_index(5)
        self.add(bands)

        # ---------------- Beat 1: the setup (8 s) ----------------
        static_grid = make_grid(GREY, 1, 0.3, GREY_B, 1.5, 0.6)
        moving_grid = make_grid(BLUE_D, 1.5, 0.6, BLUE_D, 1.5, 0.6)

        title = Text("What does a matrix do to a circle?", font_size=40)
        if title.width > 13.0:
            title.scale_to_fit_width(13.0)
        title.move_to([0, TITLE_Y, 0]).set_z_index(6)

        self.play(FadeIn(static_grid), FadeIn(moving_grid), FadeIn(title), run_time=1)

        circle = Circle(radius=1, color=YELLOW, stroke_width=4)
        circle.move_to(O).set_z_index(2)
        self.play(Create(circle), run_time=1)

        # s interpolates the matrix linearly from I to A (same as ApplyMatrix)
        s = ValueTracker(0.0)

        def M():
            a = s.get_value()
            return (1 - a) * I2 + a * A_MAT

        e1_arrow = always_redraw(lambda: vec_arrow(M() @ E1, GREY_B))
        e2_arrow = always_redraw(lambda: vec_arrow(M() @ E2, GREY_B))

        def follower(vec):
            def upd(m):
                end = M() @ vec
                m.move_to(beyond(m, scr(end), d3(end)))
            return upd

        e1_lab = plane_label(r"\mathbf{e}_1", GREY_B)
        e2_lab = plane_label(r"\mathbf{e}_2", GREY_B)
        for lab, vec in ((e1_lab, E1), (e2_lab, E2)):
            f = follower(vec)
            f(lab)
            lab.add_updater(f)

        mark_e = right_angle_mark(E1, E2)
        self.play(
            GrowArrow(e1_arrow), GrowArrow(e2_arrow),
            FadeIn(e1_lab), FadeIn(e2_lab), Create(mark_e),
            run_time=1,
        )

        a_tex = MathTex(A_TEX, font_size=34)
        a_tex.move_to([SIDEBAR_X, 1.6, 0]).set_z_index(6)
        self.play(Write(a_tex), run_time=1)

        cap1 = caption(r"Start with the unit circle and one specific matrix, $A$.")
        self.play(FadeIn(cap1), run_time=0.5)
        self.wait(3.5)

        # ---------------- Beat 2: apply A (9 s) ----------------
        cap2 = caption(r"$A$ turns the unit circle into a tilted ellipse.")
        self.play(FadeOut(mark_e), FadeOut(cap1), run_time=0.5)
        self.play(FadeIn(cap2), run_time=0.5)
        self.play(
            ApplyMatrix(A_MAT, moving_grid, about_point=O),
            ApplyMatrix(A_MAT, circle, about_point=O),
            s.animate.set_value(1.0),
            run_time=3,
        )

        e1_lab.clear_updaters()
        e2_lab.clear_updaters()
        ae1_lab = plane_label(r"A\mathbf{e}_1", GREY_B)
        ae1_lab.move_to(beyond(ae1_lab, scr(AE1), d3(AE1)))
        ae2_lab = plane_label(r"A\mathbf{e}_2", GREY_B)
        ae2_lab.move_to(beyond(ae2_lab, scr(AE2), d3(AE2)))
        self.play(
            ReplacementTransform(e1_lab, ae1_lab),
            ReplacementTransform(e2_lab, ae2_lab),
            run_time=0.8,
        )
        self.wait(4.2)

        # ---------------- Beat 3: no longer perpendicular (9 s) ----------------
        f1 = vec_arrow(E1, GREY_B, opacity=0.35)
        f2 = vec_arrow(E2, GREY_B, opacity=0.35)
        fmark = right_angle_mark(E1, E2, opacity=0.35)
        cap3 = caption(
            r"$\mathbf{e}_1$ and $\mathbf{e}_2$ were perpendicular; "
            r"their images are $" + ANGLE_STR + r"^\circ$ apart."
        )
        self.play(FadeIn(VGroup(f1, f2, fmark)), FadeOut(cap2), run_time=1)
        self.play(FadeIn(cap3), run_time=0.5)

        arc = Arc(
            radius=0.5, start_angle=ANG_AE1 * DEGREES,
            angle=ANGLE_BETWEEN * DEGREES, arc_center=O,
            color=WHITE, stroke_width=2,
        )
        arc.set_z_index(3)
        arc_lab = plane_label(ANGLE_STR + r"^\circ", WHITE)
        arc_lab.move_to(scr((1.05, 0.32)))
        self.play(Create(arc), run_time=1)
        self.play(FadeIn(arc_lab), run_time=0.5)
        self.wait(6)

        # ---------------- Beat 4: the half-axes (9 s) ----------------
        e1_arrow.clear_updaters()
        e2_arrow.clear_updaters()
        cap4 = caption(
            r"Its long half-axis has length " + SIG1_STR
            + r", its short half-axis length " + SIG2_STR + "."
        )
        self.play(
            FadeOut(VGroup(e1_arrow, e2_arrow, f1, f2, fmark,
                           ae1_lab, ae2_lab, arc, arc_lab)),
            FadeOut(cap3),
            run_time=0.5,
        )
        self.play(FadeIn(cap4), run_time=0.5)

        long_seg = Line(O, scr(LONG_END), color=TEAL, stroke_width=5)
        long_seg.set_z_index(1)
        long_lab = plane_label(SIG1_STR, TEAL)
        long_lab.move_to(beyond(long_lab, scr(LONG_END / 2), d3(-U2), gap=0.15))

        short_seg = Line(O, scr(SHORT_END), color=PINK, stroke_width=5)
        short_seg.set_z_index(1)
        short_lab = plane_label(SIG2_STR, PINK)
        short_lab.move_to(beyond(short_lab, scr(SHORT_END / 2), d3(-U1), gap=0.15))

        self.play(Create(long_seg), FadeIn(long_lab), run_time=1)
        self.play(Create(short_seg), FadeIn(short_lab), run_time=1)

        mark_axes = right_angle_mark(U1, U2)
        self.play(Create(mark_axes), run_time=0.5)
        self.wait(5.5)
