from manim import *
import numpy as np

# ---------------- constants (scene 3: 2D) ----------------
O = np.array([-4.0, -0.6, 0.0])          # origin of the left panel
S = 1.4                                   # screen units per unit
G = np.array([0.9, 1.2, 0.0])             # grad f at P
G_LEN = float(np.linalg.norm(G))          # 1.5
G_ANGLE = float(np.arctan2(G[1], G[0]))   # 53.13 deg
G_TIP = O + S * G                         # O + (1.26, 1.68)
THETA0 = -np.degrees(G_ANGLE)             # u = (1, 0)  ->  theta = -53.13 deg
SHADOW_OFF = 0.13                         # sideways offset of the shadow track

# right panel: theta in [-180, 180] over 6 units, slope in [-1.5, 1.5] over 3.6 units
GX0, GW = 0.3, 6.0
GYC, GH = -0.4, 3.6


def c2p(theta_deg, s):
    return np.array([GX0 + (theta_deg + 180.0) / 360.0 * GW, GYC + s * GH / 3.0, 0.0])


def u_vec(theta_deg):
    phi = G_ANGLE + np.radians(theta_deg)
    return np.array([np.cos(phi), np.sin(phi), 0.0])


def cw_perp(u):
    # u rotated by -90 degrees
    return np.array([u[1], -u[0], 0.0])


def slope_of(theta_deg):
    return G_LEN * np.cos(np.radians(theta_deg))


def make_caption(tex):
    c = Tex(tex, font_size=30, color=WHITE)
    if c.width > 12:
        c.scale_to_fit_width(12)
    c.move_to([0, -3.3, 0])
    return c


