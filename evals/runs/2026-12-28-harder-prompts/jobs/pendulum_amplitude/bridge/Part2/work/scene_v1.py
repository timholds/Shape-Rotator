from manim import *
import numpy as np

# ---------------------------------------------------------------- constants
PIVOT = np.array([-3.6, 2.7, 0.0])   # shared pendulum pivot (style guide)
ROD_LEN = 2.7                         # shared rod length
FORCE_SCALE = 3.0                     # screen units per mg
BOB_R = 0.18
ARC_R = 0.6
TITLE_Y = 3.4
CAP_Y = -3.3
G_OVER_L = PI ** 2                    # g/L = pi^2 s^-2  ->  T0 = 2.000 s


# ---------------------------------------------------------------- physics
def integrate(theta0_deg, t_end, dt=1.0 / 600.0):
    """RK4 for theta'' = -pi^2 sin(theta), released from rest. Returns (t, theta_deg)."""
    n = int(round(t_end / dt))
    th, om = np.radians(theta0_deg), 0.0
    out = np.empty(n + 1)
    out[0] = th
    k = G_OVER_L
    for i in range(n):
        k1t, k1o = om, -k * np.sin(th)
        k2t, k2o = om + 0.5 * dt * k1o, -k * np.sin(th + 0.5 * dt * k1t)
        k3t, k3o = om + 0.5 * dt * k2o, -k * np.sin(th + 0.5 * dt * k2t)
        k4t, k4o = om + dt * k3o, -k * np.sin(th + dt * k3t)
        th += dt / 6.0 * (k1t + 2 * k2t + 2 * k3t + k4t)
        om += dt / 6.0 * (k1o + 2 * k2o + 2 * k3o + k4o)
        out[i + 1] = th
    return np.linspace(0.0, n * dt, n + 1), np.degrees(out)


# ---------------------------------------------------------------- geometry helpers
def bob_pos(theta_deg):
    th = np.radians(theta_deg)
    return PIVOT + ROD_LEN * np.array([np.sin(th), -np.cos(th), 0.0])


def make_rod(theta_deg):
    r = Line(PIVOT, bob_pos(theta_deg), color=WHITE, stroke_width=3)
    r.set_z_index(1)
    return r


def make_bob(theta_deg, color):
    b = Dot(bob_pos(theta_deg), radius=BOB_R, color=color)
    b.set_z_index(3)
    return b


def make_arc(theta_deg):
    a = Arc(radius=ARC_R, start_angle=-PI / 2, angle=np.radians(theta_deg),
            arc_center=PIVOT, color=GREY_B, stroke_width=3)
    a.set_z_index(0)
    return a


def tangent_dir(theta_deg):
    th = np.radians(theta_deg)
    return np.array([-np.cos(th), -np.sin(th), 0.0])   # back toward the bottom


def make_tangent_arrow(theta_deg):
    start = bob_pos(theta_deg)
    length = FORCE_SCALE * np.sin(np.radians(theta_deg))
    a = Arrow(start, start + length * tangent_dir(theta_deg), buff=0, color=RED)
    a.set_z_index(2)
    return a


def make_dashed_arrow(start, end, color=GREY, tip_len=0.3, tip_w=0.3):
    d = end - start
    u = d / np.linalg.norm(d)
    n = np.array([-u[1], u[0], 0.0])
    base = end - u * tip_len
    line = DashedLine(start, base, color=color, stroke_width=4, dash_length=0.12)
    tip = Polygon(end, base + n * tip_w / 2, base - n * tip_w / 2,
                  stroke_width=0, fill_color=color, fill_opacity=1)
    g = VGroup(line, tip)
    g.set_z_index(2)
    return g


def make_caption(s, color=WHITE):
    if "$" in s:
        m = Tex(s, font_size=30, color=color)
    else:
        m = Text(s, font_size=30, color=color)
    if m.width > 13.0:
        m.scale_to_fit_width(13.0)
    m.move_to(np.array([0.0, CAP_Y, 0.0]))
    return m


