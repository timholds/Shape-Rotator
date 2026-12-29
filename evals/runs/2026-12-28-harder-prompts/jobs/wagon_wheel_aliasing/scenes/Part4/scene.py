from manim import *
import numpy as np

# ---------------- layout constants ----------------
X_LEN, Y_LEN = 8.0, 4.0        # 144 deg -> 8 units, 72 deg -> 4 units: 1 deg = 0.0556 units on both axes
AXIS_Y = 0.3                    # y of the seen = 0 line
PLOT_LEFT_SPEC = -6.2
SAFE_LEFT = -6.78               # keep text 0.3+ inside the left frame edge
CAP_Y = -3.3
WHEEL_C = np.array([4.8, 0.7, 0.0])
WHEEL_R = 1.3
FRAME0_ANGLES = [90, 162, 234, 306, 18]


def seen(x):
    """Seen turn per frame (deg): true turn minus the nearest multiple of 72 deg.
    Ties (36, 108) resolve to +36, so each forward stretch ends at its top."""
    return x - 72.0 * np.ceil(x / 72.0 - 0.5)


def make_wheel(center, r):
    tyre = Circle(radius=r, stroke_color=GREY_B, stroke_width=8,
                  fill_color=BLACK, fill_opacity=1).move_to(center)
    spokes = VGroup(*[
        Line(center, center + r * np.array([np.cos(a * DEGREES), np.sin(a * DEGREES), 0.0]),
             color=WHITE, stroke_width=6)
        for a in FRAME0_ANGLES
    ])
    hub = Dot(center, radius=0.12, color=WHITE)
    return VGroup(tyre, spokes, hub)


def make_caption(s):
    cap = Text(s, font_size=30, color=WHITE)
    if cap.width > 13.0:
        words = s.split(" ")
        best = None
        for i in range(1, len(words)):
            a, b = " ".join(words[:i]), " ".join(words[i:])
            score = max(len(a), len(b))
            if best is None or score < best[0]:
                best = (score, a, b)
        cap = VGroup(Text(best[1], font_size=30, color=WHITE),
                     Text(best[2], font_size=30, color=WHITE)).arrange(DOWN, buff=0.12)
    cap.move_to([0, CAP_Y, 0])
    if cap.get_bottom()[1] < -3.68:
        cap.shift(UP * (-3.68 - cap.get_bottom()[1]))
    return cap


def dash_points(a, b, dash=0.09, gap=0.07):
    """Bezier points for a dashed straight line from a to b (one subpath per dash)."""
    a = np.array(a, dtype=float)
    b = np.array(b, dtype=float)
    v = b - a
    L = np.linalg.norm(v)
    if L < 1e-3:
        return np.array([a, a, a, a])
    u = v / L
    pts = []
    s = 0.0
    while s < L - 1e-6:
        e = min(s + dash, L)
        p, q = a + u * s, a + u * e
        pts += [p, p + (q - p) / 3, p + 2 * (q - p) / 3, q]
        s += dash + gap
    return np.array(pts)


