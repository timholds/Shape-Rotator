from manim import *
import numpy as np

# ------------------------------------------------------------------
# Plane geometry (style guide): plane origin at screen (-2, -0.2),
# 1 plane unit = 1 screen unit.
# ------------------------------------------------------------------
ORIG = np.array([-2.0, -0.2, 0.0])


def P(x, y):
    """Screen point of plane point (x, y)."""
    return ORIG + np.array([float(x), float(y), 0.0])


SQ5 = np.sqrt(5.0)
A_MAT = np.array([[2.0, 2.0], [-1.0, 2.0]])
VT_INT = np.array([[1, 2], [-2, 1]])          # V^T = VT_INT / sqrt5
U_INT = np.array([[2, -1], [1, 2]])           # U   = U_INT / sqrt5
S_INT = np.array([[3, 0], [0, 2]])
S_MAT = S_INT.astype(float)
VT_MAT = VT_INT / SQ5
U_MAT = U_INT / SQ5
assert np.allclose(U_MAT @ S_MAT @ VT_MAT, A_MAT)
assert np.allclose(U_MAT.T @ U_MAT, np.eye(2))
assert np.allclose(VT_MAT @ VT_MAT.T, np.eye(2))

V1 = np.array([1.0, 2.0]) / SQ5
V2 = np.array([-2.0, 1.0]) / SQ5
assert np.allclose(VT_MAT @ V1, [1, 0]) and np.allclose(VT_MAT @ V2, [0, 1])

ANG1 = np.arctan2(VT_MAT[1, 0], VT_MAT[0, 0])   # rotation angle of V^T: -63.43 deg
ANG3 = np.arctan2(U_MAT[1, 0], U_MAT[0, 0])     # rotation angle of U: +26.57 deg
TH_V1 = np.arctan2(V1[1], V1[0])                # direction of v1: 63.43 deg
assert np.isclose(ANG1, -TH_V1)
ROT1 = np.array([[np.cos(ANG1), -np.sin(ANG1)], [np.sin(ANG1), np.cos(ANG1)]])
ROT3 = np.array([[np.cos(ANG3), -np.sin(ANG3)], [np.sin(ANG3), np.cos(ANG3)]])
assert np.allclose(ROT1, VT_MAT) and np.allclose(ROT3, U_MAT)

E1_S = S_MAT @ np.array([1.0, 0.0])   # (3, 0)
E2_S = S_MAT @ np.array([0.0, 1.0])   # (0, 2)
END1 = U_MAT @ E1_S                   # 3 u1 = (2.683, 1.342)
END2 = U_MAT @ E2_S                   # 2 u2 = (-0.894, 1.789)
assert np.allclose(END1, A_MAT @ V1) and np.allclose(END2, A_MAT @ V2)
assert np.allclose(END1, [6 / SQ5, 3 / SQ5]) and np.allclose(END2, [-2 / SQ5, 4 / SQ5])

DEG1 = f"{abs(np.degrees(ANG1)):.1f}"   # "63.4"
DEG3 = f"{np.degrees(ANG3):.1f}"        # "26.6"

# ------------------------------------------------------------------
# Layout constants
# ------------------------------------------------------------------
XR = config.frame_width / 2
YR = config.frame_height / 2
CAPTION_Y = -3.3
SIDE_X = 4.55
SIDE_MAX_W = 4.6
R_TURN = 1.4
Z_GRID, Z_OUTLINE, Z_CURVE, Z_ARROW, Z_BAND, Z_TEXT = 0, 1, 2, 3, 5, 6


def bmat(M):
    rows = [" & ".join(str(int(v)) for v in row) for row in M]
    return r"\begin{bmatrix} " + r" \\ ".join(rows) + r" \end{bmatrix}"


def make_grid(color, width, opacity, axis_color, axis_width, axis_opacity):
    g = NumberPlane(
        x_range=(-12, 12, 1),
        y_range=(-12, 12, 1),
        x_length=24,
        y_length=24,
        background_line_style={
            "stroke_color": color,
            "stroke_width": width,
            "stroke_opacity": opacity,
        },
        axis_config={
            "stroke_color": axis_color,
            "stroke_width": axis_width,
            "stroke_opacity": axis_opacity,
        },
    )
    g.shift(ORIG - g.c2p(0, 0))
    g.set_z_index(Z_GRID)
    return g


