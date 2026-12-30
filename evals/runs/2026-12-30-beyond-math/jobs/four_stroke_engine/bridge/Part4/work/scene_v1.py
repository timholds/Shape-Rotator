from manim import *
import numpy as np

# ---------------------------------------------------------------- constants
BROWN = "#B08968"          # burnt gas and the exhaust valve
CX, CY = -3.0, -1.7        # crank centre
CRANK_R = 0.7
ROD_L = 2.0
STROKE_NAMES = ["Intake", "Compression", "Power", "Exhaust"]
STROKE_COLS = [BLUE, BLUE, ORANGE, BROWN]
BOX_XS = [0.3, 2.1, 3.9, 5.7]
STRIP_LEFT = -0.6


def pin_height(th_deg):
    """Height W_y of the piston pin for crank angle theta (degrees)."""
    a = np.radians(th_deg)
    return CY + CRANK_R * np.cos(a) + np.sqrt(ROD_L ** 2 - (CRANK_R * np.sin(a)) ** 2)


def cycle_state(th_deg):
    """Everything the four-stroke cycle fixes at crank angle theta."""
    phi = th_deg % 720.0
    a = np.radians(phi)
    wy = pin_height(phi)
    h = 1.2 - wy                               # height of the gas space
    dense = 0.45 + 0.5 * (1.6 - h) / 1.4
    lift_in, lift_ex = 0.0, 0.0
    if phi < 180.0:                            # 1 intake
        stroke, col, op, p = 1, BLUE, 0.45, 1.0
        lift_in = 0.3 * np.sin(a)
    elif phi < 360.0:                          # 2 compression
        stroke, col, op, p = 2, BLUE, dense, (1.6 / h) ** 1.3
    elif phi < 540.0:                          # 3 power
        stroke, col, op, p = 3, ORANGE, dense, 50.0 * (0.2 / h) ** 1.3
    else:                                      # 4 exhaust
        stroke, col, op, p = 4, BROWN, 0.45, 1.0
        lift_ex = 0.3 * abs(np.sin(a))
    return dict(phi=phi, wy=wy, h=h, stroke=stroke, col=col, op=op, p=p,
                lift_in=lift_in, lift_ex=lift_ex)


def mk_arrow(start, end, color, width=6, tip_len=0.2, tip_w=0.24):
    """A straight arrow as (shaft, head), with full control of its size."""
    start = np.array(start, dtype=float)
    end = np.array(end, dtype=float)
    u = (end - start) / np.linalg.norm(end - start)
    n = np.array([-u[1], u[0], 0.0])
    base = end - u * tip_len
    shaft = Line(start, base, color=color, stroke_width=width)
    head = Polygon(base + n * tip_w / 2, base - n * tip_w / 2, end,
                   color=color, fill_opacity=1, stroke_width=0)
    return VGroup(shaft, head)


def caption(*lines):
    """One caption (one or two lines), size 30, centred at (0, -3.3)."""
    grp = VGroup(*[Text(l, font_size=30, color=WHITE) for l in lines])
    grp.arrange(DOWN, buff=0.16)
    if grp.width > 13.0:
        grp.scale_to_fit_width(13.0)
    grp.move_to([0, -3.3, 0])
    low = grp.get_bottom()[1]
    if low < -3.68:
        grp.shift(UP * (-3.68 - low))
    return grp


