from manim import *
import numpy as np

# ---------------------------------------------------------------- colours
SODIUM = ORANGE
POTASSIUM = BLUE
VOLTAGE = YELLOW
MEMBRANE = "#3A3A3A"

# ---------------------------------------------------------------- membrane patch (left)
BAND_X, BAND_Y = -3.7, 0.4
BAND_W, BAND_H = 6.2, 0.7
BAND_LEFT = BAND_X - BAND_W / 2          # -6.8
BAND_RIGHT = BAND_X + BAND_W / 2         # -0.6
# channel centres. The plan puts the Na+ channel at x = -4.6, but its size-30 label
# ('Na+ channel', 1.72 wide) does not fit in the band to the left of it there, so the
# channel stands 0.15 further right.
NA_X, K_X = -4.45, -2.8
SLIDE = 0.18                             # how far each pillar slides to open

# ---------------------------------------------------------------- voltage graph (right)
PLOT_X0, PLOT_Y0 = 1.6, -2.1             # (t = 0 ms, -90 mV)
PLOT_W, PLOT_H = 5.0, 4.6
T_MAX = 5.0
V_LO, V_HI = -90.0, 50.0

# trace keypoints (ms, mV): rest, threshold, peak, back to rest, undershoot, rest
KEYS = [(0.0, -70.0), (1.0, -70.0), (1.5, -55.0), (2.0, 40.0),
        (3.0, -70.0), (3.5, -80.0), (5.0, -70.0)]


def P(t, v):
    """Frame point of (time in ms, voltage in mV)."""
    return np.array([
        PLOT_X0 + t * PLOT_W / T_MAX,
        PLOT_Y0 + (v - V_LO) * PLOT_H / (V_HI - V_LO),
        0.0,
    ])


def V(t):
    """Membrane voltage (mV) at time t (ms): cosine easing between keypoints."""
    if t <= KEYS[0][0]:
        return KEYS[0][1]
    for (ta, va), (tb, vb) in zip(KEYS[:-1], KEYS[1:]):
        if t <= tb:
            s = (t - ta) / (tb - ta)
            return va + (vb - va) * (1 - np.cos(np.pi * s)) / 2
    return KEYS[-1][1]


def trace_piece(ta, tb):
    n = max(8, int(round((tb - ta) * 120)))
    piece = VMobject(color=VOLTAGE, stroke_width=5)
    piece.set_points_as_corners([P(t, V(t)) for t in np.linspace(ta, tb, n + 1)])
    return piece


def pt(x, y):
    return np.array([x, y, 0.0])


def ion(pos, color):
    return Dot(pt(*pos), radius=0.09, color=color)


def make_channel(cx, color):
    pore = Rectangle(width=0.36, height=BAND_H + 0.02, stroke_width=0,
                     fill_color=BLACK, fill_opacity=1).move_to(pt(cx, BAND_Y))
    left = RoundedRectangle(corner_radius=0.1, width=0.28, height=1.0, stroke_width=0,
                            fill_color=color, fill_opacity=1).move_to(pt(cx - 0.14, BAND_Y))
    right = left.copy().move_to(pt(cx + 0.14, BAND_Y))
    return pore, left, right


def caption(*parts, base=WHITE):
    cap = Tex(*parts, font_size=44, color=base)
    for i, part in enumerate(parts):
        if part == "Na$^+$":
            cap[i].set_color(SODIUM)
        elif part == "K$^+$":
            cap[i].set_color(POTASSIUM)
    if cap.width > 12.6:
        cap.scale_to_fit_width(12.6)
    if cap.height > 1.0:
        cap.scale_to_fit_height(1.0)
    cap.move_to(pt(0, -3.3))
    return cap


def trip(dot, waypoints, run_time=1.2):
    path = VMobject().set_points_as_corners([dot.get_center(), *waypoints])
    return MoveAlongPath(dot, path, run_time=run_time, rate_func=smooth)


