from manim import *
import numpy as np

# ---------------- shared frame (style guide) ----------------
AX_CENTER = np.array([0.0, 0.3, 0.0])   # data origin on screen
PLOT_H = 4.0                            # plotting area: y from -1.7 to 2.3
TOP_Y = 3.4
READ_Y = -2.4
CAP_Y = -3.3


def make_axes(x_min, x_max, step):
    ax = Axes(
        x_range=[x_min, x_max, step],
        y_range=[-1.5, 1.5, 0.5],
        x_length=12,
        y_length=4,
        tips=False,
        axis_config={"stroke_width": 2, "tick_size": 0.08},
    )
    ax.shift(AX_CENTER - ax.c2p(0, 0))
    ax.x_axis.set_stroke(GREY_B, width=2)
    return ax


def s_n(n):
    k = 2 * np.arange(1, n + 1) - 1
    return lambda x: float(4 / PI * np.sum(np.sin(k * x) / k))


def sum_curve(ax, n, a, b, samples=2000):
    return ax.plot(s_n(n), x_range=[a, b, (b - a) / samples],
                   use_smoothing=False, color=YELLOW, stroke_width=4)


def wave_curve(ax, k, a, b, samples=2000):
    return ax.plot(lambda x: 4 / PI * np.sin(k * x) / k,
                   x_range=[a, b, (b - a) / samples],
                   use_smoothing=False, color=BLUE, stroke_width=3)


def target_wave(ax, a, b):
    """Dashed square wave f(x) on [a, b] with dashed verticals at the jumps inside."""
    k0 = int(np.ceil(a / PI + 1e-9))
    k1 = int(np.floor(b / PI - 1e-9))
    jumps = [k * PI for k in range(k0, k1 + 1)]
    edges = [a] + jumps + [b]
    g = VGroup()
    for x0, x1 in zip(edges[:-1], edges[1:]):
        v = float(np.sign(np.sin((x0 + x1) / 2)))
        g.add(DashedLine(ax.c2p(x0, v), ax.c2p(x1, v), dash_length=0.12, dashed_ratio=0.55))
    for x in jumps:
        g.add(DashedLine(ax.c2p(x, -1), ax.c2p(x, 1), dash_length=0.12, dashed_ratio=0.55))
    g.set_stroke(WHITE, width=3, opacity=0.6)
    return g


def unit_sizes(ax):
    o = ax.c2p(0, 0)
    return ax.c2p(1, 0)[0] - o[0], ax.c2p(0, 1)[1] - o[1]


def tangent_line(ax, slope, length=3.0):
    xs, ys = unit_sizes(ax)
    d = (length / 2) / np.sqrt(xs ** 2 + (slope * ys) ** 2)
    return Line(ax.c2p(-d, -slope * d), ax.c2p(d, slope * d), color=TEAL, stroke_width=4)


def screen_angle(ax, slope):
    xs, ys = unit_sizes(ax)
    return np.arctan2(slope * ys, xs)


def counter_tex(n):
    m = MathTex(rf"n = {n}", font_size=28, color=WHITE)
    m.move_to(np.array([-6.0, READ_Y, 0]), aligned_edge=LEFT)
    return m


def slope_tex(n):
    m = MathTex(rf"\text{{slope at }} 0 = {4 * n / PI:.3g}", font_size=28, color=TEAL)
    m.move_to(np.array([6.0, READ_Y, 0]), aligned_edge=RIGHT)
    return m


def caption(s):
    t = Text(s, font_size=30, color=WHITE)
    if t.width > 13.0:
        t.scale_to_fit_width(13.0)
    return t.move_to(np.array([0, CAP_Y, 0]))