def band(x0, x1, y0, y1):
    r = Rectangle(width=x1 - x0, height=y1 - y0, stroke_width=0,
                  fill_color=BLACK, fill_opacity=1)
    r.move_to([(x0 + x1) / 2, (y0 + y1) / 2, 0])
    r.set_z_index(Z_BAND)
    return r


def vec_arrow(end_plane, color):
    a = Arrow(ORIG, P(*end_plane), buff=0, stroke_width=6, tip_length=0.2,
              max_tip_length_to_length_ratio=0.25,
              max_stroke_width_to_length_ratio=10, color=color)
    a.set_z_index(Z_ARROW)
    return a


def plane_label(tex, color):
    m = MathTex(tex, font_size=26, color=color)
    m.add_background_rectangle(color=BLACK, opacity=0.7, buff=0.05)
    m.set_z_index(Z_TEXT)
    return m


def place_beyond(mob, tip_screen, direction, gap=0.15):
    """Put mob just beyond an arrow tip, along the arrow direction."""
    d = np.array([direction[0], direction[1], 0.0])
    d = d / np.linalg.norm(d)
    hp = abs(d[0]) * mob.width / 2 + abs(d[1]) * mob.height / 2
    mob.move_to(tip_screen + d * (gap + hp))
    return mob


def place_outside_arc(mob, angle, radius=R_TURN, gap=0.15):
    """Put mob outside a circular arc of given radius, in direction angle."""
    d = np.array([np.cos(angle), np.sin(angle), 0.0])
    hp = abs(d[0]) * mob.width / 2 + abs(d[1]) * mob.height / 2
    mob.move_to(ORIG + d * (radius + gap + hp))
    return mob


def turn_arrow(theta0, theta1, frac):
    """Curved WHITE arrow at radius R_TURN from theta0 towards theta1,
    drawn up to fraction frac, with its tip at the current angle."""
    s = 1.0 if theta1 > theta0 else -1.0
    total = abs(theta1 - theta0)
    sweep = max(total * frac, 0.02 / R_TURN)
    phi = theta0 + s * sweep
    L = min(0.2, R_TURN * sweep)
    phib = phi - s * L / R_TURN
    tip_pt = ORIG + R_TURN * np.array([np.cos(phi), np.sin(phi), 0.0])
    base = ORIG + R_TURN * np.array([np.cos(phib), np.sin(phib), 0.0])
    d = tip_pt - base
    d = d / np.linalg.norm(d)
    n = np.array([-d[1], d[0], 0.0])
    w = 0.5 * L
    tip = Polygon(tip_pt, base + w * n, base - w * n, color=WHITE,
                  stroke_width=0, fill_color=WHITE, fill_opacity=1)
    arc_ang = phib - theta0
    if abs(arc_ang) < 1e-3:
        arc_ang = s * 1e-3
    arc = Arc(radius=R_TURN, start_angle=theta0, angle=arc_ang,
              arc_center=ORIG, stroke_width=2, color=WHITE)
    g = VGroup(arc, tip)
    g.set_z_index(Z_ARROW)
    return g


def turn_anim(mob, theta0, theta1, run_time=3.0):
    # rate is applied here (smooth), matching Rotate's default rate function
    def upd(m, a):
        m.become(turn_arrow(theta0, theta1, smooth(a)))
    return UpdateFromAlphaFunc(mob, upd, rate_func=linear, run_time=run_time)


def tex_line(parts):
    strs = []
    cols = []
    for p in parts:
        if isinstance(p, tuple):
            strs.append(p[0])
            cols.append(p[1])
        else:
            strs.append(p)
            cols.append(WHITE)
    t = Tex(*strs, font_size=30)
    for i, c in enumerate(cols):
        t[i].set_color(c)
    return t


def make_caption(layouts, max_w=12.8):
    cap = None
    for lines in layouts:
        cap = VGroup(*[tex_line(l) for l in lines]).arrange(DOWN, buff=0.16)
        if cap.width <= max_w:
            break
    if cap.width > max_w:
        cap.scale_to_fit_width(max_w)
    if cap.height > 0.9:
        cap.scale_to_fit_height(0.9)
    cap.move_to([0, CAPTION_Y, 0])
    cap.set_z_index(Z_TEXT)
    return cap


def side(mob, y):
    if mob.width > SIDE_MAX_W:
        mob.scale_to_fit_width(SIDE_MAX_W)
    mob.move_to([SIDE_X, y, 0])
    mob.set_z_index(Z_TEXT)
    return mob