class Part4(Scene):
    def construct(self):
        theta = ValueTracker(0.0)
        flash_cfg = {"span": 36.0}     # degrees of crank the 0.4 s flash lasts
        C = np.array([CX, CY, 0.0])

        # ------------------------------------------------------ the engine
        # fixed parts
        disc = Circle(radius=0.85, color=GREY_B, stroke_width=4)
        disc.set_fill(GREY_E, opacity=1).move_to(C)
        centre_dot = Dot(C, radius=0.1, color=WHITE)
        walls = VGroup(
            Line([-4.0, -0.8, 0], [-4.0, 1.5, 0]),
            Line([-2.0, -0.8, 0], [-2.0, 1.5, 0]),
            Line([-4.0, 1.5, 0], [-3.8, 1.5, 0]),
            Line([-3.2, 1.5, 0], [-2.8, 1.5, 0]),
            Line([-2.2, 1.5, 0], [-2.0, 1.5, 0]),
        ).set_stroke(GREY_B, width=6)
        ports = VGroup(*[
            Line([x, 1.5, 0], [x, 2.1, 0]) for x in (-3.8, -3.2, -2.8, -2.2)
        ]).set_stroke(GREY_B, width=4)
        plug = Rectangle(width=0.16, height=0.6, stroke_width=0,
                         fill_color=WHITE, fill_opacity=1).move_to([-3.0, 1.7, 0])

        # moving parts (posed by update_engine)
        gas = Polygon([-3.97, 1.3, 0], [-2.03, 1.3, 0], [-2.03, 1.47, 0],
                      [-3.97, 1.47, 0], stroke_width=0,
                      fill_color=BLUE, fill_opacity=0.45)
        arm = Line(C, C + UP * CRANK_R, color=GREEN, stroke_width=10)
        rod = Line(C + UP * CRANK_R, [CX, 1.0, 0], color=GREY_A, stroke_width=10)
        piston = Rectangle(width=1.9, height=0.6, stroke_color=WHITE,
                           stroke_width=2, fill_color=GREY_C, fill_opacity=1)
        pin_green = Dot(radius=0.1, color=GREEN)
        pin_p = Dot(radius=0.08, color=WHITE)
        pin_w = Dot(radius=0.08, color=WHITE)

        def make_valve(x, col):
            plate = Rectangle(width=0.56, height=0.08, stroke_width=0,
                              fill_color=col, fill_opacity=1).move_to([x, 1.5, 0])
            stem = Line([x, 1.54, 0], [x, 2.04, 0], color=col, stroke_width=4)
            return VGroup(plate, stem)

        valve_in = make_valve(-3.5, BLUE)
        valve_ex = make_valve(-2.5, BROWN)
        home_in = valve_in.get_center().copy()
        home_ex = valve_ex.get_center().copy()

        star0 = Star(n=8, outer_radius=0.22, inner_radius=0.1, color=YELLOW,
                     fill_opacity=1, stroke_width=0).move_to([-3.0, 1.4, 0])
        flash = star0.copy().set_fill(YELLOW, opacity=0)

        flow_in = mk_arrow([-3.5, 2.9, 0], [-3.5, 2.2, 0], BLUE,
                           width=6, tip_len=0.24, tip_w=0.28)
        flow_ex = mk_arrow([-2.5, 2.2, 0], [-2.5, 2.9, 0], BROWN,
                           width=6, tip_len=0.24, tip_w=0.28)
        push_shaft = Line([-4.5, 1.2, 0], [-4.5, 0.9, 0], color=RED, stroke_width=8)
        push_head = Polygon([-4.67, 0.9, 0], [-4.33, 0.9, 0], [-4.5, 0.64, 0],
                            color=RED, fill_opacity=1, stroke_width=0)
        push = VGroup(push_shaft, push_head)

        def show(arrow, a):
            arrow[0].set_stroke(opacity=a)
            arrow[1].set_fill(opacity=a)

        def update_engine(mob=None):
            th = theta.get_value()
            s = cycle_state(th)
            a = np.radians(th)
            P = np.array([CX + CRANK_R * np.sin(a), CY + CRANK_R * np.cos(a), 0.0])
            W = np.array([CX, s["wy"], 0.0])
            # gas between the piston's top face and the head
            bot = s["wy"] + 0.3
            gas.set_points_as_corners([
                [-3.97, bot, 0], [-2.03, bot, 0], [-2.03, 1.47, 0],
                [-3.97, 1.47, 0], [-3.97, bot, 0],
            ])
            gas.set_fill(s["col"], opacity=s["op"])
            # crank, rod, piston
            arm.set_points_as_corners([C, P])
            rod.set_points_as_corners([P, W])
            piston.move_to(W)
            pin_green.move_to(P)
            pin_p.move_to(P)
            pin_w.move_to(W)
            # valves and the flow through them
            valve_in.move_to(home_in + DOWN * s["lift_in"])
            valve_ex.move_to(home_ex + DOWN * s["lift_ex"])
            show(flow_in, float(np.clip((s["lift_in"] - 0.05) / 0.05, 0, 1)))
            show(flow_ex, float(np.clip((s["lift_ex"] - 0.05) / 0.05, 0, 1)))
            # push on the piston: only in the power stroke
            length = 0.5 + 0.02 * s["p"]
            top, low = s["wy"] + length / 2, s["wy"] - length / 2
            base = low + 0.26
            push_shaft.set_points_as_corners([[-4.5, top, 0], [-4.5, base, 0]])
            push_head.set_points_as_corners([
                [-4.67, base, 0], [-4.33, base, 0], [-4.5, low, 0], [-4.67, base, 0],
            ])
            show(push, 1.0 if s["stroke"] == 3 else 0.0)
            # spark: pops in at phi = 360, grows to 1.5x and fades in 0.4 s
            since = s["phi"] - 360.0
            if s["stroke"] == 3 and since < flash_cfg["span"]:
                pr = since / flash_cfg["span"]
                flash.become(star0.copy().scale(1.0 + 0.5 * pr))
                flash.set_fill(YELLOW, opacity=1.0 - pr)
            else:
                flash.set_fill(YELLOW, opacity=0)

        # draw order, back to front
        engine = VGroup(gas, disc, arm, rod, piston, pin_green, pin_p, pin_w,
                        centre_dot, walls, ports, valve_in, valve_ex, plug,
                        flash, flow_in, flow_ex, push)
        update_engine()
        engine.add_updater(update_engine)

        rot_arrow = Arc(radius=1.1, start_angle=45 * DEGREES, angle=-90 * DEGREES,
                        arc_center=C, color=GREEN, stroke_width=6)
        rot_arrow.add_tip(tip_length=0.25, tip_width=0.25)

        # ------------------------------------------------- title and strip
        title = Text("One push in four", font_size=40, color=WHITE)
        title.move_to([0, 3.4, 0])

        boxes = [
            Rectangle(width=1.8, height=0.9, stroke_color=c, stroke_width=4,
                      fill_color=c, fill_opacity=0.15).move_to([x, 1.3, 0])
            for x, c in zip(BOX_XS, STROKE_COLS)
        ]
        # The names are wider than the boxes at a readable size, so each one
        # sits just under its own box.
        labels = []
        for fs in (24, 23, 22, 21, 20):
            labels = [Text(n, font_size=fs, color=WHITE) for n in STROKE_NAMES]
            for lab, box in zip(labels, boxes):
                lab.next_to(box, DOWN, buff=0.18)
            gaps = [labels[i + 1].get_left()[0] - labels[i].get_right()[0]
                    for i in range(3)]
            if min(gaps) >= 0.16:
                break
        strip_groups = [VGroup(b, l) for b, l in zip(boxes, labels)]
        power_box = boxes[2]

        marker = Polygon([-0.14, 0.25, 0], [0.14, 0.25, 0], [0, 0, 0],
                         stroke_width=0, fill_color=WHITE, fill_opacity=1)
        marker.move_to([STRIP_LEFT, 1.8, 0], aligned_edge=DOWN)

        label_low = min(l.get_bottom()[1] for l in labels)
        brace = Brace(Line([STRIP_LEFT, label_low, 0], [6.6, label_low, 0]),
                      DOWN, buff=0.14)
        brace.set_color(WHITE)
        brace_label = Text("4 strokes = 2 turns of the crankshaft",
                           font_size=26, color=WHITE)
        brace_label.next_to(brace, DOWN, buff=0.18)

        # ============================================================ beat 1
        self.play(FadeIn(title), FadeIn(engine), run_time=1.0)
        self.play(LaggedStart(*[FadeIn(g, shift=UP * 0.15) for g in strip_groups],
                              lag_ratio=0.4, run_time=2.0))
        self.play(FadeIn(marker, shift=DOWN * 0.2), run_time=0.5)
        self.wait(1.5)

        # ============================================================ beat 2
        # one full cycle, 0 -> 720 degrees in 8 s (90 degrees a second)
        marker.add_updater(lambda m: m.move_to(
            [STRIP_LEFT + 0.01 * theta.get_value(), 1.8, 0], aligned_edge=DOWN))
        power_box.add_updater(lambda m: m.set_fill(
            ORANGE,
            opacity=0.15 + 0.55 * float(np.clip((theta.get_value() - 360.0) / 45.0, 0, 1))))
        cap_a = caption("Only one stroke in four pushes the piston.")
        flash_cfg["span"] = 0.4 * 720.0 / 8.0
        self.play(
            theta.animate(run_time=8.0, rate_func=linear).set_value(720.0),
            FadeIn(cap_a, run_time=0.8),
        )
        power_box.clear_updaters()
        self.play(power_box.animate(rate_func=there_and_back, run_time=1.0)
                  .scale(1.12).set_stroke(width=9))
        self.wait(3.0)

        # ============================================================ beat 3
        marker.clear_updaters()
        self.play(
            FadeOut(cap_a),
            marker.animate.move_to([STRIP_LEFT, 1.8, 0], aligned_edge=DOWN),
            run_time=0.6,
        )
        marker.add_updater(lambda m: m.move_to(
            [STRIP_LEFT + 0.01 * (theta.get_value() % 720.0), 1.8, 0],
            aligned_edge=DOWN))
        self.play(GrowFromCenter(brace), FadeIn(brace_label), run_time=1.0)
        self.wait(1.5)
        self.play(
            FadeIn(rot_arrow, run_time=0.6),
            disc.animate(rate_func=there_and_back, run_time=1.0)
            .scale(1.15).set_stroke(GREEN, width=8),
        )
        cap_b = caption("A heavy flywheel and the other cylinders",
                        "carry it through the rest.")
        self.play(FadeIn(cap_b), run_time=0.7)
        self.wait(4.0)

        # ============================================================ beat 4
        # three more cycles, 720 -> 2880 degrees in 6 s (360 degrees a second)
        self.play(FadeOut(cap_b), run_time=0.4)
        cap_c = caption("At 3000 rpm, each cylinder fires 25 times a second.")
        flash_cfg["span"] = 0.4 * 2160.0 / 6.0
        self.play(
            theta.animate(run_time=6.0, rate_func=linear).set_value(2880.0),
            FadeIn(cap_c, run_time=0.8),
        )
        self.wait(2.4)

        # ============================================================ beat 5
        marker.clear_updaters()
        self.play(FadeOut(*strip_groups, marker, brace, brace_label, cap_c),
                  run_time=1.0)

        chain_specs = [
            ("fuel burns", ORANGE, 2.2),
            ("pressure jumps", RED, 1.1),
            ("piston is pushed down", WHITE, 0.0),
            ("crankshaft turns", GREEN, -1.1),
        ]
        chain_texts = [Text(t, font_size=30, color=c).move_to([3.0, y, 0])
                       for t, c, y in chain_specs]
        chain_arrows = []
        for i, yc in enumerate((1.65, 0.55, -0.55)):
            top = min(yc + 0.25, chain_texts[i].get_bottom()[1] - 0.08)
            low = max(yc - 0.25, chain_texts[i + 1].get_top()[1] + 0.08)
            chain_arrows.append(mk_arrow([3.0, top, 0], [3.0, low, 0], WHITE,
                                         width=4, tip_len=0.18, tip_w=0.22))
        chain_groups = [VGroup(chain_texts[0])] + [
            VGroup(chain_arrows[i - 1], chain_texts[i]) for i in (1, 2, 3)
        ]

        # 2880 -> 3330 degrees in 4 s; 3330 = 4 x 720 + 450, mid power stroke
        flash_cfg["span"] = 0.4 * 450.0 / 4.0
        self.play(
            theta.animate(run_time=4.0, rate_func=linear).set_value(3330.0),
            LaggedStart(*[FadeIn(g, run_time=0.8) for g in chain_groups],
                        lag_ratio=1.25),
        )
        cap_d = caption("That spin is what goes on to turn the wheels.")
        self.play(FadeIn(cap_d), run_time=0.8)
        self.wait(5.0)
