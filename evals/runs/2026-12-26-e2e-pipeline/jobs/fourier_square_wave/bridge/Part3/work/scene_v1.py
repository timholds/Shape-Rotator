from manim import *
import math

# ---------------- style-guide layout ----------------
AX_ORIGIN = np.array([0.0, 0.3, 0.0])   # data (0, 0) on screen
TOP_Y = 3.4
CAP_Y = -3.3
READ_Y = -2.4
X_MIN, X_MAX = -1.0, 1.0                 # ZOOM view
X_STEP = 0.001                           # 2001 samples across the view
X_PROBE = 0.3

STEPS_PROBE = [2, 3, 4, 5, 6, 8, 10, 20, 50]
STEPS_PEAK = [3, 5, 10, 50]


# ---------------- maths ----------------
def S(n, x):
    """S_n(x) = (4/pi) * sum_{j=1}^{n} sin((2j-1)x)/(2j-1)."""
    k = 2 * np.arange(1, n + 1) - 1
    return float((4 / np.pi) * np.sum(np.sin(k * x) / k))


def Si(x, terms=30):
    return sum((-1) ** m * x ** (2 * m + 1) / ((2 * m + 1) * math.factorial(2 * m + 1))
               for m in range(terms))


GIBBS = 2 / np.pi * Si(np.pi)            # limit of the peak height, ~1.179


def peak_x(n):
    return np.pi / (2 * n)               # first maximum right of the jump


def peak_y(n):
    return S(n, peak_x(n))


# ---------------- builders ----------------
def make_axes():
    ax = Axes(
        x_range=[X_MIN, X_MAX, 0.5],
        y_range=[-1.5, 1.5, 0.5],
        x_length=12,
        y_length=4,
        tips=False,
        x_axis_config={"tick_size": 0.07},
    )
    ax.shift(AX_ORIGIN - ax.c2p(0, 0))
    ax.x_axis.set_stroke(GREY_B, width=2)
    return ax


def make_frame(ax):
    h1 = MathTex("1", font_size=24, color=GREY_B).move_to([-6.4, ax.c2p(0, 1)[1], 0])
    hm1 = MathTex("-1", font_size=24, color=GREY_B).move_to([-6.4, ax.c2p(0, -1)[1], 0])
    tm = MathTex("-0.5", font_size=24, color=GREY_B).next_to(ax.c2p(-0.5, 0), DOWN, buff=0.18)
    tp = MathTex("0.5", font_size=24, color=GREY_B).next_to(ax.c2p(0.5, 0), DOWN, buff=0.18)
    return VGroup(ax.x_axis, h1, hm1, tm, tp)


def make_target(ax):
    segs = VGroup(
        DashedLine(ax.c2p(X_MIN, -1), ax.c2p(0, -1), dash_length=0.12),
        DashedLine(ax.c2p(0, -1), ax.c2p(0, 1), dash_length=0.12),
        DashedLine(ax.c2p(0, 1), ax.c2p(X_MAX, 1), dash_length=0.12),
    )
    segs.set_stroke(WHITE, width=3, opacity=0.6)
    return segs


def make_curve(ax, n):
    c = ax.plot(lambda x, n=n: S(n, x), x_range=[X_MIN, X_MAX, X_STEP],
                use_smoothing=False, color=YELLOW, stroke_width=4)
    c.set_z_index(2)
    return c


def make_probe(ax):
    line = DashedLine(ax.c2p(X_PROBE, -1.5), ax.c2p(X_PROBE, 1.5), dash_length=0.12,
                      color=GREY_B, stroke_width=2)
    label = MathTex("x = 0.3", font_size=24, color=GREY_B).next_to(line, UP, buff=0.2)
    return line, label


def make_counter(n):
    m = MathTex(f"n = {n}", font_size=28, color=WHITE)
    m.move_to([-6 + m.width / 2, READ_Y, 0])
    return m


def make_peak_readout(n):
    m = MathTex(r"\text{peak} = " + f"{peak_y(n):.2f}", font_size=28, color=RED)
    m.move_to([6 - m.width / 2, READ_Y, 0])
    return m


def caption(s):
    t = Text(s, font_size=30, color=WHITE)
    if t.width > 13:
        t.scale_to_fit_width(13)
    t.move_to([0, CAP_Y, 0])
    return t


