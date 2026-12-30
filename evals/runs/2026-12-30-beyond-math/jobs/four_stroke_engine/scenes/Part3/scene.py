from manim import *
import numpy as np

# ---------------------------------------------------------------- constants
BURNT = ManimColor("#B08968")      # burnt gas and the exhaust valve
CX, CY = -3.0, -1.7                # crank centre
CRANK_R = 0.7                      # crank radius
ROD = 2.0                          # connecting-rod length
GAS_TOP = 1.47                     # top of the gas rectangle (just under the head)
GX = 0.8                           # gauge centre x
SX = 4.2                           # stroke-card centre x
CAP_POS = np.array([0.0, -3.3, 0.0])


def pin_y(theta_deg):
    """Height of the piston pin W for crank angle theta (degrees)."""
    t = np.radians(theta_deg)
    return CY + CRANK_R * np.cos(t) + np.sqrt(ROD ** 2 - (CRANK_R * np.sin(t)) ** 2)


def crank_pin(theta_deg):
    """Crank pin P: clockwise from straight up as theta grows."""
    t = np.radians(theta_deg)
    return np.array([CX + CRANK_R * np.sin(t), CY + CRANK_R * np.cos(t), 0.0])


def gas_height(theta_deg):
    """h = 1.2 - W_y: 0.2 at the top position, 1.6 at the bottom."""
    return 1.2 - pin_y(theta_deg)


def caption(words):
    return Text(words, font_size=30, color=WHITE).move_to(CAP_POS)


def swap(old, new, run_time=0.9):
    """Old text fades out first, then the new one fades in (no overlap)."""
    return [
        FadeOut(old, run_time=0.4 * run_time),
        FadeIn(new, run_time=run_time, rate_func=squish_rate_func(smooth, 0.45, 1.0)),
    ]