V1T = r"$\mathbf{v}_1$"
V2T = r"$\mathbf{v}_2$"
U1T = r"$\mathbf{u}_1$"
U2T = r"$\mathbf{u}_2$"


class Part3(Scene):
    def construct(self):
        # ---------------- frame layout ----------------
        static_grid = make_grid(GREY, 1, 0.3, GREY_B, 1.5, 0.6)
        moving_grid = make_grid(BLUE_D, 1.5, 0.6, BLUE_D, 1.5, 0.6)
        title_band = band(-XR, XR, 3.0, YR)
        caption_band = band(-XR, XR, -YR, -2.8)
        side_band = band(2.0, XR, -2.8, 3.0)

        # target outline: the image of the unit circle under A
        ell = Circle(radius=1).move_to(ORIG)
        ell.apply_matrix(A_MAT, about_point=ORIG)
        dashed = DashedVMobject(ell, num_dashes=60)
        dashed.set_stroke(YELLOW, width=3, opacity=0.5)
        dashed.set_z_index(Z_OUTLINE)

        circle = Circle(radius=1, color=YELLOW, stroke_width=4).move_to(ORIG)
        circle.set_fill(opacity=0)
        circle.set_z_index(Z_CURVE)

        teal = vec_arrow(V1, TEAL)
        pink = vec_arrow(V2, PINK)

        lab_v1 = place_beyond(plane_label(r"\mathbf{v}_1", TEAL), P(*V1), V1)
        lab_v2 = place_beyond(plane_label(r"\mathbf{v}_2", PINK), P(*V2), V2)

        title = Text("Rotate, stretch, rotate", font_size=40)
        title.move_to([0, 3.4, 0]).set_z_index(Z_TEXT)

        formula = MathTex("A", "=", "U", r"\;\Sigma", r"\;V^{\top}", font_size=44)
        side(formula, 2.2)
        order_arrow = Arrow([6.0, 1.6, 0], [3.9, 1.6, 0], buff=0, stroke_width=2,
                            tip_length=0.2, max_stroke_width_to_length_ratio=10,
                            color=WHITE)
        order_arrow.set_z_index(Z_TEXT)

        vt_tex = side(MathTex(r"V^{\top} = \tfrac{1}{\sqrt{5}}" + bmat(VT_INT), font_size=34), 0.3)
        s_tex = side(MathTex(r"\Sigma = " + bmat(S_INT), font_size=34), 0.3)
        u_tex = side(MathTex(r"U = \tfrac{1}{\sqrt{5}}" + bmat(U_INT), font_size=34), 0.3)

        def box_on(part):
            b = SurroundingRectangle(part, color=YELLOW, buff=0.08)
            b.set_z_index(Z_TEXT)
            return b

        # ---------------- captions ----------------
        cap1 = make_caption([
            [[r"Three moves, applied right to left: $V^{\top}$, then $\Sigma$, then $U$."]],
            [[r"Three moves, applied right to left:"],
             [r"$V^{\top}$, then $\Sigma$, then $U$."]],
        ])
        cap2 = make_caption([
            [[rf"Step 1: $V^{{\top}}$ rotates ${DEG1}^\circ$ clockwise, taking ",
              (V1T, TEAL), ", ", (V2T, PINK), " onto the axes."]],
            [[rf"Step 1: $V^{{\top}}$ rotates ${DEG1}^\circ$ clockwise,"],
             ["taking ", (V1T, TEAL), ", ", (V2T, PINK), " onto the axes."]],
        ])
        cap3 = make_caption([
            [[r"Step 2: $\Sigma$ stretches the $x$-direction by 3 and the $y$-direction by 2."]],
            [[r"Step 2: $\Sigma$ stretches the $x$-direction by 3"],
             [r"and the $y$-direction by 2."]],
        ])
        cap4 = make_caption([
            [[rf"Step 3: $U$ rotates ${DEG3}^\circ$ counterclockwise, onto ",
              (U1T, TEAL), " and ", (U2T, PINK), "."]],
            [[rf"Step 3: $U$ rotates ${DEG3}^\circ$ counterclockwise,"],
             ["onto ", (U1T, TEAL), " and ", (U2T, PINK), "."]],
        ])
        cap5 = make_caption([
            [[r"Rotate, stretch, rotate: exactly what $A$ does in one step."]],
            [[r"Rotate, stretch, rotate:"],
             [r"exactly what $A$ does in one step."]],
        ])

        # ---------------- beat 1: redraw + formula (9 s) ----------------
        self.add(static_grid, moving_grid, dashed, circle, teal, pink,
                 lab_v1, lab_v2, title_band, caption_band, side_band)
        self.play(FadeIn(title), run_time=1.0)
        self.play(Write(formula), run_time=1.5)
        self.play(GrowArrow(order_arrow), run_time=0.7)
        self.play(FadeIn(cap1), run_time=0.5)
        self.wait(5.3)

        # ---------------- beat 2: V^T rotates (13 s) ----------------
        self.play(FadeOut(lab_v1), FadeOut(lab_v2), FadeOut(cap1), run_time=0.5)
        self.play(FadeIn(cap2), run_time=0.5)
        box = box_on(formula[4])
        self.play(Create(box), Write(vt_tex), run_time=1.2)
        self.wait(3.0)
        turn1 = turn_arrow(TH_V1, 0.0, 0.0)
        self.play(
            Rotate(moving_grid, angle=ANG1, about_point=ORIG),
            Rotate(circle, angle=ANG1, about_point=ORIG),
            Rotate(teal, angle=ANG1, about_point=ORIG),
            Rotate(pink, angle=ANG1, about_point=ORIG),
            turn_anim(turn1, TH_V1, 0.0),
            run_time=3.0,
        )
        lab63 = place_outside_arc(plane_label(DEG1 + r"^\circ", WHITE), TH_V1 / 2)
        self.play(FadeIn(lab63), run_time=0.5)
        self.wait(4.3)

        # ---------------- beat 3: Sigma stretches (11 s) ----------------
        self.play(FadeOut(turn1), FadeOut(lab63), FadeOut(cap2), run_time=0.5)
        self.play(Transform(box, box_on(formula[3])), FadeTransform(vt_tex, s_tex),
                  run_time=1.0)
        self.play(FadeIn(cap3), run_time=0.5)
        self.wait(2.0)
        lab_x3 = plane_label(r"\times 3", TEAL)
        lab_x3.move_to(P(E1_S[0] / 2, -(0.15 + lab_x3.height / 2)))
        lab_x2 = plane_label(r"\times 2", PINK)
        lab_x2.move_to(P(-(0.15 + lab_x2.width / 2), E2_S[1] / 2))

        def late(t):
            return smooth(float(np.clip(2 * t - 1, 0, 1)))

        self.play(
            ApplyMatrix(S_MAT, moving_grid, about_point=ORIG),
            ApplyMatrix(S_MAT, circle, about_point=ORIG),
            Transform(teal, vec_arrow(E1_S, TEAL)),
            Transform(pink, vec_arrow(E2_S, PINK)),
            FadeIn(lab_x3, rate_func=late),
            FadeIn(lab_x2, rate_func=late),
            run_time=3.0,
        )
        self.wait(4.0)

        # ---------------- beat 4: U rotates (12 s) ----------------
        self.play(FadeOut(lab_x3), FadeOut(lab_x2), FadeOut(cap3), run_time=0.5)
        self.play(Transform(box, box_on(formula[2])), FadeTransform(s_tex, u_tex),
                  run_time=1.0)
        self.play(FadeIn(cap4), run_time=0.5)
        self.wait(2.5)
        turn2 = turn_arrow(0.0, ANG3, 0.0)
        self.play(
            Rotate(moving_grid, angle=ANG3, about_point=ORIG),
            Rotate(circle, angle=ANG3, about_point=ORIG),
            Rotate(teal, angle=ANG3, about_point=ORIG),
            Rotate(pink, angle=ANG3, about_point=ORIG),
            turn_anim(turn2, 0.0, ANG3),
            run_time=3.0,
        )
        lab26 = place_outside_arc(plane_label(DEG3 + r"^\circ", WHITE), 0.43 * ANG3)
        self.play(FadeIn(lab26), run_time=0.5)
        self.wait(4.0)

        # ---------------- beat 5: lands on the target (7 s) ----------------
        self.play(FadeOut(turn2), FadeOut(lab26), FadeOut(cap4), run_time=0.5)
        lab_3u1 = place_beyond(plane_label(r"3\mathbf{u}_1", TEAL), P(*END1), END1)
        lab_2u2 = place_beyond(plane_label(r"2\mathbf{u}_2", PINK), P(*END2), END2)
        self.play(FadeIn(lab_3u1), FadeIn(lab_2u2), FadeIn(cap5), run_time=0.7)
        self.play(Indicate(dashed, color=YELLOW, scale_factor=1.1), run_time=1.5)
        self.wait(4.3)
