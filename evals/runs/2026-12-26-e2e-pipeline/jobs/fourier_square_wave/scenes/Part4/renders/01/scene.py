from manim import *
import numpy as np

PI = np.pi
N_PER_PIECE = 1000  # samples per plateau; 4 plateaus -> 4004 points across the FULL view

# FULL view plateaus of the square wave f(x): (start, end, value)
PIECES = [(-2 * PI, -PI, 1.0), (-PI, 0.0, -1.0), (0.0, PI, 1.0), (PI, 2 * PI, -1.0)]
JUMPS = [-PI, 0.0, PI]


def partial_sum(x, n):
    """S_n(x) = (4/pi) * sum_{j=1}^{n} sin((2j-1)x)/(2j-1)."""
    k = 2 * np.arange(1, n + 1) - 1
    return (4 / PI) * np.sum(np.sin(np.outer(x, k)) / k, axis=1)


class Part4(Scene):
    def construct(self):
        # ---------- FULL-view frame ----------
        axes = Axes(
            x_range=[-2 * PI, 2 * PI, PI],
            y_range=[-1.5, 1.5, 0.5],
            x_length=12,
            y_length=4,
            axis_config={
                "include_tip": False,
                "include_ticks": False,
                "stroke_width": 2,
                "color": GREY_B,
            },
        )
        axes.shift(np.array([0.0, 0.3, 0.0]) - axes.c2p(0, 0))
        x_axis = axes.x_axis
        ticks = VGroup(*[
            Line(axes.c2p(xv, 0) + 0.08 * DOWN, axes.c2p(xv, 0) + 0.08 * UP,
                 stroke_width=2, color=GREY_B)
            for xv in (-2 * PI, -PI, PI, 2 * PI)
        ])
        lab_one = MathTex("1", font_size=24, color=GREY_B).move_to(
            [-6.4, axes.c2p(0, 1)[1], 0])
        lab_mone = MathTex("-1", font_size=24, color=GREY_B).move_to(
            [-6.4, axes.c2p(0, -1)[1], 0])

        # dashed WHITE target square wave, with dashed verticals at the jumps
        target = VGroup()
        for a, b, v in PIECES:
            target.add(DashedLine(axes.c2p(a, v), axes.c2p(b, v),
                                  dash_length=0.12, dashed_ratio=0.5))
        for xj in JUMPS:
            target.add(DashedLine(axes.c2p(xj, -1), axes.c2p(xj, 1),
                                  dash_length=0.12, dashed_ratio=0.5))
        target.set_stroke(WHITE, width=3, opacity=0.6)

        # ---------- curves with matching point structure ----------
        # Each plateau is sampled with both endpoints, so the jump x-values
        # appear twice: S_50 is 0 at both copies, the square wave is -1 / +1,
        # which gives exact vertical segments after the morph.
        xs = np.concatenate([np.linspace(a, b, N_PER_PIECE + 1) for a, b, v in PIECES])
        ys50 = partial_sum(xs, 50)
        ysq = np.concatenate([np.full(N_PER_PIECE + 1, v) for a, b, v in PIECES])

        def polyline(xv, yv):
            m = VMobject()
            m.set_points_as_corners([axes.c2p(x, y) for x, y in zip(xv, yv)])
            m.set_stroke(YELLOW, width=4)
            m.set_fill(opacity=0)
            return m

        curve = polyline(xs, ys50)
        square = polyline(xs, ysq)

        # ---------- text ----------
        formula = MathTex(
            r"f(x) = \frac{4}{\pi}\left(\sin x + \frac{\sin 3x}{3}"
            r" + \frac{\sin 5x}{5} + \cdots\right)",
            font_size=36,
        ).move_to([0, 3.4, 0])
        if formula.get_top()[1] > 3.7:
            formula.shift(DOWN * (formula.get_top()[1] - 3.7))

        def counter(tex):
            return MathTex(tex, font_size=28, color=WHITE).move_to(
                [-6, -2.4, 0], aligned_edge=LEFT)

        def caption(s):
            t = Text(s, font_size=30, color=WHITE)
            if t.width > 12.6:
                t.scale_to_fit_width(12.6)
            return t.move_to([0, -3.3, 0])

        n_50 = counter(r"n = 50")
        n_inf = counter(r"n \to \infty")

        cap0 = caption("Add infinitely many: the climb becomes a true jump")
        cap1 = caption("Every finite sum is smooth, just steeper at the jump")
        cap2 = caption("The corner exists only in the infinite sum")

        # ---------- Beat 1: S_50 becomes the square wave ----------
        self.play(
            FadeIn(VGroup(x_axis, ticks, lab_one, lab_mone, target, curve, n_50)),
            run_time=1,
        )
        self.play(FadeIn(formula), run_time=1)
        self.wait(1)
        self.play(
            Transform(curve, square),
            ReplacementTransform(n_50, n_inf),
            run_time=2,
        )
        self.wait(0.5)
        self.play(FadeIn(cap0), run_time=0.5)
        self.wait(3)

        # ---------- Beat 2: the two closing captions ----------
        self.play(FadeOut(cap0), run_time=0.5)
        self.play(FadeIn(cap1), run_time=0.5)
        self.wait(3.5)
        self.play(FadeOut(cap1), run_time=0.5)
        self.play(FadeIn(cap2), run_time=0.5)
        self.wait(3)

        # ---------- end ----------
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.5)