class Part4(Scene):
    def construct(self):
        # ---------- y tick labels first: they decide how much room the left margin needs ----------
        ytick_vals = [36, 0, -36]
        ytl = [MathTex(s, font_size=24, color=WHITE)
               for s in [r"+36^\circ", r"0^\circ", r"-36^\circ"]]
        YT_BUFF = 0.3
        maxw = max(m.width for m in ytl)
        plot_left = max(PLOT_LEFT_SPEC, SAFE_LEFT + maxw + YT_BUFF)

        # ---------- axes ----------
        axes = Axes(x_range=[0, 144, 36], y_range=[-36, 36, 36],
                    x_length=X_LEN, y_length=Y_LEN, tips=False,
                    axis_config={"stroke_width": 3})
        axes.shift(np.array([plot_left, AXIS_Y, 0.0]) - axes.c2p(0, 0))
        P = axes.c2p
        plot_cx = plot_left + X_LEN / 2
        y_bot, y_top = P(0, -36)[1], P(0, 36)[1]
        units_per_deg = X_LEN / 144.0

        grid = VGroup(*[
            DashedLine(P(v, -36), P(v, 36), color=GREY, stroke_width=2, dash_length=0.12)
            for v in [36, 72, 108, 144]
        ]).set_stroke(opacity=0.45)

        xtl = VGroup(*[
            MathTex(s, font_size=24, color=WHITE).move_to([P(v, 0)[0], -2.0, 0])
            for v, s in zip([0, 36, 72, 108, 144],
                            [r"0^\circ", r"36^\circ", r"72^\circ", r"108^\circ", r"144^\circ"])
        ])
        for m, v in zip(ytl, ytick_vals):
            m.move_to([plot_left - YT_BUFF - m.width / 2, P(0, v)[1], 0])
        ytl = VGroup(*ytl)

        x_title = Text("true turn per frame", font_size=26, color=YELLOW).move_to([plot_cx, -2.5, 0])
        y_title = Text("seen turn per frame", font_size=26, color=RED)
        y_title.move_to([plot_left + y_title.width / 2, 2.75, 0])

        # ---------- the tracker ----------
        xt = ValueTracker(0)
        state = {"xmax": 0.0}

        def xmax():
            state["xmax"] = max(state["xmax"], xt.get_value())
            return state["xmax"]

        # ---------- wheel on the right ----------
        wheel = make_wheel(WHEEL_C, WHEEL_R)

        def spin(m, dt):
            # (seen / 36 deg) x 180 deg per second; clockwise (negative) for positive seen
            m.rotate(-seen(xt.get_value()) / 36.0 * PI * dt, about_point=WHEEL_C)

        wheel.add_updater(spin)
        on_video = Text("on video", font_size=24, color=WHITE).move_to([4.8, 2.35, 0])

        # readout "car speed ≈ N km/h", N = 0.6 x true turn
        ro_left = Text("car speed ≈", font_size=26, color=WHITE)
        ro_unit = Text("km/h", font_size=26, color=WHITE)
        probe = DecimalNumber(88, num_decimal_places=0, font_size=28)
        gap = 0.14
        total = ro_left.width + gap + probe.width + gap + ro_unit.width
        x0 = WHEEL_C[0] - total / 2
        ro_left.move_to([x0 + ro_left.width / 2, -1.0, 0])
        baseline = ro_left[0].get_bottom()[1]          # 'c' sits on the baseline
        ro_unit.move_to([x0 + total - ro_unit.width / 2, -1.0, 0])
        ro_unit.shift(UP * (baseline - ro_unit[0].get_bottom()[1]))   # 'k' on the baseline
        num_right = x0 + ro_left.width + gap + probe.width
        ro_num = DecimalNumber(0, num_decimal_places=0, font_size=28, color=WHITE,
                               edge_to_fix=RIGHT)
        ro_num.move_to([num_right - ro_num.width / 2, -1.0, 0])
        ro_num.shift(UP * (baseline - ro_num.get_bottom()[1]))
        ro_num.add_updater(lambda m: m.set_value(0.6 * xt.get_value()))
        readout = VGroup(ro_left, ro_num, ro_unit)

        # ---------- sawtooth segments, drawn up to the largest x reached ----------
        def make_segment(a, b, k):
            seg = VMobject(stroke_color=RED, stroke_width=5)

            def upd(m):
                end = min(max(xmax(), a + 0.02), b)
                m.set_points_as_corners([P(a, a - 72 * k), P(end, end - 72 * k)])

            seg.add_updater(upd)
            upd(seg)
            seg.set_z_index(1)
            return seg

        seg1 = make_segment(0, 36, 0)
        seg2 = make_segment(36, 108, 1)
        seg3 = make_segment(108, 144, 2)

        # ---------- moving dots and guide ----------
        ydot = Dot(radius=0.08, color=YELLOW).set_z_index(4)
        ydot.add_updater(lambda m: m.move_to(P(xt.get_value(), 0)))
        rdot = Dot(radius=0.09, color=RED).set_z_index(5)
        rdot.add_updater(lambda m: m.move_to(P(xt.get_value(), seen(xt.get_value()))))
        guide = VMobject(stroke_color=YELLOW, stroke_width=2.5).set_z_index(2)
        guide.add_updater(lambda m: m.set_points(
            dash_points(P(xt.get_value(), 0), P(xt.get_value(), seen(xt.get_value())))))
        for m in (ydot, rdot, guide):
            m.update()

        # ---------- backward bands (fade in as x enters them) ----------
        def make_band(a, b):
            w = P(b, 0)[0] - P(a, 0)[0]
            band = Rectangle(width=w, height=Y_LEN, stroke_width=0,
                             fill_color=RED, fill_opacity=0)
            band.move_to([(P(a, 0)[0] + P(b, 0)[0]) / 2, (y_bot + y_top) / 2, 0])
            band.set_z_index(-1)
            band.add_updater(lambda m: m.set_fill(RED, opacity=0.15 * np.clip((xmax() - a) / 12.0, 0, 1)))
            return band

        band1 = make_band(36, 72)
        band2 = make_band(108, 144)

        lab_back = Text("backward", font_size=24, color=RED)
        # Segment 2 runs diagonally through band 1 (slope 1 in screen units, through (72 deg, 0)).
        # Use the planned spot near the bottom only if the label's top-left corner stays below it;
        # otherwise the lower-right corner of the band; otherwise the top of the band.
        bw, bh = lab_back.width, lab_back.height
        P72x = P(72, 0)[0]

        def clear_of_seg2(spot, c=0.12):
            return spot[1] + bh / 2 + c <= AXIS_Y + ((spot[0] - bw / 2) - P72x)

        spots = [P(54, -30),
                 np.array([P72x - 0.15 - bw / 2, y_bot + 0.08 + bh / 2, 0.0])]
        spot = next((s for s in spots if clear_of_seg2(s)), P(54, 28))
        lab_back.move_to(spot)
        lab_back.add_updater(lambda m: m.set_fill(opacity=np.clip((xmax() - 36) / 12.0, 0, 1)))
        lab_back.update()

        # ---------- frozen points and the 60/132 comparison ----------
        gdot1 = Dot(P(72, 0), radius=0.1, color=GREEN).set_z_index(3)
        gdot2 = Dot(P(144, 0), radius=0.1, color=GREEN).set_z_index(3)
        lab60 = MathTex(r"60^\circ", font_size=24, color=YELLOW).move_to(P(60, 5))
        lab132 = MathTex(r"132^\circ", font_size=24, color=YELLOW).move_to(P(132, 5))
        frozen = Text("frozen", font_size=24, color=GREEN).move_to(P(62, 10))
        lift = lab60.get_top()[1] + 0.2 - frozen.get_bottom()[1]
        if lift > 0:
            frozen.shift(UP * lift)
        over = frozen.get_right()[0] - (P(72, 0)[0] - 0.2)
        if over > 0:
            frozen.shift(LEFT * over)

        hline = DashedLine(P(0, -12), P(144, -12), color=RED, stroke_width=3,
                           dash_length=0.14).set_z_index(2)
        rdot2 = Dot(P(132, -12), radius=0.09, color=RED).set_z_index(5)
        ydot2 = Dot(P(132, 0), radius=0.08, color=YELLOW).set_z_index(4)
        guide2 = DashedLine(P(132, 0), P(132, -12), color=YELLOW, stroke_width=2.5,
                            dash_length=0.09).set_z_index(2)

        # ---------- captions ----------
        cap = make_caption("Now speed the car up and plot what the video shows.")

        def recap(text):
            nonlocal cap
            new = make_caption(text)
            self.play(FadeOut(cap), run_time=0.4)
            self.play(FadeIn(new), run_time=0.5)
            cap = new

        # ===== Beat 1 (7 s): axes, wheel, readout =====
        self.play(Create(axes), FadeIn(cap), run_time=1.5)
        self.play(FadeIn(grid), FadeIn(xtl), FadeIn(ytl), FadeIn(x_title), FadeIn(y_title),
                  run_time=1.0)
        self.play(FadeIn(wheel), FadeIn(on_video), FadeIn(readout),
                  FadeIn(seg1), FadeIn(guide), FadeIn(ydot), FadeIn(rdot), run_time=1.0)
        self.wait(3.5)

        # ===== Beat 2 (7 s): 0 -> 36 deg, forward =====
        recap("Up to 36° per frame, it spins forward, as it should.")
        self.play(xt.animate.set_value(36), run_time=4, rate_func=linear)
        self.wait(2.1)

        # ===== Beat 3 (9 s): 36 -> 72 deg, backward then frozen =====
        recap("Past 36°, it seems to spin backwards, then freezes at 72°.")
        self.add(band1, lab_back, seg2)
        self.play(xt.animate.set_value(72), run_time=4, rate_func=linear)
        self.play(FadeIn(gdot1), FadeIn(frozen), run_time=0.7)
        self.wait(3.4)

        # ===== Beat 4 (9 s): 72 -> 144 deg, the cycle repeats =====
        recap("Faster still, the cycle repeats: forward, backward, frozen.")
        self.add(band2, seg3)
        self.play(xt.animate.set_value(144), run_time=6, rate_func=linear)
        self.play(FadeIn(gdot2), run_time=0.6)
        self.wait(1.5)
        for m in (band1, band2, lab_back):
            m.clear_updaters()

        # ===== Beat 5 (10 s): back to 60 deg; 132 deg looks the same =====
        recap("At 60° or 132° per frame, the wheel's video is identical.")
        self.play(xt.animate.set_value(60), run_time=2.5, rate_func=smooth)
        self.play(Create(hline), run_time=1.0)
        self.play(FadeIn(rdot2), FadeIn(ydot2), Create(guide2), run_time=0.8)
        self.play(FadeIn(lab60), FadeIn(lab132), run_time=0.6)
        self.wait(4.2)

        # ===== Beat 6 (7 s): name it =====
        recap("The camera can't tell them apart: aliasing, the 'wagon-wheel effect'.")
        self.wait(6.1)

        # ===== Beat 7 (7 s): point at the 'just under a gap' zone, hold =====
        recap("Just under one spoke gap per frame looks like slow reverse.")
        self.play(rdot.animate.scale(1.6),
                  band1.animate.stretch(1.2, 0).set_fill(RED, opacity=0.35),
                  rate_func=there_and_back, run_time=1.2)
        self.wait(4.9)