# ion positions: fixed, scattered by hand, at least 0.5 apart, and clear of the
# strips within 0.5 of each channel's centre line
OUT_POS = {
    "A1": (-6.30, 1.35), "A2": (-5.60, 1.30), "A3": (-5.95, 1.80),
    "A4": (-5.25, 1.75), "A5": (-6.35, 2.30), "A6": (-5.60, 2.40),
    "B1": (-3.90, 1.40), "B2": (-3.45, 1.70), "B3": (-3.90, 2.05), "B4": (-3.40, 2.40),
    "C1": (-2.15, 1.35), "C2": (-1.50, 1.30), "C3": (-1.00, 1.65),
    "C4": (-1.80, 1.80), "C5": (-2.20, 2.35), "C6": (-1.25, 2.30),
}
OUT_BLUE = {"A5", "C6"}                  # outside: 14 Na+ and 2 K+
IN_POS = {
    "a1": (-6.30, -0.90), "a2": (-5.65, -0.95), "a3": (-6.00, -1.40),
    "a4": (-5.30, -1.40), "a5": (-6.35, -1.85), "a6": (-5.65, -1.85),
    "b1": (-3.85, -0.80), "b2": (-3.45, -1.05), "b3": (-3.85, -1.40), "b4": (-3.40, -1.75),
    "c1": (-2.10, -0.70), "c2": (-1.45, -0.65), "c3": (-1.00, -1.05),
    "c4": (-1.75, -1.20), "c5": (-2.20, -1.70), "c6": (-1.30, -1.70),
}
IN_ORANGE = {"a5", "c3"}                 # inside: 14 K+ and 2 Na+

# the four Na+ that enter, and where they come to rest inside
NA_MOVERS = [("B1", (-4.30, -1.70)), ("A4", (-4.80, -1.55)),
             ("A2", (-4.35, -1.15)), ("B3", (-4.85, -1.00))]
# the four K+ that leave, and where they come to rest outside
K_MOVERS = [("c1", (-2.70, 2.35)), ("b2", (-3.00, 2.00)),
            ("c5", (-2.55, 1.70)), ("b4", (-3.05, 1.45))]


