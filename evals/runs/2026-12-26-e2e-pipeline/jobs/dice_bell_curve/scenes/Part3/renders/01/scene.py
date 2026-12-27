from manim import *
import numpy as np

# Layout constants (style guide)
BASE_Y = -2.4      # chart baseline
TICK_Y = -2.75     # tick label centres
CAP_Y = -3.3       # caption centre
TITLE_Y = 3.4      # title centre
MAX_H = 4.0        # tallest bar height in every chart
BASE_HALF = 6.2    # baseline runs from x = -6.2 to 6.2


def ways(n):
    """c[i] = number of ways n fair dice give sum n + i (repeated convolution)."""
    c = np.array([1], dtype=np.int64)
    for _ in range(n):
        c = np.convolve(c, np.ones(6, dtype=np.int64))
    return c


def spacing(n):
    return min(1.5, 12 / (5 * n + 1))


def bar_x(s, n):
    return (s - 3.5 * n) * spacing(n)


def make_bars(n):
    c = ways(n)
    w = spacing(n)
    top = c.max()
    bars = VGroup()
    for i, k in enumerate(c):
        s = n + i
        h = max(MAX_H * k / top, 1e-4)
        r = Rectangle(
            width=0.85 * w, height=h,
            stroke_width=0, fill_color=BLUE, fill_opacity=1,
        )
        r.move_to([bar_x(s, n), BASE_Y + h / 2, 0])
        bars.add(r)
    return bars


def make_tick(s, n):
    t = Text(str(s), font_size=24, color=WHITE)
    t.move_to([bar_x(s, n), TICK_Y, 0])
    return t


def make_counter(n):
    word = "die" if n == 1 else "dice"
    t = Text(f"{n} {word}", font_size=30, color=WHITE)
    t.move_to([-6.4 + t.width / 2, 2.6, 0])
    return t


def make_caption(s):
    t = Text(s, font_size=30, color=WHITE)
    if t.width > 13.0:
        t.scale_to_fit_width(13.0)
    t.move_to([0, CAP_Y, 0])
    return t


class Part3(Scene):
    def construct(self):
        # ---------------- Beat 1: 1, 2, 3, 5 dice ----------------
        title = Text("More dice, closer to a bell", font_size=40, color=WHITE)
        title.move_to([0, TITLE_Y, 0])
        note = Text("each chart rescaled to fit", font_size=22, color=GREY_B)
        note.move_to([6.4 - note.width / 2, 2.6, 0])

        self.play(Write(title), run_time=1.5)
        self.play(FadeIn(note), run_time=0.7)

        baseline = Line([-BASE_HALF, BASE_Y, 0], [BASE_HALF, BASE_Y, 0],
                        color=WHITE, stroke_width=2)
        n = 1
        bars = make_bars(n)
        lo = make_tick(n, n)
        hi = make_tick(6 * n, n)
        counter = make_counter(n)
        self.play(Create(baseline), FadeIn(counter), run_time=0.8)
        self.play(
            LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.15),
            FadeIn(lo), FadeIn(hi),
            run_time=1.2,
        )
        caption = make_caption("Each extra die smooths the shape further.")
        self.play(FadeIn(caption), run_time=0.8)
        self.wait(1.5)

        for n in [2, 3, 5]:
            new_bars = make_bars(n)
            new_lo = make_tick(n, n)
            new_hi = make_tick(6 * n, n)
            new_counter = make_counter(n)
            self.play(
                ReplacementTransform(bars, new_bars),
                ReplacementTransform(lo, new_lo),
                ReplacementTransform(hi, new_hi),
                ReplacementTransform(counter, new_counter),
                run_time=1.2,
            )
            self.wait(1.3)
            bars, lo, hi, counter = new_bars, new_lo, new_hi, new_counter

        # ---------------- Beat 2: 10 dice ----------------
        n = 10
        c10 = ways(n)
        bars10 = make_bars(n)
        lo10 = make_tick(10, n)
        mid10 = make_tick(35, n)
        hi10 = make_tick(60, n)
        counter10 = make_counter(n)
        self.play(
            FadeOut(note), FadeOut(caption),
            ReplacementTransform(bars, bars10),
            ReplacementTransform(lo, lo10),
            ReplacementTransform(hi, hi10),
            FadeIn(mid10),
            ReplacementTransform(counter, counter10),
            run_time=1.5,
        )
        caption = make_caption(f"Ten dice: sums from {n} to {6 * n}.")
        self.play(FadeIn(caption), run_time=0.8)
        self.wait(3.2)

        # ---------------- Beat 3: middle vs extreme ----------------
        top_idx = int(np.argmax(c10))
        top_sum = n + top_idx  # 35
        peak_bar = bars10[top_idx]
        lab35 = Text(f"Sum {top_sum}: {int(c10[top_idx]):,} ways",
                     font_size=26, color=WHITE)
        lab35.move_to([0, 2.1, 0])
        self.play(FadeOut(caption), run_time=0.5)
        self.play(peak_bar.animate.set_fill(GREEN, opacity=1), FadeIn(lab35),
                  run_time=1.0)
        self.wait(1.5)

        lab10 = Text(f"Sum {n}: {int(c10[0])} way", font_size=26, color=RED)
        lab10.move_to([-4.8, -0.6, 0])
        arrow = Arrow(
            start=[lab10.get_left()[0] + 0.3, lab10.get_bottom()[1] - 0.15, 0],
            end=[bar_x(n, n), BASE_Y, 0],
            buff=0, color=RED, stroke_width=5,
        )
        self.play(FadeIn(lab10), GrowArrow(arrow), run_time=1.0)
        self.wait(1.5)

        caption = make_caption(f"Out of {6 ** n:,} equally likely rolls.")
        self.play(FadeIn(caption), run_time=0.8)
        self.wait(3.4)

        # ---------------- Beat 4: the bell curve ----------------
        self.play(
            FadeOut(lab35), FadeOut(lab10), FadeOut(arrow), FadeOut(caption),
            peak_bar.animate.set_fill(BLUE, opacity=1),
            run_time=1.0,
        )
        mu = 3.5 * n
        sd = np.sqrt(n * 35 / 12)
        pmax = c10.max() / 6 ** n
        w = spacing(n)

        def bell_y(x):
            s = mu + x / w
            f = np.exp(-0.5 * ((s - mu) / sd) ** 2) / (sd * np.sqrt(2 * np.pi))
            return BASE_Y + MAX_H * f / pmax

        curve = FunctionGraph(
            bell_y, x_range=[bar_x(n, n), bar_x(6 * n, n), 0.02],
            color=YELLOW, stroke_width=5,
        )
        self.play(Create(curve), run_time=2.5, rate_func=linear)
        caption = make_caption(
            "The smooth limit is the bell curve, or normal distribution.")
        self.play(FadeIn(caption), run_time=0.8)
        self.wait(3.2)

        # Hold, then clear the frame for scene 4.
        self.wait(1.0)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.5)