class Part2(Scene):
    def swap_caption(self, new):
        if self.cap is not None:
            self.play(FadeOut(self.cap), run_time=0.3)
        self.play(FadeIn(new), run_time=0.3)
        self.cap = new

    def construct(self):
        self.cap = None

        # ============================================================ BEAT 1 (11 s)
        title = Text("Why small swings keep the same time", font_size=40)
        title.move_to(np.array([0.0, TITLE_Y, 0.0]))

        ceiling = Line(PIVOT + LEFT * 0.6, PIVOT + RIGHT * 0.6, color=GREY, stroke_width=3)
        pivot_dot = Dot(PIVOT, radius=0.05, color=GREY).set_z_index(4)
        vline = DashedLine(PIVOT, PIVOT + DOWN * ROD_LEN, color=GREY, stroke_width=2,
                           dash_length=0.1)

        th = ValueTracker(30.0)
        rod1 = make_rod(30)
        bob1 = make_bob(30, BLUE)
        arc = make_arc(30)

        mid = np.radians(15)
        theta_lbl = MathTex(r"\theta", font_size=26)
        theta_lbl.move_to(PIVOT + 1.0 * np.array([np.sin(mid), -np.cos(mid), 0.0]))

        bp = bob_pos(30)
        grav = Arrow(bp, bp + DOWN * FORCE_SCALE, buff=0, color=RED).set_z_index(2)
        mg_lbl = MathTex(r"mg", font_size=26)
        mg_lbl.next_to(grav.get_center() + DOWN * 0.7, RIGHT, buff=0.2)

        rod_dir = np.array([np.sin(np.radians(30)), -np.cos(np.radians(30)), 0.0])
        rod_arrow = make_dashed_arrow(bp, bp + FORCE_SCALE * np.cos(np.radians(30)) * rod_dir)
        tan_arrow = make_tangent_arrow(30)
        mgsin_lbl = MathTex(r"mg\sin\theta", font_size=26)
        mgsin_lbl.move_to(np.array([-3.4, -0.8, 0.0]))

        self.play(FadeIn(title), run_time=1.0)
        self.play(Create(ceiling), FadeIn(pivot_dot), Create(vline), run_time=0.8)
        self.play(Create(rod1), GrowFromCenter(bob1), run_time=0.8)
        self.play(Create(arc), FadeIn(theta_lbl), run_time=0.8)
        self.play(GrowArrow(grav), run_time=1.0)
        self.play(FadeIn(mg_lbl), run_time=0.5)
        self.wait(0.5)
        self.play(TransformFromCopy(grav, rod_arrow), TransformFromCopy(grav, tan_arrow),
                  run_time=1.5)
        self.play(FadeIn(mgsin_lbl), run_time=0.6)
        self.play(Indicate(tan_arrow, color=RED, scale_factor=1.2), run_time=1.0)
        cap1 = make_caption(
            r"Only the part of gravity along the arc pulls it back: $mg\sin\theta$.")
        self.play(FadeIn(cap1), run_time=0.5)
        self.cap = cap1
        self.wait(2.0)

        # ============================================================ BEAT 2 (12 s)
        axes = Axes(x_range=[0, 90, 15], y_range=[0, 1.6, 0.5], x_length=5.0, y_length=4.0,
                    tips=False, axis_config={"color": GREY_B})
        axes.shift(np.array([0.9, -2.0, 0.0]) - axes.c2p(0, 0))

        xlabels = VGroup(*[
            MathTex(rf"{d}^\circ", font_size=24).next_to(axes.c2p(d, 0), DOWN, buff=0.22)
            for d in (30, 60, 90)
        ])
        ylabels = VGroup(*[
            MathTex(f"{v:.1f}", font_size=24).next_to(axes.c2p(0, v), LEFT, buff=0.2)
            for v in (0.5, 1.0, 1.5)
        ])
        xaxis_lbl = MathTex(r"\theta", font_size=26).next_to(xlabels[-1], RIGHT, buff=0.25)

        green_line = axes.plot(lambda x: np.radians(x), x_range=[0, 90], color=GREEN)
        yellow_curve = axes.plot(lambda x: np.sin(np.radians(x)), x_range=[0, 90], color=YELLOW)
        gl_lbl = MathTex(r"\theta", font_size=26, color=GREEN)
        gl_lbl.next_to(axes.c2p(90, np.radians(90)), RIGHT, buff=0.15)
        yc_lbl = MathTex(r"\sin\theta", font_size=26, color=YELLOW)
        yc_lbl.next_to(axes.c2p(90, 1.0), RIGHT, buff=0.15)

        p0 = axes.c2p(0, 0)
        p1 = axes.c2p(20, 1.6)
        shade = Rectangle(width=p1[0] - p0[0], height=p1[1] - p0[1],
                          fill_color=GREEN, fill_opacity=0.15, stroke_width=0)
        shade.move_to((p0 + p1) / 2)
        shade.set_z_index(-1)

        r10 = np.radians(10)
        readout10 = MathTex(
            rf"\text{{At }} 10^\circ:\ \theta = {r10:.4f}\text{{ rad}},\ \sin\theta = {np.sin(r10):.4f}",
            font_size=26)
        readout10.move_to(np.array([3.4, 2.4, 0.0]))

        self.play(FadeOut(grav), FadeOut(mg_lbl), FadeOut(rod_arrow), run_time=0.8)
        self.play(Create(axes), FadeIn(xlabels), FadeIn(ylabels), FadeIn(xaxis_lbl),
                  run_time=1.0)
        self.play(Create(green_line), Create(yellow_curve), run_time=2.0)
        self.play(FadeIn(gl_lbl), FadeIn(yc_lbl), run_time=0.6)
        self.swap_caption(make_caption(
            r"For small angles, $\sin\theta$ is almost exactly $\theta$ (in radians)."))
        self.play(FadeIn(shade), run_time=0.8)
        self.wait(0.8)
        self.play(FadeIn(readout10), run_time=0.8)
        self.wait(4.6)

        # ============================================================ BEAT 3 (10 s)
        formula = MathTex(r"mg\sin\theta", r"\approx", r"mg\,\theta", font_size=40)
        formula[2].set_color(GREEN)
        formula.move_to(np.array([-3.6, -2.2, 0.0]))

        self.play(FadeOut(readout10), TransformMatchingTex(mgsin_lbl, formula),
                  FadeOut(theta_lbl), run_time=1.0)

        rod1.add_updater(lambda m: m.put_start_and_end_on(PIVOT, bob_pos(th.get_value())))
        bob1.add_updater(lambda m: m.move_to(bob_pos(th.get_value())))
        arc.add_updater(lambda m: m.become(make_arc(th.get_value())))
        tan_arrow.add_updater(lambda m: m.become(make_tangent_arrow(th.get_value())))

        self.play(th.animate.set_value(10.0), run_time=1.5)

        def make_pull_readout():
            a = th.get_value()
            p = np.sin(np.radians(a))
            m = MathTex(rf"\theta = {a:.0f}^\circ \qquad \text{{pull}} = {p:.2f}\,mg",
                        font_size=26)
            m.move_to(np.array([-3.6, -1.4, 0.0]))
            return m

        pull_readout = always_redraw(make_pull_readout)
        self.play(FadeIn(pull_readout), run_time=0.5)
        self.swap_caption(make_caption(
            "Twice as far from the bottom: almost exactly twice the pull."))
        self.wait(1.0)
        self.play(th.animate.set_value(20.0), run_time=2.0)
        self.wait(3.4)

        # ============================================================ BEAT 4 (8 s)
        for m in (rod1, bob1, arc, tan_arrow, pull_readout):
            m.clear_updaters()
        self.play(FadeOut(tan_arrow), FadeOut(pull_readout), FadeOut(vline), FadeOut(arc),
                  run_time=0.8)
        self.play(bob1.animate.set_color(ORANGE), run_time=0.6)

        rod2 = make_rod(10)
        bob2 = make_bob(10, BLUE)
        self.play(GrowFromPoint(rod2, PIVOT), GrowFromPoint(bob2, PIVOT), run_time=1.0)

        ts, traj20 = integrate(20.0, 4.0)
        _, traj10 = integrate(10.0, 4.0)
        t_tr = ValueTracker(0.0)

        def ang20():
            return np.interp(t_tr.get_value(), ts, traj20)

        def ang10():
            return np.interp(t_tr.get_value(), ts, traj10)

        self.swap_caption(make_caption(
            "Twice the pull, twice the speed: they reach the bottom together."))

        rod1.add_updater(lambda m: m.put_start_and_end_on(PIVOT, bob_pos(ang20())))
        bob1.add_updater(lambda m: m.move_to(bob_pos(ang20())))
        rod2.add_updater(lambda m: m.put_start_and_end_on(PIVOT, bob_pos(ang10())))
        bob2.add_updater(lambda m: m.move_to(bob_pos(ang10())))

        self.play(t_tr.animate.set_value(4.0), run_time=4.0, rate_func=linear)
        for m in (rod1, bob1, rod2, bob2):
            m.clear_updaters()
        self.wait(1.0)

        # ============================================================ BEAT 5 (6 s)
        self.swap_caption(make_caption(
            "Pull proportional to distance: every small swing takes the same time.",
            color=YELLOW))
        self.play(Indicate(formula), run_time=1.0)
        self.wait(4.4)