class Part2(Scene):
    def swap_caption(self, old, text, run_time=0.4):
        new = caption(text)
        if old is not None:
            self.play(FadeOut(old), run_time=run_time)
        self.play(FadeIn(new), run_time=run_time)
        return new

    def construct(self):
        ax_full = make_axes(-2 * PI, 2 * PI, PI)
        ax_zoom = make_axes(-1, 1, 0.5)
        ax_deep = make_axes(-0.1, 0.1, 0.05)

        one = MathTex("1", font_size=24, color=GREY_B).move_to([-6.4, ax_full.c2p(0, 1)[1], 0])
        mone = MathTex("-1", font_size=24, color=GREY_B).move_to([-6.4, ax_full.c2p(0, -1)[1], 0])

        # ---------- Beat 1: redraw the FULL view, zoom into x = 0 ----------
        title = Text("Zoom in on the jump", font_size=40).move_to([0, TOP_Y, 0])
        full_view = VGroup(
            ax_full.x_axis,
            target_wave(ax_full, -2 * PI, 2 * PI),
            sum_curve(ax_full, 50, -2 * PI, 2 * PI, samples=4000),
        )
        self.play(FadeIn(full_view), FadeIn(one), FadeIn(mone), FadeIn(title), run_time=1)
        self.wait(0.5)

        x_l, x_r = ax_full.c2p(-1, 0)[0], ax_full.c2p(1, 0)[0]
        rect = Rectangle(width=x_r - x_l, height=PLOT_H, color=GREY_A, stroke_width=2).move_to(AX_CENTER)
        self.play(Create(rect), run_time=1)

        # ZOOM view.  '-0.5' sits above the axis: below it, the k = 5 wave
        # (beat 2) would run through the label; above it nothing is ever drawn.
        zoom_labels = VGroup(
            MathTex("-0.5", font_size=24, color=GREY_B).next_to(ax_zoom.c2p(-0.5, 0), UP, buff=0.2),
            MathTex("0.5", font_size=24, color=GREY_B).next_to(ax_zoom.c2p(0.5, 0), DOWN, buff=0.2),
        )
        zoom_static = VGroup(ax_zoom.x_axis, zoom_labels, target_wave(ax_zoom, -1, 1))
        self.play(
            rect.animate.stretch_to_fit_width(12),
            FadeOut(full_view),
            FadeIn(zoom_static),
            run_time=2,
        )
        self.play(FadeOut(rect), run_time=0.5)
        cap = caption("Look closely at the jump at x = 0")
        self.play(FadeIn(cap), run_time=0.5)
        self.wait(2.5)
        self.play(FadeOut(title), run_time=0.5)

        # ---------- Beat 2: three waves, one slope ----------
        ks = (1, 3, 5)
        waves = [wave_curve(ax_zoom, k, -1, 1) for k in ks]
        k_labels = []
        for k in ks:
            y_end = 4 / PI * np.sin(k * 1.0) / k          # 1.071, 0.060, -0.244
            lab = MathTex(rf"k = {k}", font_size=24, color=BLUE)
            lab.next_to(ax_zoom.c2p(1, y_end), RIGHT, buff=0.1)
            k_labels.append(lab)
        gap = k_labels[1].get_bottom()[1] - k_labels[2].get_top()[1]
        if gap < 0.2:
            k_labels[1].shift(UP * (0.2 - gap) / 2)
            k_labels[2].shift(DOWN * (0.2 - gap) / 2)

        self.play(Create(waves[0]), FadeOut(cap), run_time=1)
        self.play(FadeIn(k_labels[0]), run_time=0.3)
        for i in (1, 2):
            self.play(Create(waves[i]), run_time=1)
            self.play(FadeIn(k_labels[i]), run_time=0.3)
        cap = caption("k times as fast, 1/k as tall: same slope at 0")
        self.play(FadeIn(cap), run_time=0.5)
        self.wait(1.5)
        short = Line(ax_zoom.c2p(-0.35, -0.35 * 4 / PI), ax_zoom.c2p(0.35, 0.35 * 4 / PI),
                     color=TEAL, stroke_width=4)
        self.play(Create(short), run_time=1)
        self.wait(1.5)
        cap = self.swap_caption(cap, "Every wave adds the same slope at 0: 4/π ≈ 1.27")
        self.wait(3)

        # ---------- Beat 3: n waves, slope 4n/pi ----------
        self.play(FadeOut(VGroup(*waves, *k_labels, short)), FadeOut(cap), run_time=0.7)
        curve = sum_curve(ax_zoom, 1, -1, 1)
        self.play(Create(curve), run_time=1.2)
        tan = tangent_line(ax_zoom, 4 / PI)
        formula = MathTex(r"\text{slope at } 0 = \frac{4}{\pi} \times n", font_size=36).move_to([0, TOP_Y, 0])
        counter = counter_tex(1)
        readout = slope_tex(1)
        self.play(Create(tan), FadeIn(formula), FadeIn(counter), FadeIn(readout), run_time=1)
        self.wait(1)
        cap = caption("n waves: slope n × 4/π, growing without limit")
        self.play(FadeIn(cap), run_time=0.5)
        self.wait(0.5)
        origin = ax_zoom.c2p(0, 0)
        prev = 1
        for n in (2, 3, 5, 10, 50):
            dang = screen_angle(ax_zoom, 4 * n / PI) - screen_angle(ax_zoom, 4 * prev / PI)
            self.play(
                Transform(curve, sum_curve(ax_zoom, n, -1, 1)),
                Rotate(tan, angle=dang, about_point=origin),
                Transform(counter, counter_tex(n)),
                Transform(readout, slope_tex(n)),
                run_time=1.2,
            )
            self.wait(0.4)
            prev = n
        self.wait(0.6)

        # ---------- Beat 4: DEEP ZOOM, S_50 is a smooth climb ----------
        x_l2, x_r2 = ax_zoom.c2p(-0.1, 0)[0], ax_zoom.c2p(0.1, 0)[0]
        rect2 = Rectangle(width=x_r2 - x_l2, height=PLOT_H, color=GREY_A, stroke_width=2).move_to(AX_CENTER)
        self.play(Create(rect2), FadeOut(cap), run_time=1)
        self.wait(0.3)
        deep_labels = VGroup(
            MathTex("-0.05", font_size=24, color=GREY_B).next_to(ax_deep.c2p(-0.05, 0), DOWN, buff=0.2),
            MathTex("0.05", font_size=24, color=GREY_B).next_to(ax_deep.c2p(0.05, 0), DOWN, buff=0.2),
        )
        deep_view = VGroup(
            ax_deep.x_axis,
            deep_labels,
            target_wave(ax_deep, -0.1, 0.1),
            sum_curve(ax_deep, 50, -0.1, 0.1),
            tangent_line(ax_deep, 4 * 50 / PI),   # about 55 degrees on screen
        )
        self.play(
            rect2.animate.stretch_to_fit_width(12),
            FadeOut(VGroup(zoom_static, curve, tan)),
            FadeIn(deep_view),
            run_time=2,
        )
        self.play(FadeOut(rect2), run_time=0.5)
        cap = caption("Up close, even 50 waves make a smooth climb")
        self.play(FadeIn(cap), run_time=0.5)
        self.wait(2.7)
        cap = self.swap_caption(cap, "No finite sum has a corner, only a steeper climb")
        self.wait(4)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.5)