class Part2(Scene):
    def advance(self, ta, tb, run_time):
        """Animations that draw the trace from ta to tb (ms) behind its leading dot."""
        piece = trace_piece(ta, tb)
        self.pieces.append(piece)

        def move(m, a):
            t = ta + a * (tb - ta)
            m.move_to(P(t, V(t)))

        return [
            Create(piece, run_time=run_time, rate_func=linear),
            UpdateFromAlphaFunc(self.lead, move, run_time=run_time, rate_func=linear),
        ]

    def construct(self):
        self.pieces = []

        # ================================================= LEFT: the membrane patch
        band = Rectangle(width=BAND_W, height=BAND_H, stroke_color=GREY_B, stroke_width=2,
                         fill_color=MEMBRANE, fill_opacity=1).move_to(pt(BAND_X, BAND_Y))
        na_pore, na_l, na_r = make_channel(NA_X, SODIUM)
        k_pore, k_l, k_r = make_channel(K_X, POTASSIUM)

        # the Na+ channel's plug: a ball on a 0.3 tether under the right pillar
        anchor_closed = pt(NA_X + 0.10, BAND_Y - 0.5)
        anchor_open = anchor_closed + RIGHT * SLIDE
        plug_line = Line(anchor_closed, anchor_closed + DOWN * 0.3, color=SODIUM, stroke_width=4)
        plug_dot = Dot(anchor_closed + DOWN * 0.3, radius=0.12, color=SODIUM)
        plug = VGroup(plug_line, plug_dot)
        mouth = pt(NA_X, BAND_Y - 0.4)                      # the pore's inside mouth, at y = 0.0
        to_mouth = mouth - anchor_open
        swing = np.arctan2(to_mouth[1], to_mouth[0]) - 1.5 * PI   # clockwise, from hanging down

        na_label = Tex("Na$^+$", " channel", font_size=30)
        na_label[0].set_color(SODIUM)
        k_label = Tex("K$^+$", " channel", font_size=30)
        k_label[0].set_color(POTASSIUM)
        # inside the band, beside their channels and clear of the open pillars (0.46 from centre)
        na_label.next_to(pt(NA_X - 0.55, BAND_Y), LEFT, buff=0)
        k_left = min(K_X + 0.6, BAND_RIGHT - 0.09 - k_label.width)
        k_label.next_to(pt(k_left, BAND_Y), RIGHT, buff=0)

        outside = Tex("outside", font_size=30, color=GREY_A).move_to(pt(-6.0, 3.1))
        inside = Tex("inside", font_size=30, color=GREY_A).move_to(pt(-6.0, -2.35))

        out = {k: ion(p, POTASSIUM if k in OUT_BLUE else SODIUM) for k, p in OUT_POS.items()}
        inn = {k: ion(p, SODIUM if k in IN_ORANGE else POTASSIUM) for k, p in IN_POS.items()}

        patch = VGroup(
            band, na_pore, k_pore, na_l, na_r, k_l, k_r, plug,
            na_label, k_label, outside, inside,
            *out.values(), *inn.values(),
        )

        # ================================================= RIGHT: the voltage graph
        v_axis = Line(P(0, V_LO), P(0, V_HI), color=GREY_B, stroke_width=2)
        t_axis = Line(P(0, V_LO), P(T_MAX, V_LO), color=GREY_B, stroke_width=2)
        tick70 = Line(P(0, -70) + LEFT * 0.1, P(0, -70), color=GREY_B, stroke_width=2)
        tick40 = Line(P(0, 40) + LEFT * 0.1, P(0, 40), color=GREY_B, stroke_width=2)
        lab70 = Tex(r"$-70$ mV", font_size=30).next_to(tick70, LEFT, buff=0.12)
        lab40 = Tex(r"$+40$ mV", font_size=30).next_to(tick40, LEFT, buff=0.12)
        rest_line = DashedLine(P(0, -70), P(T_MAX, -70), dash_length=0.12,
                               color=GREY_B, stroke_width=2)
        graph = VGroup(v_axis, t_axis, tick70, tick40, lab70, lab40, rest_line)

        thr_line = DashedLine(P(0, -55), P(T_MAX, -55), dash_length=0.12,
                              color=GREEN, stroke_width=2.5)
        thr_label = Tex("threshold", font_size=30, color=GREEN)
        thr_label.next_to(P(4.4, -55), UP, buff=0.1)

        self.lead = Dot(P(0, V(0)), radius=0.07, color=VOLTAGE)
        lead = self.lead

        # ================================================= Beat 1: at rest
        cap = caption(r"At rest both channels are shut\\and the voltage holds at $-70$ mV.")
        self.play(FadeIn(patch), FadeIn(graph), FadeIn(lead), run_time=1.2)
        self.play(FadeIn(cap, run_time=0.8), *self.advance(0.0, 1.0, 1.5))
        self.wait(5.8)

        # ================================================= Beat 2: nudged up to threshold
        self.play(FadeOut(cap), run_time=0.35)
        cap = caption(r"Inputs from other cells nudge the voltage\\up to threshold: $-55$ mV.")
        self.play(FadeIn(cap), FadeIn(thr_line), FadeIn(thr_label), run_time=0.7)

        mark_x = [-5.5, -5.9, -6.3]
        marks = [MathTex("+", font_size=30, color=VOLTAGE).move_to(pt(x, -0.3)) for x in mark_x]
        slide_in = LaggedStart(
            *[FadeIn(m, shift=RIGHT * (x + 6.7), run_time=0.9) for m, x in zip(marks, mark_x)],
            lag_ratio=0.3,
        )
        self.play(slide_in, *self.advance(1.0, 1.5, 1.5))
        self.play(thr_line.animate(run_time=0.7, rate_func=there_and_back).set_stroke(width=9))
        self.wait(4.5)

        # ================================================= Beat 3: Na+ channels open, Na+ in
        self.play(FadeOut(cap), *[FadeOut(m) for m in marks], run_time=0.35)
        cap = caption("Na$^+$", " channels snap open. ", "Na$^+$",
                      r" floods in\\and the voltage shoots to $+40$ mV.")
        self.play(FadeIn(cap), run_time=0.5)
        self.wait(0.3)
        self.play(
            na_l.animate.shift(LEFT * SLIDE),
            na_r.animate.shift(RIGHT * SLIDE),
            plug.animate.shift(RIGHT * SLIDE),
            run_time=0.3,
        )
        na_trips = [
            trip(out[name], [pt(NA_X, 1.1), pt(NA_X, -0.45), pt(*rest)])
            for name, rest in NA_MOVERS
        ]
        self.play(LaggedStart(*na_trips, lag_ratio=0.5 / 1.2), *self.advance(1.5, 2.0, 2.7))
        self.play(Indicate(lab40, scale_factor=1.25, color=VOLTAGE), run_time=0.7)
        self.wait(4.8)

        # ================================================= Beat 4: the Na+ channel plugs itself
        self.play(FadeOut(cap), run_time=0.35)
        cap = caption("Within a millisecond the ", "Na$^+$", r" channels\\plug themselves shut.")
        self.play(FadeIn(cap), run_time=0.5)
        self.wait(0.4)
        self.play(Rotate(plug, angle=swing, about_point=anchor_open), run_time=0.8)
        blocked = out["B2"]
        self.play(blocked.animate.move_to(pt(NA_X, 1.1)), run_time=0.9)
        self.wait(0.3)
        self.play(
            blocked.animate.move_to(pt(NA_X + 0.1, 1.9)),
            Indicate(lead, scale_factor=2.2, color=VOLTAGE),
            run_time=0.9,
        )
        self.wait(2.2)

        # ================================================= Beat 5: K+ channels open, K+ out
        self.play(FadeOut(cap), run_time=0.35)
        cap = caption("Slower ", "K$^+$", " channels open. ", "K$^+$",
                      r" flows out\\and the voltage falls back.")
        self.play(FadeIn(cap), run_time=0.5)
        self.wait(0.3)
        self.play(k_l.animate.shift(LEFT * SLIDE), k_r.animate.shift(RIGHT * SLIDE), run_time=0.6)
        k_trips = [
            trip(inn[name], [pt(K_X, -0.35), pt(K_X, 1.1), pt(*rest)])
            for name, rest in K_MOVERS
        ]
        self.play(LaggedStart(*k_trips, lag_ratio=0.5 / 1.2), *self.advance(2.0, 3.0, 2.7))
        self.wait(4.6)

        # ================================================= Beat 6: the dip, then reset
        self.play(FadeOut(cap), run_time=0.35)
        cap = caption("K$^+$", r" channels close late: the voltage dips\\"
                               r"to $-80$ mV, then settles at $-70$ mV.")
        self.play(FadeIn(cap), run_time=0.5)
        self.play(
            k_l.animate(run_time=1.5).shift(RIGHT * SLIDE),
            k_r.animate(run_time=1.5).shift(LEFT * SLIDE),
            *self.advance(3.0, 3.5, 1.5),
        )
        self.play(*self.advance(3.5, 4.0, 0.7))
        self.play(
            na_l.animate(run_time=0.6).shift(RIGHT * SLIDE),
            na_r.animate(run_time=0.6).shift(LEFT * SLIDE),
            plug.animate(run_time=0.6).shift(LEFT * SLIDE),
            *self.advance(4.0, 4.5, 0.7),
        )
        self.play(
            Rotate(plug, angle=-swing, about_point=anchor_closed, run_time=0.7),
            *self.advance(4.5, 5.0, 0.7),
        )
        self.wait(4.4)

        # ================================================= Beat 7: all in about 2 ms
        self.play(FadeOut(cap), run_time=0.35)
        cap = caption("One action potential: ", "Na$^+$", " in, then ", "K$^+$",
                      r" out,\\all in about 2 milliseconds.", base=VOLTAGE)
        self.play(FadeIn(cap), run_time=0.5)

        bx0, bx1 = P(1.5, 0)[0], P(3.5, 0)[0]          # threshold crossing ... bottom of the dip
        bracket = VMobject(color=WHITE, stroke_width=3).set_points_as_corners(
            [pt(bx0, 2.60), pt(bx0, 2.75), pt(bx1, 2.75), pt(bx1, 2.60)]
        )
        br_label = Tex(r"$\approx 2$ ms", font_size=36).move_to(pt((bx0 + bx1) / 2, 3.15))
        self.play(Create(bracket), FadeIn(br_label), run_time=0.8)

        self.add(lead)                                  # keep the leading dot on top
        self.play(*[
            p.animate(run_time=0.9, rate_func=there_and_back).set_stroke(color=WHITE, width=9)
            for p in self.pieces
        ])
        self.wait(4.5)
