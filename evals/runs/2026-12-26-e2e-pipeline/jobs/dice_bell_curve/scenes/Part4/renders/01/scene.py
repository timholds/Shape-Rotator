from manim import *
import numpy as np
from math import sqrt, pi, exp

# ---------------------------------------------------------------- constants
BASE_Y = -2.4          # chart baseline
TICK_Y = -2.75         # tick label centres
CAPTION_Y = -3.3       # caption centre
TITLE_Y = 3.4
COUNTER_LEFT = -6.4
COUNTER_Y = 2.6
MAX_H = 4.0            # tallest bar is 4 units
BASE_LEFT, BASE_RIGHT = -6.2, 6.2

FACES = [1, 1, 1, 2, 2, 3]          # the lopsided die
WEIGHTS = [FACES.count(v) for v in (1, 2, 3)]  # [3, 2, 1] faces showing 1, 2, 3


# ---------------------------------------------------------------- maths
def lopsided_counts(n):
    """Ways (out of 6^n) to roll each sum s = n..3n with n lopsided dice.
    new count at s = 3*old(s-1) + 2*old(s-2) + 1*old(s-3)."""
    counts = [1]  # index = sum; zero dice: sum 0 one way
    for _ in range(n):
        new = [0] * (len(counts) + len(WEIGHTS))
        for i, c in enumerate(counts):
            if c:
                for j, wt in enumerate(WEIGHTS):
                    new[i + j + 1] += c * wt
        counts = new
    return {s: counts[s] for s in range(n, 3 * n + 1)}


def seq(n, lo, hi):
    c = lopsided_counts(n)
    return [c[s] for s in range(lo, hi + 1)]


# checks against the plan's must_be_correct
assert WEIGHTS == [3, 2, 1]
assert seq(1, 1, 3) == [3, 2, 1]
assert seq(2, 2, 6) == [9, 12, 10, 4, 1]
assert seq(3, 3, 9) == [27, 54, 63, 44, 21, 6, 1]
assert seq(5, 5, 15) == [243, 810, 1485, 1800, 1590, 1052, 530, 200, 55, 10, 1]
assert sum(seq(5, 5, 15)) == 6 ** 5
C20 = lopsided_counts(20)
assert sum(C20.values()) == 6 ** 20
assert sum(C20[s] for s in range(51, 61)) / 6 ** 20 < 1e-6

MU20 = 20 * 5 / 3          # 100/3
SIGMA20 = sqrt(20 * 5 / 9)  # 10/3
assert abs(SIGMA20 - 10 / 3) < 1e-12


def chart_layout(n):
    """Shown sum range, spacing and centre sum for n lopsided dice."""
    if n == 20:
        lo, hi = 20, 50
    else:
        lo, hi = n, 3 * n
    k = hi - lo + 1
    w = min(1.5, 12 / k)
    mid = (lo + hi) / 2
    return lo, hi, w, mid


# ---------------------------------------------------------------- builders
PIPS = {
    1: [(0, 0)],
    2: [(1, 1), (-1, -1)],
    3: [(1, 1), (0, 0), (-1, -1)],
    4: [(-1, 1), (1, 1), (-1, -1), (1, -1)],
    5: [(-1, 1), (1, 1), (0, 0), (-1, -1), (1, -1)],
    6: [(-1, 1), (1, 1), (-1, 0), (1, 0), (-1, -1), (1, -1)],
}


def make_die(face, side):
    body = RoundedRectangle(
        corner_radius=0.1 * side, width=side, height=side,
        stroke_color=WHITE, stroke_width=2,
        fill_color=GREY_E, fill_opacity=1,
    )
    pips = VGroup(*[
        Dot(point=np.array([dx * 0.27 * side, dy * 0.27 * side, 0]),
            radius=0.085 * side, color=WHITE)
        for dx, dy in PIPS[face]
    ])
    return VGroup(body, pips)


def make_bars(n):
    lo, hi, w, mid = chart_layout(n)
    counts = lopsided_counts(n)
    cmax = max(counts[s] for s in range(lo, hi + 1))
    bars = VGroup()
    for s in range(lo, hi + 1):
        h = max(MAX_H * counts[s] / cmax, 0.001)
        bar = Rectangle(width=0.85 * w, height=h,
                        fill_color=PURPLE, fill_opacity=1, stroke_width=0)
        bar.move_to(np.array([(s - mid) * w, BASE_Y + h / 2, 0]))
        bars.add(bar)
    return bars


def make_ticks(n, values):
    lo, hi, w, mid = chart_layout(n)
    return VGroup(*[
        Text(str(v), font_size=24).move_to(np.array([(v - mid) * w, TICK_Y, 0]))
        for v in values
    ])