class Part3(Scene):
    def construct(self):
        theta = ValueTracker(360.0)   # crank angle in degrees
        spark = ValueTracker(0.0)     # 0 = before the spark, 1 = after it
        burnt = ValueTracker(0.0)     # 0 = power stroke, 1 = exhaust stroke

        C = np.array([CX, CY, 0.0])

        def W():
            return np.array([CX, pin_y(theta.get_value()), 0.0])

        def P():
            return crank_pin(theta.get_value())

        def pressure():
            h = gas_height(theta.get_value())
            before = (1.6 / h) ** 1.3            # compression curve (14.9 at the top)
            after = 50.0 * (0.2 / h) ** 1.3      # power curve (50 at the top)
            p_power = interpolate(before, after, spark.get_value())
            return interpolate(p_power, 1.0, burnt.get_value())

        def lift_ex():
            th = theta.get_value()
            if th <= 540.0:
                return 0.0
            return 0.3 * abs(np.sin(np.radians(th)))

        # ------------------------------------------------------------ engine
        def make_gas():
            th = theta.get_value()
            h = gas_height(th)
            bottom = pin_y(th) + 0.3
            col = interpolate_color(
                interpolate_color(BLUE, ORANGE, spark.get_value()),
                BURNT,
                burnt.get_value(),
            )
            op_power = 0.45 + 0.5 * (1.6 - h) / 1.4
            op = interpolate(op_power, 0.45, burnt.get_value())
            r = Rectangle(width=1.94, height=GAS_TOP - bottom)
            r.set_stroke(width=0)
            r.set_fill(col, opacity=op)
            r.move_to([CX, (GAS_TOP + bottom) / 2, 0])
            return r

        gas = always_redraw(make_gas)

        disc = Circle(radius=0.85).set_stroke(GREY_B, 4).set_fill(GREY_E, 1).move_to(C)
        arm = always_redraw(lambda: Line(C, P(), color=GREEN, stroke_width=10))
        rod = always_redraw(lambda: Line(P(), W(), color=GREY_A, stroke_width=10))

        piston = Rectangle(width=1.9, height=0.6).set_stroke(WHITE, 2).set_fill(GREY_C, 1)
        piston.move_to(W())
        piston.add_updater(lambda m: m.move_to(W()))

        dot_w = Dot(W(), radius=0.08, color=WHITE)
        dot_w.add_updater(lambda m: m.move_to(W()))
        dot_p_rod = Dot(P(), radius=0.08, color=WHITE)
        dot_p_rod.add_updater(lambda m: m.move_to(P()))
        dot_p = Dot(P(), radius=0.1, color=GREEN)
        dot_p.add_updater(lambda m: m.move_to(P()))
        dot_c = Dot(C, radius=0.1, color=WHITE)

        wall_kw = dict(color=GREY_B, stroke_width=6)
        walls = VGroup(
            Line([-4.0, -0.8, 0], [-4.0, 1.5, 0], **wall_kw),
            Line([-2.0, -0.8, 0], [-2.0, 1.5, 0], **wall_kw),
        )
        head = VGroup(
            Line([-4.0, 1.5, 0], [-3.8, 1.5, 0], **wall_kw),
            Line([-3.2, 1.5, 0], [-2.8, 1.5, 0], **wall_kw),
            Line([-2.2, 1.5, 0], [-2.0, 1.5, 0], **wall_kw),
        )
        ports = VGroup(*[
            Line([x, 1.5, 0], [x, 2.1, 0], color=GREY_B, stroke_width=4)
            for x in (-3.8, -3.2, -2.8, -2.2)
        ])

        def make_valve(x, col):
            plate = Rectangle(width=0.56, height=0.08).set_stroke(width=0).set_fill(col, 1)
            plate.move_to([x, 1.5, 0])
            stem = Line([x, 1.54, 0], [x, 2.04, 0], color=col, stroke_width=4)
            return VGroup(plate, stem)

        valve_in = make_valve(-3.5, BLUE)            # intake valve: shut all scene
        valve_ex = make_valve(-2.5, BURNT)           # exhaust valve
        valve_ex_home = valve_ex.get_center().copy()
        valve_ex.add_updater(lambda m: m.move_to(valve_ex_home + DOWN * lift_ex()))

        plug = Rectangle(width=0.16, height=0.6).set_stroke(width=0).set_fill(WHITE, 1)
        plug.move_to([-3.0, 1.7, 0])

        engine = VGroup(
            gas, disc, arm, rod, piston, dot_w, dot_p_rod, dot_p, dot_c,
            walls, head, ports, valve_in, valve_ex, plug,
        )

        # ------------------------------------------------------------- gauge
        g_out = Rectangle(width=0.6, height=3.6).set_stroke(WHITE, 3).move_to([GX, 0.2, 0])

        def make_fill():
            hgt = 0.072 * pressure()
            r = Rectangle(width=0.54, height=hgt).set_stroke(width=0).set_fill(RED, 1)
            r.move_to([GX, -1.6 + hgt / 2, 0])
            return r

        g_fill = always_redraw(make_fill)

        g_num = Integer(int(round(pressure())), font_size=40, color=WHITE)
        g_num.move_to([GX, 2.4, 0])

        def update_number(m):
            v = int(round(pressure()))
            if int(round(m.get_value())) != v:
                m.set_value(v)
            m.move_to([GX, 2.4, 0])

        g_num.add_updater(update_number)

        g_lab1 = Text("pressure", font_size=26, color=WHITE).move_to([GX, -1.95, 0])
        g_lab2 = Text("(atmospheres)", font_size=22, color=WHITE).move_to([GX, -2.3, 0])

        # ------------------------------------------------------- stroke card
        card_num = Text("Stroke 3 of 4", font_size=30, color=GREY_B).move_to([SX, 1.3, 0])
        card_name = Text("Power", font_size=48, color=ORANGE).move_to([SX, 0.5, 0])
        squares = VGroup(*[
            Square(side_length=0.45).move_to([x, -0.5, 0]) for x in (3.3, 3.9, 4.5, 5.1)
        ])
        squares[0].set_fill(BLUE, 0.4).set_stroke(GREY_D, 3)      # intake: done
        squares[1].set_fill(BLUE, 0.4).set_stroke(GREY_D, 3)      # compression: done
        squares[2].set_fill(ORANGE, 1.0).set_stroke(WHITE, 3)     # power: now
        squares[3].set_fill(BLACK, 0.0).set_stroke(GREY_D, 3)     # exhaust: to come

        # =========================================================== beat 1
        # Engine at 360 degrees before the spark, gauge at 15, card "Power".
        self.play(
            FadeIn(engine),
            FadeIn(g_fill), FadeIn(g_out), FadeIn(g_num), FadeIn(g_lab1), FadeIn(g_lab2),
            FadeIn(card_num), FadeIn(card_name), FadeIn(squares),
            run_time=1.0,
        )
        cap1 = caption("Squeezing first makes the burn push much harder.")
        self.play(FadeIn(cap1), run_time=0.6)
        self.wait(3.2)

        # =========================================================== beat 2
        # The spark: gas BLUE -> ORANGE, pressure 15 -> 50, piston still.
        cap2 = caption("The spark lights the mix. Pressure jumps.")
        self.play(*swap(cap1, cap2))
        self.wait(0.8)

        star_ref = Star(n=8, outer_radius=0.22, inner_radius=0.09)
        star_ref.set_stroke(width=0).set_fill(YELLOW, 1).move_to([-3.0, 1.4, 0])
        star = star_ref.copy()

        def flash(m, a):
            m.become(star_ref.copy().scale(1.0 + 0.5 * a))
            m.set_fill(YELLOW, opacity=min(1.0, 2.0 * (1.0 - a)))

        self.play(
            UpdateFromAlphaFunc(star, flash),
            spark.animate.set_value(1.0),
            run_time=0.4,
            rate_func=linear,
        )
        self.remove(star)
        self.wait(3.0)

        # =========================================================== beat 3
        # Push arrow rides with the piston; 360 -> 450 degrees.
        def make_push():
            wy = pin_y(theta.get_value())
            length = 0.5 + 0.02 * pressure()
            return Arrow(
                [-4.5, wy + length / 2, 0],
                [-4.5, wy - length / 2, 0],
                buff=0,
                color=RED,
                stroke_width=8,
                tip_length=0.28,
                max_tip_length_to_length_ratio=0.5,
                max_stroke_width_to_length_ratio=20,
            )

        push_arrow = always_redraw(make_push)
        push_lab = Text("push", font_size=26, color=RED)
        push_lab.move_to([-5.3, pin_y(theta.get_value()), 0])
        push_lab.add_updater(lambda m: m.move_to([-5.3, pin_y(theta.get_value()), 0]))

        self.play(FadeIn(push_arrow), FadeIn(push_lab), run_time=0.6)
        self.wait(0.4)

        cap3 = caption("Hot gas expands and shoves the piston down.")
        self.play(
            theta.animate(run_time=3.0, rate_func=smooth).set_value(450.0),
            *swap(cap2, cap3),
        )
        self.wait(2.6)

        # =========================================================== beat 4
        # Crank arm horizontal; rotation arrow; 450 -> 540 degrees.
        cap4 = caption("The rod turns that shove into a twist on the crank.")
        rot = Arc(
            radius=1.1,
            start_angle=45 * DEGREES,
            angle=-90 * DEGREES,
            arc_center=C,
            color=GREEN,
            stroke_width=6,
        )
        rot.add_tip(tip_length=0.25, tip_width=0.25)

        self.play(*swap(cap3, cap4), FadeIn(rot, run_time=0.9))
        self.play(Indicate(rot, scale_factor=1.2, color=GREEN_A), run_time=0.9)
        self.wait(1.6)
        self.play(theta.animate.set_value(540.0), run_time=3.0, rate_func=smooth)
        self.wait(1.6)

        # =========================================================== beat 5
        # Bottom of the stroke: burnt gas, pressure back to 1, card -> Exhaust.
        self.play(FadeOut(cap4), FadeOut(push_arrow), FadeOut(push_lab), run_time=0.5)
        self.play(burnt.animate.set_value(1.0), run_time=0.5)

        card_num4 = Text("Stroke 4 of 4", font_size=30, color=GREY_B).move_to([SX, 1.3, 0])
        card_name4 = Text("Exhaust", font_size=48, color=BURNT).move_to([SX, 0.5, 0])
        self.play(
            *swap(card_num, card_num4),
            *swap(card_name, card_name4),
            squares[2].animate(run_time=0.9).set_fill(ORANGE, 0.4).set_stroke(GREY_D, 3),
            squares[3].animate(run_time=0.9).set_fill(BURNT, 1.0).set_stroke(WHITE, 3),
        )
        self.wait(2.0)

        # =========================================================== beat 6
        # Exhaust stroke: 540 -> 720 degrees, exhaust valve dips, gas pushed out.
        ex_arrow = Arrow(
            [-2.5, 2.2, 0],
            [-2.5, 2.9, 0],
            buff=0,
            color=BURNT,
            stroke_width=6,
            max_tip_length_to_length_ratio=0.4,
            max_stroke_width_to_length_ratio=10,
        )

        def update_ex_arrow(m):
            # visible while the valve's lift is above 0.05 (quick fade at the ends)
            op = float(np.clip((lift_ex() - 0.05) / 0.05, 0.0, 1.0))
            m.set_stroke(opacity=op)
            m.tip.set_fill(opacity=op)

        update_ex_arrow(ex_arrow)
        ex_arrow.add_updater(update_ex_arrow)
        self.add(ex_arrow)

        cap6 = caption("The piston rises and pushes the burnt gas out.")
        self.play(
            theta.animate(run_time=6.0, rate_func=smooth).set_value(720.0),
            FadeIn(cap6, run_time=0.6),
        )
        self.remove(ex_arrow)
        self.wait(2.4)

        # =========================================================== beat 7
        # Same pose as the very start of stroke 1.
        cap7 = caption("Back at the start, ready for fresh mix.")
        self.play(*swap(cap6, cap7))
        self.wait(4.6)
