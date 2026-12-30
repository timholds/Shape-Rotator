from manim import *
import numpy as np

EXH = "#B08968"  # burnt gas and the exhaust valve

# ---------------- engine geometry (style guide) ----------------
CX, CY = -3.0, -1.7   # crank centre
CRANK_R = 0.7
ROD_L = 2.0
HEAD_Y = 1.5
GAS_TOP = 1.47

# ---------------- gauge and stroke card ----------------
G_X, G_BOT, G_TOP = 0.8, -1.6, 2.0
CARD_X = 4.2
SQ_X = [3.3, 3.9, 4.5, 5.1]
STROKE_NAMES = ["Intake", "Compression", "Power", "Exhaust"]
STROKE_COLS = [BLUE, BLUE, ORANGE, EXH]


def pin_y(theta):
    """Height of the piston pin W for crank angle theta (degrees)."""
    t = np.radians(theta)
    return CY + CRANK_R * np.cos(t) + np.sqrt(ROD_L ** 2 - (CRANK_R * np.sin(t)) ** 2)


def crank_pin(theta):
    t = np.radians(theta)
    return np.array([CX + CRANK_R * np.sin(t), CY + CRANK_R * np.cos(t), 0.0])


def gas_height(theta):
    return 1.2 - pin_y(theta)


def state(theta):
    """Strokes 1 and 2 only (theta 0..360). The mix is never lit in this scene."""
    th = float(np.clip(theta, 0.0, 360.0))
    h = gas_height(th)
    if th < 180.0:  # intake
        return {
            "col": BLUE,
            "op": 0.45,
            "p": 1.0,
            "lift_in": max(0.0, 0.3 * np.sin(np.radians(th))),
            "lift_ex": 0.0,
        }
    # compression
    op = 0.45 + 0.5 * (1.6 - h) / 1.4
    return {
        "col": BLUE,
        "op": float(np.clip(op, 0.45, 0.95)),
        "p": max(1.0, (1.6 / h) ** 1.3),
        "lift_in": 0.0,
        "lift_ex": 0.0,
    }


def box(w, h, fill, fill_op, stroke=WHITE, stroke_w=0):
    r = Rectangle(width=w, height=h)
    r.set_fill(fill, opacity=fill_op)
    r.set_stroke(stroke, width=stroke_w)
    return r


def gas_mob(theta):
    s = state(theta)
    y0 = pin_y(theta) + 0.3
    r = box(1.94, GAS_TOP - y0, s["col"], s["op"])
    r.move_to([CX, (y0 + GAS_TOP) / 2, 0])
    return r


def piston_mob(theta):
    return box(1.9, 0.6, GREY_C, 1.0, WHITE, 2).move_to([CX, pin_y(theta), 0])


def rod_mob(theta):
    return Line(crank_pin(theta), [CX, pin_y(theta), 0], color=GREY_A, stroke_width=10)


def arm_mob(theta):
    return Line([CX, CY, 0], crank_pin(theta), color=GREEN, stroke_width=10)


def pins_mob(theta):
    p = crank_pin(theta)
    w = [CX, pin_y(theta), 0]
    return VGroup(
        Dot([CX, CY, 0], radius=0.1, color=WHITE),
        Dot(p, radius=0.1, color=GREEN),
        Dot(p, radius=0.08, color=WHITE),
        Dot(w, radius=0.08, color=WHITE),
    )


def fixed_parts():
    k = dict(color=GREY_B, stroke_width=6)
    walls = VGroup(
        Line([-4.0, -0.8, 0], [-4.0, HEAD_Y, 0], **k),
        Line([-2.0, -0.8, 0], [-2.0, HEAD_Y, 0], **k),
    )
    head = VGroup(
        Line([-4.0, HEAD_Y, 0], [-3.8, HEAD_Y, 0], **k),
        Line([-3.2, HEAD_Y, 0], [-2.8, HEAD_Y, 0], **k),
        Line([-2.2, HEAD_Y, 0], [-2.0, HEAD_Y, 0], **k),
    )
    ports = VGroup(
        *[
            Line([x, HEAD_Y, 0], [x, 2.1, 0], color=GREY_B, stroke_width=4)
            for x in (-3.8, -3.2, -2.8, -2.2)
        ]
    )
    return VGroup(walls, head, ports)


