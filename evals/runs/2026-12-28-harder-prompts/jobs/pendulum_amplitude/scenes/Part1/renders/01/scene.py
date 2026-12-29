from manim import *
import math

# ------------------------------------------------------------------
# Physics (style guide): theta'' = -(g/L) sin(theta), g/L = pi^2 s^-2,
# released from rest, RK4 with step 1/600 s.  T0 = 2*pi/sqrt(g/L) = 2 s.
# ------------------------------------------------------------------
G_OVER_L = np.pi ** 2
DT = 1.0 / 600.0
T0 = 2 * np.pi / np.sqrt(G_OVER_L)  # = 2.000 s


def agm(a, b):
    while abs(a - b) > 1e-12:
        a, b = (a + b) / 2.0, math.sqrt(a * b)
    return a


def exact_period(theta0_deg):
    return T0 / agm(1.0, math.cos(math.radians(theta0_deg) / 2.0))


def simulate(theta0_deg, t_end=6.0):
    n = int(round(t_end / DT))
    k = G_OVER_L
    th = math.radians(theta0_deg)
    w = 0.0
    out = np.empty(n + 1)
    out[0] = th
    for i in range(n):
        v1 = w
        a1 = -k * math.sin(th)
        v2 = w + 0.5 * DT * a1
        a2 = -k * math.sin(th + 0.5 * DT * v1)
        v3 = w + 0.5 * DT * a2
        a3 = -k * math.sin(th + 0.5 * DT * v2)
        v4 = w + DT * a3
        a4 = -k * math.sin(th + DT * v3)
        th += DT / 6.0 * (v1 + 2 * v2 + 2 * v3 + v4)
        w += DT / 6.0 * (a1 + 2 * a2 + 2 * a3 + a4)
        out[i + 1] = th
    times = np.arange(n + 1) * DT
    return times, out


# ------------------------------------------------------------------
# Layout constants (style guide)
# ------------------------------------------------------------------
TITLE_Y = 3.4
CAPTION_Y = -3.3
ROD_LEN = 2.6
BOB_R = 0.18
PIVOT_A = (-3.5, 2.2)
PIVOT_B = (2.5, 2.2)
LABEL_Y = -1.1
PERIOD_Y = -1.6
TIMER_POS = np.array([-0.5, -2.1, 0.0])


def caption(s):
    t = Text(s, font_size=30)
    if t.width > 13.0:
        t.scale_to_fit_width(13.0)
    return t.move_to([0, CAPTION_Y, 0])


class Pendulum:
    """Style-guide pendulum whose angle comes from a tracker or a trajectory."""

    def __init__(self, pivot, color, length=ROD_LEN):
        self.pivot = np.array([pivot[0], pivot[1], 0.0])
        self.length = length
        self.theta = ValueTracker(0.0)  # radians
        self.traj = None
        self.clock = None
        self.ceiling = Line(
            self.pivot + LEFT * 0.6 + UP * 0.05,
            self.pivot + RIGHT * 0.6 + UP * 0.05,
            color=GREY, stroke_width=3,
        )
        self.vertical = DashedLine(
            self.pivot, self.pivot + DOWN * length, color=GREY, stroke_width=2
        )
        self.rod = Line(self.pivot, self.bob_pos(), color=WHITE, stroke_width=3)
        self.pivot_dot = Dot(self.pivot, radius=0.05, color=GREY)
        self.bob = Dot(self.bob_pos(), radius=BOB_R, color=color)
        self.rod.add_updater(lambda m: m.put_start_and_end_on(self.pivot, self.bob_pos()))
        self.bob.add_updater(lambda m: m.move_to(self.bob_pos()))

    def angle(self):
        if self.traj is not None:
            times, vals = self.traj
            return float(np.interp(self.clock.get_value(), times, vals))
        return self.theta.get_value()

    def bob_pos(self):
        a = self.angle()
        return self.pivot + self.length * np.array([math.sin(a), -math.cos(a), 0.0])

    def start_swing(self, traj, clock):
        self.traj = traj
        self.clock = clock

    def freeze(self):
        a = self.angle()
        self.traj = None
        self.theta.set_value(a)

    def lines(self):
        return [self.ceiling, self.vertical, self.rod]

    def dots(self):
        return [self.pivot_dot, self.bob]