class Part3(Scene):
    def construct(self):
        theta = ValueTracker(THETA0)

        def th():
            return theta.get_value()

        # ---------------- formula line 1 ----------------
        f1 = MathTex(r"D_{\mathbf u} f", "=", r"\nabla f", r"\cdot", r"\mathbf u", font_size=34)
        f1[2].set_color(RED)
        f1[4].set_color(GREEN)
        f1.move_to([0, 3.3, 0])

        full = MathTex(
            r"D_{\mathbf u} f", "=", r"\nabla f", r"\cdot", r"\mathbf u",
            "=", r"|\nabla f|\,", r"|\mathbf u|", r"\cos\theta",
            "=", r"1.5\cos\theta",
            font_size=34,
        )
        full[2].set_color(RED)
        full[4].set_color(GREEN)
        full[6].set_color(RED)
        full[7].set_color(GREEN)
        full[10].set_color(ORANGE)
        if full.width > 13:
            full.scale_to_fit_width(13)
        full.move_to([0, 3.3, 0])

        # ---------------- left panel ----------------
        circle = DashedVMobject(
            Circle(radius=S, color=GREY_B, stroke_width=2).move_to(O), num_dashes=48
        )

        def make_u_line():
            u = u_vec(th())
            return Line(O - 2.2 * u, O + 2.2 * u, color=GREY_D, stroke_width=2)

        u_line = always_redraw(make_u_line)

        g_arrow = Arrow(O, G_TIP, buff=0, color=RED, stroke_width=6)
        g_label = MathTex(r"\nabla f = (0.9,\ 1.2)", font_size=26, color=RED)
        g_label.next_to(G_TIP, UP, buff=0.25)

        def make_u_arrow():
            u = u_vec(th())
            return Arrow(O, O + S * u, buff=0, color=GREEN, stroke_width=6)

        u_arrow = always_redraw(make_u_arrow)

        u_label = MathTex(r"\mathbf u", font_size=26, color=GREEN)

        def place_u_label(m):
            u = u_vec(th())
            m.move_to(O + 1.6 * u + 0.38 * cw_perp(u))

        place_u_label(u_label)
        u_label.add_updater(place_u_label)

        def foot_point():
            u = u_vec(th())
            return O + S * float(np.dot(G, u)) * u

        def shadow_offset():
            return SHADOW_OFF * cw_perp(u_vec(th()))

        def make_shadow():
            foot = foot_point()
            if np.linalg.norm(foot - O) < 0.01:
                return VMobject().set_z_index(5)
            off = shadow_offset()
            return Line(O + off, foot + off, color=ORANGE, stroke_width=10).set_z_index(5)

        shadow = always_redraw(make_shadow)
        shadow.set_z_index(5)   # drawn above both arrows

        def make_proj():
            end = foot_point() + shadow_offset()
            if np.linalg.norm(G_TIP - end) < 0.03:
                return VMobject()
            return DashedLine(G_TIP, end, color=GREY_B, stroke_width=2, dash_length=0.08)

        proj = always_redraw(make_proj)

        zero9 = MathTex("0.9", font_size=26, color=ORANGE)
        zero9.next_to(O + np.array([0.63, -SHADOW_OFF, 0]), DOWN, buff=0.2)

        def make_arc():
            t = np.radians(th())
            if abs(t) < 1e-3:
                return VMobject()
            return Arc(radius=0.5, start_angle=G_ANGLE, angle=t, arc_center=O,
                       color=WHITE, stroke_width=3)

        arc = always_redraw(make_arc)

        theta_label = MathTex(r"\theta", font_size=26, color=WHITE)

        def place_theta_label(m):
            a = G_ANGLE + np.radians(th()) / 2
            m.move_to(O + 0.8 * np.array([np.cos(a), np.sin(a), 0.0]))

        place_theta_label(theta_label)
        theta_label.add_updater(place_theta_label)

        # right-angle mark for theta = 90 deg
        uh = u_vec(90.0)
        gh = G / G_LEN
        sq = 0.25
        right_mark = VMobject(stroke_color=WHITE, stroke_width=3)
        right_mark.set_points_as_corners([O + sq * uh, O + sq * (uh + gh), O + sq * gh])

        # ---------------- right panel (graph) ----------------
        corner = c2p(-180, -1.5)
        axis_x = Line(corner, c2p(180, -1.5), color=GREY_B, stroke_width=2)
        axis_y = Line(corner, c2p(-180, 1.5), color=GREY_B, stroke_width=2)
        zero_line = Line(c2p(-180, 0), c2p(180, 0), color=GREY_D, stroke_width=2)
        ticks = VGroup()
        for t in [-90, 0, 90, 180]:
            p = c2p(t, -1.5)
            ticks.add(Line(p + 0.08 * DOWN, p + 0.08 * UP, color=GREY_B, stroke_width=2))
        for s in [0, 1.5]:
            p = c2p(-180, s)
            ticks.add(Line(p + 0.08 * LEFT, p + 0.08 * RIGHT, color=GREY_B, stroke_width=2))

        tick_labels = VGroup()
        for t, tx in [(-180, r"-180^\circ"), (-90, r"-90^\circ"), (0, r"0^\circ"),
                      (90, r"90^\circ"), (180, r"180^\circ")]:
            lab = MathTex(tx, font_size=22, color=GREY_A)
            lab.next_to(c2p(t, -1.5), DOWN, buff=0.28)
            tick_labels.add(lab)
        for s, tx in [(1.5, "1.5"), (-1.5, "-1.5")]:
            lab = MathTex(tx, font_size=22, color=GREY_A)
            lab.next_to(c2p(-180, s), LEFT, buff=0.25)
            tick_labels.add(lab)

        theta_axis_label = MathTex(r"\theta", font_size=26, color=GREY_A)
        theta_axis_label.next_to(c2p(180, -1.5), RIGHT, buff=0.2)
        slope_axis_label = MathTex(r"\text{slope}", font_size=26, color=GREY_A)
        slope_axis_label.next_to(c2p(-180, 1.5), UP, buff=0.2)
        slope_axis_label.align_to(c2p(-180, 1.5) + 0.05 * LEFT, LEFT)

        graph = VGroup(zero_line, axis_x, axis_y, ticks)
        graph_labels = VGroup(tick_labels, theta_axis_label, slope_axis_label)

        dot = Dot(radius=0.08, color=ORANGE)

        def place_dot(m):
            m.move_to(c2p(th(), slope_of(th())))

        place_dot(dot)
        dot.add_updater(place_dot)

        def curve_points(e):
            n = max(2, int((e + 180.0) / 1.5) + 2)
            ts = np.linspace(-180.0, e, n)
            return [c2p(t, slope_of(t)) for t in ts]

        def make_curve():
            e = th()
            if e <= -179.9:
                return VMobject()
            c = VMobject(stroke_color=ORANGE, stroke_width=4)
            c.set_points_as_corners(curve_points(e))
            return c

        peak_line = DashedLine(c2p(-180, 1.5), c2p(180, 1.5), color=ORANGE,
                               stroke_width=3, dash_length=0.12)

        line2 = MathTex(r"\max_{\mathbf u}", r"D_{\mathbf u} f", "=", r"|\nabla f|", "=", "1.5",
                        font_size=34)
        line2[3].set_color(RED)
        line2[5].set_color(ORANGE)
        line2.move_to([0, 2.5, 0])

        # ---------------- captions ----------------
        cap1 = make_caption(r"Since $|\mathbf u| = 1$, $\nabla f \cdot \mathbf u$ is the shadow of $\nabla f$ along $\mathbf u$.")
        cap2 = make_caption(r"$\theta$ is the angle from $\nabla f$ to $\mathbf u$. Here $|\nabla f| = 1.5$.")
        cap3 = make_caption(r"Turn $\mathbf u$ all the way around: slope $= 1.5\cos\theta$.")
        cap4 = make_caption(r"$\theta = 180^\circ$: slope $-1.5$, the steepest way down.")
        cap5 = make_caption(r"$\theta = 90^\circ$: slope $0$, walking along a level curve.")
        cap6 = make_caption(r"Largest at $\theta = 0$: when $\mathbf u$ points along $\nabla f$.")

        # ================= Beat 1 (about 8 s) =================
        self.play(Write(f1), run_time=1.5)
        self.play(Create(circle), Create(u_line), run_time=0.8)
        self.play(GrowArrow(g_arrow), FadeIn(g_label), run_time=0.8)
        self.play(GrowArrow(u_arrow), FadeIn(u_label), run_time=0.7)
        self.play(FadeIn(cap1), run_time=0.4)
        self.add(proj)
        self.add(g_arrow, u_arrow)
        self.play(Create(proj), run_time=0.6)
        self.play(Create(shadow), FadeIn(zero9), run_time=0.8)
        self.wait(2.6)

        # ================= Beat 2 (about 8 s) =================
        self.play(FadeOut(zero9), Create(arc), FadeIn(theta_label), run_time=1.0)
        self.play(ReplacementTransform(f1, full[0:5]), run_time=0.8)
        self.play(Write(full[5:]), run_time=1.5)
        self.play(FadeOut(cap1), run_time=0.4)
        self.play(FadeIn(cap2), run_time=0.4)
        self.wait(4.0)

        # ================= Beat 3 (about 10 s) =================
        self.play(FadeOut(cap2), run_time=0.4)
        self.play(Create(graph), FadeIn(graph_labels), FadeIn(cap3), run_time=1.0)
        self.play(theta.animate.set_value(-180.0), run_time=1.5)
        self.play(FadeIn(dot, scale=0.5), run_time=0.3)
        curve = always_redraw(make_curve)
        self.add(curve, dot)
        self.play(theta.animate.set_value(180.0), run_time=7.0, rate_func=linear)
        curve.clear_updaters()

        # ================= Beat 4 (about 9 s) =================
        self.play(FadeOut(cap3), run_time=0.4)
        self.play(Flash(dot, color=ORANGE, flash_radius=0.15, line_length=0.15),
                  FadeIn(cap4), run_time=0.8)
        self.wait(2.4)
        self.play(theta.animate.set_value(90.0), run_time=2.0)
        self.play(Create(right_mark), FadeOut(cap4), run_time=0.4)
        self.play(FadeIn(cap5), run_time=0.4)
        self.wait(2.6)

        # ================= Beat 5 (about 9 s) =================
        self.play(FadeOut(right_mark), FadeOut(cap5), run_time=0.5)
        # the theta label keeps following the arc and fades as the arc shrinks away
        self.play(theta.animate.set_value(0.0),
                  FadeOut(theta_label, suspend_mobject_updating=False),
                  run_time=2.0)
        self.play(Flash(dot, color=ORANGE, flash_radius=0.15, line_length=0.15),
                  FadeIn(cap6), run_time=1.0)
        self.play(Create(peak_line), run_time=0.8)
        self.play(Write(line2), run_time=1.2)
        self.wait(3.5)