class Part3(Scene):
    def construct(self):
        ax = make_axes()
        frame = make_frame(ax)
        target = make_target(ax)
        curves = {n: make_curve(ax, n) for n in sorted(set([1, 2] + STEPS_PROBE + STEPS_PEAK))}

        # ---------- Beat 1: follow the point x = 0.3 ----------
        title = Text("What happens as n grows?", font_size=40, color=WHITE).move_to([0, TOP_Y, 0])
        self.play(FadeIn(title), run_time=0.8)
        self.play(FadeIn(frame), FadeIn(target), run_time=1.0)

        vline, vlabel = make_probe(ax)
        self.play(Create(vline), FadeIn(vlabel), run_time=0.8)

        cap = caption("Follow one point, x = 0.3, as waves are added")
        self.play(FadeOut(title), FadeIn(cap), run_time=0.6)

        curve = curves[1].copy()
        self.play(Create(curve), run_time=1.0)
        dot = Dot(ax.c2p(X_PROBE, S(1, X_PROBE)), radius=0.08, color=YELLOW).set_z_index(3)
        counter = make_counter(1)
        self.play(FadeIn(dot, scale=0.5), FadeIn(counter), run_time=0.5)
        self.wait(1.0)

        for n in STEPS_PROBE:
            new_counter = make_counter(n)
            self.play(
                Transform(curve, curves[n]),
                dot.animate.move_to(ax.c2p(X_PROBE, S(n, X_PROBE))),
                ReplacementTransform(counter, new_counter),
                run_time=0.8,
            )
            counter = new_counter
        self.wait(0.4)

        self.play(FadeOut(cap), run_time=0.4)
        cap = caption("It swings past 1, then settles on f(0.3) = 1")
        self.play(FadeIn(cap), run_time=0.5)
        self.wait(2.6)

        # ---------- Beat 2: the peak beside the jump ----------
        self.play(FadeOut(dot), FadeOut(vline), FadeOut(vlabel), FadeOut(cap), run_time=0.6)
        new_counter = make_counter(2)
        self.play(Transform(curve, curves[2]), ReplacementTransform(counter, new_counter), run_time=1.0)
        counter = new_counter

        rdot = Dot(ax.c2p(peak_x(2), peak_y(2)), radius=0.08, color=RED).set_z_index(3)
        gline = DashedLine(ax.c2p(0, GIBBS), ax.c2p(1, GIBBS), dash_length=0.1,
                           color=RED, stroke_width=2)
        readout = make_peak_readout(2)
        cap = caption("The bump beside the jump stays about 1.18 tall")
        self.play(Create(gline), FadeIn(rdot, scale=0.5), FadeIn(readout), FadeIn(cap), run_time=1.0)
        self.wait(1.5)

        def peak_step(n):
            nonlocal counter, readout
            new_counter = make_counter(n)
            new_readout = make_peak_readout(n)
            self.play(
                Transform(curve, curves[n]),
                rdot.animate.move_to(ax.c2p(peak_x(n), peak_y(n))),
                ReplacementTransform(counter, new_counter),
                ReplacementTransform(readout, new_readout),
                run_time=1.5,
            )
            counter, readout = new_counter, new_readout

        for n in STEPS_PEAK[:2]:
            peak_step(n)

        self.play(FadeOut(cap), run_time=0.4)
        cap = caption("The Gibbs phenomenon: it narrows but never shrinks")
        self.play(FadeIn(cap), run_time=0.5)

        for n in STEPS_PEAK[2:]:
            peak_step(n)
        self.wait(1.0)

        # ---------- Beat 3: the bump slides past the point ----------
        self.play(FadeIn(vline), FadeIn(vlabel), FadeOut(cap), run_time=0.8)
        arrow = Arrow(ax.c2p(0.22, 0.75), ax.c2p(0.05, 0.75), buff=0,
                      color=GREY_A, stroke_width=3)
        cap = caption("The bump slides past each point, and the point settles")
        self.play(GrowArrow(arrow), FadeIn(cap), run_time=0.6)
        self.wait(1.0)
        self.play(FadeOut(arrow), run_time=0.5)
        self.wait(3.0)

        self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.5)