def valve_mob(x, lift, col):
    y = HEAD_Y - lift
    stem = Line([x, y, 0], [x, y + 0.5, 0], color=col, stroke_width=4)
    plate = box(0.56, 0.08, col, 1.0).move_to([x, y, 0])
    return VGroup(stem, plate)


def gauge_fill(p):
    hgt = 0.072 * p
    return box(0.54, hgt, RED, 1.0).move_to([G_X, G_BOT + hgt / 2, 0])


def caption(words):
    t = Text(words, font_size=30, color=WHITE)
    if t.width > 12.8:
        t.scale_to_fit_width(12.8)
    return t.move_to([0, -3.3, 0])


def card_lines(n):
    line1 = Text(f"Stroke {n} of 4", font_size=30, color=GREY_B).move_to([CARD_X, 1.3, 0])
    line2 = Text(STROKE_NAMES[n - 1], font_size=48, color=STROKE_COLS[n - 1]).move_to(
        [CARD_X, 0.5, 0]
    )
    return line1, line2


class Part2(Scene):
    def construct(self):
        theta = ValueTracker(0.0)
        T = theta.get_value

        # ---------- the engine at theta = 0, back to front ----------
        gas = gas_mob(0.0)
        disc = Circle(radius=0.85).move_to([CX, CY, 0])
        disc.set_fill(GREY_E, opacity=1.0)
        disc.set_stroke(GREY_B, width=4)
        arm = arm_mob(0.0)
        rod = rod_mob(0.0)
        piston = piston_mob(0.0)
        pins = pins_mob(0.0)
        fixed = fixed_parts()
        valve_in = valve_mob(-3.5, 0.0, BLUE)
        valve_ex = valve_mob(-2.5, 0.0, EXH)
        plug = box(0.16, 0.6, WHITE, 1.0).move_to([CX, 1.7, 0])

        flow_in = Arrow(
            [-3.5, 2.9, 0],
            [-3.5, 2.2, 0],
            buff=0,
            color=BLUE,
            stroke_width=6,
            max_tip_length_to_length_ratio=0.35,
            max_stroke_width_to_length_ratio=10,
        )

        def set_flow_opacity(m, op):
            m.set_stroke(opacity=op)
            m.get_tip().set_fill(opacity=op)

        set_flow_opacity(flow_in, 0.0)

        engine = VGroup(
            gas, disc, arm, rod, piston, pins, fixed, valve_in, valve_ex, plug, flow_in
        )

        # ---------- pressure gauge ----------
        g_fill = gauge_fill(1.0)
        g_box = Rectangle(width=0.6, height=G_TOP - G_BOT).move_to(
            [G_X, (G_TOP + G_BOT) / 2, 0]
        )
        g_box.set_stroke(WHITE, width=3)
        g_box.set_fill(BLACK, opacity=0.0)
        g_num = Integer(1, font_size=40, color=WHITE).move_to([G_X, 2.4, 0])
        g_l1 = Text("pressure", font_size=26, color=WHITE).move_to([G_X, -1.95, 0])
        g_l2 = Text("(atmospheres)", font_size=22, color=WHITE).move_to([G_X, -2.3, 0])
        gap = g_l1.get_bottom()[1] - g_l2.get_top()[1]
        if gap < 0.12:  # keep the two lines of the label clearly apart
            g_l2.shift(DOWN * (0.12 - gap))
        gauge = VGroup(g_fill, g_box, g_num, g_l1, g_l2)

        # ---------- stroke card ----------
        line1, name1 = card_lines(1)
        squares = VGroup(*[Square(side_length=0.45).move_to([x, -0.5, 0]) for x in SQ_X])
        for i, sq in enumerate(squares):
            sq.set_fill(STROKE_COLS[i], opacity=0.0)
            sq.set_stroke(GREY_D, width=2)
        squares[0].set_fill(BLUE, opacity=1.0)
        squares[0].set_stroke(WHITE, width=3)

        # ===== Beat 1: everything fades in together =====
        self.play(
            FadeIn(engine),
            FadeIn(gauge),
            FadeIn(line1),
            FadeIn(name1),
            FadeIn(squares),
            run_time=1.0,
        )

        # From here on every moving part is a function of theta. The pose is
        # still theta = 0, so attaching the updaters moves nothing.
        gas.add_updater(lambda m: m.become(gas_mob(T())))
        arm.add_updater(lambda m: m.become(arm_mob(T())))
        rod.add_updater(lambda m: m.become(rod_mob(T())))
        piston.add_updater(lambda m: m.become(piston_mob(T())))
        pins.add_updater(lambda m: m.become(pins_mob(T())))
        valve_in.add_updater(lambda m: m.become(valve_mob(-3.5, state(T())["lift_in"], BLUE)))
        valve_ex.add_updater(lambda m: m.become(valve_mob(-2.5, state(T())["lift_ex"], EXH)))
        g_fill.add_updater(lambda m: m.become(gauge_fill(state(T())["p"])))

        def flow_upd(m):
            lift = state(T())["lift_in"]
            set_flow_opacity(m, float(np.clip((lift - 0.05) / 0.05, 0.0, 1.0)))

        flow_in.add_updater(flow_upd)

        def num_upd(m):
            v = int(round(state(T())["p"]))
            if int(round(m.get_value())) != v:
                m.set_value(v)
            m.move_to([G_X, 2.4, 0])

        g_num.add_updater(num_upd)

        self.wait(2.0)

        # ===== Beat 2: stroke 1, intake (theta 0 -> 180) =====
        cap1 = caption("The piston drops and draws in air mixed with fuel.")
        self.play(
            theta.animate(run_time=6.0, rate_func=smooth).set_value(180.0),
            FadeIn(cap1, run_time=0.8),
        )
        self.wait(4.0)

        # ===== Beat 3: card changes to stroke 2, ruler appears =====
        line2, name2 = card_lines(2)
        self.play(
            FadeOut(cap1),
            FadeOut(line1),
            FadeOut(name1),
            FadeIn(line2),
            FadeIn(name2),
            squares[0].animate.set_fill(BLUE, opacity=0.4).set_stroke(GREY_D, width=2),
            squares[1].animate.set_fill(BLUE, opacity=1.0).set_stroke(WHITE, width=3),
            run_time=1.0,
        )

        tick_ys = [-0.1 + 0.2 * k for k in range(9)]  # 9 ticks, 8 equal slices
        ticks = VGroup(
            *[Line([-4.3, y, 0], [-4.1, y, 0], color=WHITE, stroke_width=3) for y in tick_ys]
        )
        self.play(LaggedStart(*[Create(t) for t in ticks], lag_ratio=0.15), run_time=1.0)
        eight = MathTex("8", font_size=40, color=WHITE).move_to([-4.6, -0.1, 0])
        self.play(FadeIn(eight), run_time=0.5)
        self.wait(1.5)

        # ===== Beat 4: stroke 2, compression (theta 180 -> 360) =====
        cap2 = caption("Both valves shut. The piston rises and squeezes the mix.")
        self.play(
            theta.animate(run_time=6.0, rate_func=smooth).set_value(360.0),
            FadeIn(cap2, run_time=0.8),
        )
        self.wait(3.5)

        # The motion is over: freeze the pose at theta = 360 (before any spark).
        for m in (gas, arm, rod, piston, pins, valve_in, valve_ex, g_fill, flow_in, g_num):
            m.clear_updaters()

        # ===== Beat 5: 8 slices became 1, pressure 15 =====
        one = MathTex("1", font_size=40, color=WHITE).move_to([-4.6, 1.3, 0])
        cap3 = caption("One-eighth the space, about 15 times the pressure.")
        self.play(FadeOut(cap2), FadeIn(one), run_time=0.6)
        self.play(
            gas.animate(run_time=1.0, rate_func=there_and_back).set_fill(
                interpolate_color(BLUE, WHITE, 0.8), opacity=1.0
            ),
            FadeIn(cap3, run_time=0.6),
        )
        self.wait(0.5)
        self.play(Indicate(g_num, color=RED_B, scale_factor=1.5), run_time=1.0)
        self.wait(3.6)