class Part1(Scene):
    def construct(self):
        ANG_A = 10
        ANG_B1 = 20
        ANG_B2 = 90
        traj_a = simulate(ANG_A)
        traj_b1 = simulate(ANG_B1)
        traj_b2 = simulate(ANG_B2)
        T_a = exact_period(ANG_A)    # 2.004 s
        T_b2 = exact_period(ANG_B2)  # 2.361 s
        pct = round((T_b2 / T0 - 1) * 100)  # 18

        # ---------------- Beat 1: title, textbook formula ----------------
        title = Text("Does swing size change the period?", font_size=40).move_to(UP * TITLE_Y)
        formula = MathTex(r"T = 2\pi\sqrt{\frac{L}{g}}", font_size=60, color=GREEN)
        formula.move_to([0, 0.6, 0])
        # locate the L (numerator) and g (denominator) glyphs geometrically
        H = formula.height
        cands = [m for m in formula[0] if 0.12 * H < m.height < 0.6 * H]
        L_glyph = max(cands, key=lambda m: m.get_center()[1])
        g_glyph = min(cands, key=lambda m: m.get_center()[1])
        cap1 = caption("The textbook period depends only on length L and gravity g.")

        self.play(FadeIn(title), run_time=1.0)
        self.play(Write(formula), run_time=1.5)
        self.play(FadeIn(cap1), Indicate(L_glyph, scale_factor=1.2), run_time=1.0)
        self.play(Indicate(g_glyph, scale_factor=1.2), run_time=1.0)
        self.wait(3.5)

        # ---------------- Beat 2: two pendulums, release angles ----------------
        A = Pendulum(PIVOT_A, BLUE)
        B = Pendulum(PIVOT_B, ORANGE)
        cap2 = caption("Two identical pendulums: only the release angle differs.")

        self.play(FadeOut(formula), FadeOut(cap1), run_time=0.5)
        self.play(
            *[Create(m) for m in A.lines() + B.lines()],
            *[FadeIn(m) for m in A.dots() + B.dots()],
            FadeIn(cap2),
            run_time=1.0,
        )
        self.play(
            A.theta.animate.set_value(math.radians(ANG_A)),
            B.theta.animate.set_value(math.radians(ANG_B1)),
            run_time=1.5,
        )

        label_a = Text(f"released at {ANG_A}°", font_size=26, color=BLUE).move_to([PIVOT_A[0], LABEL_Y, 0])
        label_b = Text(f"released at {ANG_B1}°", font_size=26, color=ORANGE).move_to([PIVOT_B[0], LABEL_Y, 0])

        clock = ValueTracker(0.0)
        timer_left = Text("t = 0.0 s", font_size=30, color=GREY_A).move_to(TIMER_POS).get_left()

        def timer_text():
            v = max(clock.get_value(), 0.0)
            return Text(f"t = {v:.1f} s", font_size=30, color=GREY_A).move_to(
                timer_left, aligned_edge=LEFT
            )

        timer = always_redraw(timer_text)
        self.play(FadeIn(label_a), FadeIn(label_b), FadeIn(timer), run_time=0.8)
        self.wait(3.2)

        # ---------------- Beat 3: first race, 10 deg vs 20 deg ----------------
        cap3 = caption(f"{ANG_A}° and {ANG_B1}°: still in step after 3 periods (6 s).")
        self.play(FadeOut(cap2), run_time=0.3)
        A.start_swing(traj_a, clock)
        B.start_swing(traj_b1, clock)
        self.play(clock.animate.set_value(0.4), FadeIn(cap3), run_time=0.4, rate_func=linear)
        self.play(clock.animate.set_value(6.0), run_time=5.6, rate_func=linear)
        A.freeze()
        B.freeze()
        self.wait(1.7)

        # ---------------- Beat 4: reset, B to 90 deg ----------------
        cap4 = caption(f"Now release the second one from {ANG_B2}°.")
        label_b2 = Text(f"released at {ANG_B2}°", font_size=26, color=ORANGE).move_to([PIVOT_B[0], LABEL_Y, 0])
        self.play(FadeOut(cap3), run_time=0.3)
        clock.set_value(0.0)
        self.play(
            A.theta.animate.set_value(math.radians(ANG_A)),
            B.theta.animate.set_value(math.radians(ANG_B2)),
            ReplacementTransform(label_b, label_b2),
            run_time=1.0,
        )
        self.play(FadeIn(cap4), run_time=0.3)
        self.wait(3.4)

        # ---------------- Beat 5: second race, 10 deg vs 90 deg ----------------
        cap5 = caption("After 6 s they swing on opposite sides.")
        A.start_swing(traj_a, clock)
        B.start_swing(traj_b2, clock)
        self.play(clock.animate.set_value(4.0), run_time=4.0, rate_func=linear)
        self.play(clock.animate.set_value(4.4), FadeOut(cap4), run_time=0.4, rate_func=linear)
        self.play(clock.animate.set_value(4.8), FadeIn(cap5), run_time=0.4, rate_func=linear)
        self.play(clock.animate.set_value(6.0), run_time=1.2, rate_func=linear)
        A.freeze()
        B.freeze()
        self.wait(3.0)

        # ---------------- Beat 6: the periods ----------------
        per_a = Text(f"period {T_a:.3f} s", font_size=26, color=BLUE).move_to([PIVOT_A[0], PERIOD_Y, 0])
        per_b = Text(f"period {T_b2:.3f} s", font_size=26, color=ORANGE).move_to([PIVOT_B[0], PERIOD_Y, 0])
        cap6 = caption(f"Textbook value: {T0:.3f} s. The {ANG_B2}° swing takes {pct}% longer.")
        self.play(FadeIn(per_a), FadeIn(per_b), run_time=0.8)
        self.play(Indicate(per_b, scale_factor=1.2), run_time=1.0)
        self.play(FadeOut(cap5), run_time=0.3)
        self.play(FadeIn(cap6), run_time=0.3)
        self.wait(5.6)
