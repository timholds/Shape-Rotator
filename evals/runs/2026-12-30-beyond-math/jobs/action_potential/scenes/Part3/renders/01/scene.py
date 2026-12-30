from manim import *
import numpy as np

# ------------------------------------------------------------------
# Style-guide constants
# ------------------------------------------------------------------
NA_COL = ORANGE          # sodium
V_COL = YELLOW           # voltage
THR_COL = GREEN          # threshold
AX_COL = GREY_B          # axes, resting level

CAPTION_Y = -3.3
CAPTION_SIZE = 44
LABEL_SIZE = 36
SMALL_SIZE = 30

# ------------------------------------------------------------------
# Voltage graph: lower-left corner (t = 0 ms, -90 mV) at (-5.2, -1.3),
# 6.3 wide for 14 ms (0.45 units per ms), 4.4 tall for 140 mV.
# ------------------------------------------------------------------
X0, Y0 = -5.2, -1.3
PLOT_W, PLOT_H = 6.3, 4.4
T_MAX = 14.0
V_LO, V_HI = -90.0, 50.0
UX = PLOT_W / T_MAX
UY = PLOT_H / (V_HI - V_LO)

REST, THR, PEAK, DIP = -70.0, -55.0, 40.0, -80.0
WEAK_TOP = -62.0

# Slopes (mV per ms) used at two keypoints of the standard spike. They are
# the same for every spike, so each spike has the same shape from the
# threshold crossing onward.
M_THR = 50.0                                    # passing threshold, rising
M_FALL = -2.0 * 110.0 * 20.0 / (110.0 + 20.0)   # passing -70 on the way down

TRACE_SPEED = 1.25   # ms of trace drawn per second of video


def P(t, v):
    """Frame point for time t (ms) and voltage v (mV)."""
    return np.array([X0 + UX * t, Y0 + UY * (v - V_LO), 0.0])


def spike_knots(t_push, t0):
    """Climb from rest (starting at t_push) to threshold at t0, then the
    standard spike.  Entries are (time, voltage, slope)."""
    return [
        (t_push, REST, 0.0),
        (t0, THR, M_THR),
        (t0 + 0.5, PEAK, 0.0),
        (t0 + 1.5, REST, M_FALL),
        (t0 + 2.0, DIP, 0.0),
        (t0 + 3.5, REST, 0.0),
    ]


KNOTS = (
    [(0.0, REST, 0.0), (1.0, REST, 0.0), (1.5, WEAK_TOP, 0.0), (3.0, REST, 0.0)]
    + spike_knots(4.0, 4.5)
    + spike_knots(9.5, 9.8)
    + [(T_MAX, REST, 0.0)]
)


def V(t):
    """Voltage (mV) at time t (ms): monotone cubic pieces between keypoints,
    so the trace rises or falls steadily from one keypoint to the next and
    never passes +40 or -80."""
    t = min(max(t, 0.0), T_MAX)
    for (ta, va, ma), (tb, vb, mb) in zip(KNOTS[:-1], KNOTS[1:]):
        if t <= tb:
            h = tb - ta
            s = (t - ta) / h
            return (
                (2 * s**3 - 3 * s**2 + 1) * va
                + (s**3 - 2 * s**2 + s) * h * ma
                + (-2 * s**3 + 3 * s**2) * vb
                + (s**3 - s**2) * h * mb
            )
    return KNOTS[-1][1]


GRID = np.round(np.arange(0, 1401) * 0.01, 6)          # every 0.01 ms
PTS = np.array([P(t, V(t)) for t in GRID])


def trace_points(t_now):
    """Points of the trace from t = 0 up to t_now."""
    idx = int(np.searchsorted(GRID, t_now, side="left"))
    return np.vstack([PTS[: max(idx, 1)], P(t_now, V(t_now))])


def caption(tex, color=WHITE):
    c = Tex(tex, font_size=CAPTION_SIZE, color=color)
    if c.width > 12.6:
        c.scale_to_fit_width(12.6)
    c.move_to([0, CAPTION_Y, 0])
    return c