def make_counter(n):
    t = Text("1 die" if n == 1 else f"{n} dice", font_size=30)
    t.move_to(np.array([COUNTER_LEFT + t.width / 2, COUNTER_Y, 0]))
    return t


def make_caption(*lines):
    cap = VGroup(*[Text(l, font_size=30) for l in lines]).arrange(DOWN, buff=0.18)
    cap.move_to(np.array([0, CAPTION_Y, 0]))
    if cap.get_bottom()[1] < -3.62:
        cap.shift(UP * (-3.62 - cap.get_bottom()[1]))
    return cap


def normal_pdf(x, mu, sigma):
    return exp(-0.5 * ((x - mu) / sigma) ** 2) / (sigma * sqrt(2 * pi))


# ---------------------------------------------------------------- scene
class Part4(Scene):
    def construct(self):
        # ---- Beat 1: the lopsided die (about 9 s)
        title = Text("Not just fair dice", font_size=40).move_to(np.array([0, TITLE_Y, 0]))
        self.play(Write(title), run_time=1.5)

        row = VGroup(*[make_die(f, 0.6) for f in FACES])
        for i, d in enumerate(row):
            d.move_to(np.array([(i - 2.5) * 0.75, 2.55, 0]))
        self.play(LaggedStart(*[FadeIn(d, scale=0.8) for d in row], lag_ratio=0.15),
                  run_time=1.2)

        counter = make_counter(1)
        baseline = Line(np.array([BASE_LEFT, BASE_Y, 0]), np.array([BASE_RIGHT, BASE_Y, 0]),
                        color=WHITE, stroke_width=2)
        self.play(FadeIn(counter), Create(baseline), run_time=0.8)

        bars = make_bars(1)
        ticks = make_ticks(1, [1, 2, 3])
        self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.25),
                  FadeIn(ticks), run_time=1.5)
        self.add(bars)

        caption = make_caption("A lopsided die: faces 1, 1, 1, 2, 2, 3.")
        self.play(FadeIn(caption), run_time=0.6)
        self.wait(3.4)

        # ---- Beat 2: add more lopsided dice (about 10 s)
        self.play(FadeOut(caption), run_time=0.5)
        caption = make_caption("Add up more and more of them.")
        self.play(FadeIn(caption), run_time=0.5)

        steps = [(2, [2, 6]), (3, [3, 9]), (5, [5, 15]), (20, [20, 30, 40, 50])]
        for n, tick_vals in steps:
            new_bars = make_bars(n)
            new_ticks = make_ticks(n, tick_vals)
            new_counter = make_counter(n)
            self.play(
                ReplacementTransform(bars, new_bars),
                FadeOut(ticks), FadeIn(new_ticks),
                FadeOut(counter), FadeIn(new_counter),
                run_time=1.2,
            )
            bars, ticks, counter = new_bars, new_ticks, new_counter
            self.wait(0.8 if n != 20 else 1.0)

        # ---- Beat 3: the normal curve over the 20-dice bars (about 7 s)
        lo, hi, w20, mid20 = chart_layout(20)
        assert abs(w20 - 12 / 31) < 1e-12 and mid20 == 35
        p_max = max(C20[s] for s in range(lo, hi + 1)) / 6 ** 20

        def curve_point(s):
            h = MAX_H * normal_pdf(s, MU20, SIGMA20) / p_max
            return np.array([(s - mid20) * w20, BASE_Y + h, 0])

        curve = ParametricFunction(curve_point, t_range=[lo, hi, 0.1],
                                   color=YELLOW, stroke_width=5)

        self.play(FadeOut(caption), run_time=0.5)
        self.play(Create(curve), run_time=2.5, rate_func=linear)
        caption = make_caption("Lopsided start, yet the total is bell-shaped.")
        self.play(FadeIn(caption), run_time=0.5)
        self.wait(3.5)

        # ---- Beat 4: the Central Limit Theorem (about 12 s)
        self.play(FadeOut(VGroup(bars, curve, ticks, baseline, row, counter, caption)),
                  run_time=1.0)

        clt = Text("Central Limit Theorem", font_size=44, color=YELLOW)
        clt.move_to(np.array([0, 1.6, 0]))
        self.play(Write(clt), run_time=1.5)
        self.wait(0.5)

        line1 = Text("Add up many independent random amounts,", font_size=32)
        line1.move_to(np.array([0, 0.5, 0]))
        line2 = Text("and the total is close to a bell curve.", font_size=32)
        line2.move_to(np.array([0, -0.2, 0]))
        self.play(LaggedStart(FadeIn(line1), FadeIn(line2), lag_ratio=0.5), run_time=1.5)
        self.wait(3.0)

        caption = make_caption("Extreme totals need every roll to agree;",
                               "middle totals have many ways.")
        self.play(FadeIn(caption), run_time=0.6)
        self.wait(4.5)

        # final fade
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.5)