def stim_arrow(t_ms, length):
    """White up-arrow under the time axis at time t_ms, tip at y = -1.4."""
    x = X0 + UX * t_ms
    tip_y = Y0 - 0.1
    return Arrow(
        [x, tip_y - length, 0],
        [x, tip_y, 0],
        buff=0,
        color=WHITE,
        stroke_width=4,
        tip_length=0.16,
        max_tip_length_to_length_ratio=1.0,
        max_stroke_width_to_length_ratio=100,
    )


class Part3(Scene):
    def run_trace(self, trace, dot, t_from, t_to, *extra):
        """Draw the trace from t_from to t_to (ms) behind its leading dot."""
        run_time = (t_to - t_from) / TRACE_SPEED

        def upd_trace(m, alpha):
            m.set_points_as_corners(trace_points(t_from + (t_to - t_from) * alpha))

        def upd_dot(m, alpha):
            t = t_from + (t_to - t_from) * alpha
            m.move_to(P(t, V(t)))

        self.play(
            UpdateFromAlphaFunc(trace, upd_trace, run_time=run_time, rate_func=linear),
            UpdateFromAlphaFunc(dot, upd_dot, run_time=run_time, rate_func=linear),
            *extra,
        )

    def construct(self):
        # ------------------------------------------------------------
        # The graph
        # ------------------------------------------------------------
        v_axis = Line(P(0, V_LO), P(0, V_HI), color=AX_COL, stroke_width=2)
        t_axis = Line(P(0, V_LO), P(T_MAX, V_LO), color=AX_COL, stroke_width=2)
        ticks = VGroup(*[
            Line(P(0, v) + 0.12 * LEFT, P(0, v), color=AX_COL, stroke_width=2)
            for v in (REST, PEAK)
        ])
        lab_rest = Tex(r"$-70$ mV", font_size=SMALL_SIZE).next_to(ticks[0], LEFT, buff=0.12)
        lab_peak = Tex(r"$+40$ mV", font_size=SMALL_SIZE).next_to(ticks[1], LEFT, buff=0.12)

        rest_line = DashedLine(
            P(0, REST), P(T_MAX, REST), color=AX_COL, stroke_width=2, dash_length=0.12
        )
        thr_line = DashedLine(
            P(0, THR), P(T_MAX, THR), color=THR_COL, stroke_width=2, dash_length=0.12
        )
        thr_lab = Tex(r"threshold", font_size=SMALL_SIZE, color=THR_COL)
        thr_lab.move_to([X0 + 0.1, P(0, THR)[1] + 0.1, 0], aligned_edge=DL)

        trace = VMobject(stroke_color=V_COL, stroke_width=5)
        trace.set_points_as_corners(trace_points(0.0))
        trace.set_z_index(2)
        dot = Dot(P(0, REST), radius=0.07, color=V_COL).set_z_index(3)

        # ------------------------------------------------------------
        # Beat 1: a weak push fades away
        # ------------------------------------------------------------
        self.play(
            Create(v_axis),
            Create(t_axis),
            Create(ticks),
            FadeIn(lab_rest),
            FadeIn(lab_peak),
            Create(rest_line),
            Create(thr_line),
            FadeIn(thr_lab),
            run_time=1.2,
        )

        arrow1 = stim_arrow(1.0, 0.35)
        cap1 = caption(r"A weak push fades away. No spike.")
        self.play(GrowArrow(arrow1), FadeIn(cap1), FadeIn(dot), run_time=0.6)
        self.add(trace)
        self.run_trace(trace, dot, 0.0, 3.0)
        self.wait(3.0)

        # ------------------------------------------------------------
        # Beat 2: a push that reaches threshold sets off a full spike
        # ------------------------------------------------------------
        arrow2 = stim_arrow(4.0, 0.7)
        cap2 = caption(r"A push that reaches threshold\\sets off a full spike.")
        self.play(FadeOut(cap1), run_time=0.3)
        self.play(GrowArrow(arrow2), FadeIn(cap2), run_time=0.6)
        self.run_trace(trace, dot, 3.0, 4.5)
        # the green line flashes as the trace crosses it
        self.run_trace(
            trace, dot, 4.5, 8.0,
            thr_line.animate(run_time=0.6, rate_func=there_and_back).set_stroke(
                color=GREEN_A, width=8
            ),
        )
        self.wait(2.8)

        # ------------------------------------------------------------
        # Beat 3: a stronger push gives exactly the same spike
        # ------------------------------------------------------------
        arrow3 = stim_arrow(9.5, 1.05)
        cap3 = caption(r"A stronger push? The spike is\\exactly the same size.")
        self.play(FadeOut(cap2), run_time=0.3)
        self.play(GrowArrow(arrow3), FadeIn(cap3), run_time=0.6)
        self.run_trace(trace, dot, 8.0, 9.8)
        self.run_trace(trace, dot, 9.8, T_MAX)

        peak_line = DashedLine(
            P(5.0, PEAK), P(10.3, PEAK), color=V_COL, stroke_width=2.5, dash_length=0.1
        )
        self.play(Create(peak_line), run_time=0.8)
        self.wait(2.2)

        # ------------------------------------------------------------
        # Beat 4: the loop that feeds itself
        # ------------------------------------------------------------
        self.play(
            FadeOut(cap3),
            FadeOut(arrow1),
            FadeOut(arrow2),
            FadeOut(arrow3),
            FadeOut(lab_rest),
            FadeOut(lab_peak),
            run_time=0.5,
        )

        lab1 = Tex(r"Na$^+$", r" channels open", font_size=LABEL_SIZE)
        lab1[0].set_color(NA_COL)
        lab1.move_to([4.3, 2.5, 0])

        lab2 = Tex(r"Na$^+$", r" flows in", font_size=LABEL_SIZE)
        lab2[0].set_color(NA_COL)
        lab2.move_to([5.8, -0.5, 0])
        over = lab2.get_right()[0] - 6.75      # keep clear of the frame edge
        if over > 0:
            lab2.shift(LEFT * over)

        lab3 = Tex(r"voltage rises", font_size=LABEL_SIZE, color=V_COL)
        lab3.move_to([2.9, -0.5, 0])

        clear = 0.3
        a_start = np.array([lab1.get_right()[0] - 0.55, lab1.get_bottom()[1] - clear, 0])
        a_end = np.array([lab2.get_center()[0] + 0.1, lab2.get_top()[1] + clear, 0])
        b_start = np.array([lab2.get_center()[0] - 0.2, lab2.get_bottom()[1] - clear, 0])
        b_end = np.array([lab3.get_center()[0] + 0.2, lab3.get_bottom()[1] - clear, 0])
        c_start = np.array([lab3.get_center()[0] - 0.1, lab3.get_top()[1] + clear, 0])
        c_end = np.array([lab1.get_left()[0] + 0.55, lab1.get_bottom()[1] - clear, 0])

        # negative angle = clockwise arc
        specs = [
            (a_start, a_end, -60 * DEGREES),
            (b_start, b_end, -80 * DEGREES),
            (c_start, c_end, -60 * DEGREES),
        ]
        arrows = [
            CurvedArrow(s, e, angle=a, color=WHITE, stroke_width=4, tip_length=0.22)
            for s, e, a in specs
        ]
        loop_path = VMobject(stroke_color=V_COL, stroke_width=8)
        loop_path.set_points(
            np.vstack([ArcBetweenPoints(s, e, angle=a).points for s, e, a in specs])
        )
        loop_path.set_z_index(4)

        for lab, arr in zip((lab1, lab2, lab3), arrows):
            self.play(FadeIn(lab), run_time=0.5)
            self.wait(0.4)
            self.play(Create(arr), run_time=0.5)

        cap4 = caption(
            r"Past threshold this loop feeds itself:\\the spike is all-or-nothing.",
            color=V_COL,
        )
        self.play(FadeIn(cap4), run_time=0.5)
        self.wait(0.5)

        # a yellow flash runs round the loop, then again, faster
        self.play(
            ShowPassingFlash(loop_path.copy(), time_width=0.3, run_time=1.5, rate_func=linear)
        )
        self.play(
            ShowPassingFlash(loop_path.copy(), time_width=0.3, run_time=0.7, rate_func=linear)
        )
        self.wait(4.0)
