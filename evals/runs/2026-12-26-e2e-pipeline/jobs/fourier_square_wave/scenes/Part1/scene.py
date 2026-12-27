from manim import *
import numpy as np

# ---------------------------------------------------------------------------
# Shared frame and style (storyboard style guide)
# ---------------------------------------------------------------------------
X_MIN, X_MAX = -2 * PI, 2 * PI          # FULL view
AXES_CENTER = np.array([0.0, 0.3, 0.0])  # data (0, 0) sits here
TOP_Y = 3.4                              # top line: title or formula
TOP_LIMIT = 3.65                         # keep top-line items inside the frame margin
CAPTION_Y = -3.3
READOUT_Y = -2.4
COUNTER_X = -6.0
HEIGHT_LABEL_X = -6.4
C = 4 / np.pi                            # 4/pi ~ 1.273
N_SAMPLES = 4000                         # samples per S_n curve (FULL view)
N_SAMPLES_WAVE = 2000                    # samples per single added wave
SWAP_SHIFT = UP * 0.2                    # small upward drift for cross-fades

S1_TEX = r"S_1(x) = \frac{4}{\pi}\sin x"
S2_TEX = r"S_2(x) = \frac{4}{\pi}\left(\sin x + \frac{\sin 3x}{3}\right)"
S3_TEX = (r"S_3(x) = \frac{4}{\pi}\left(\sin x + \frac{\sin 3x}{3}"
          r" + \frac{\sin 5x}{5}\right)")
S4_TEX = (r"S_4(x) = \frac{4}{\pi}\left(\sin x + \frac{\sin 3x}{3}"
          r" + \frac{\sin 5x}{5} + \frac{\sin 7x}{7}\right)")
SN_TEX = r"S_n(x) = \frac{4}{\pi}\sum_{j=1}^{n}\frac{\sin\big((2j-1)x\big)}{2j-1}"


def wave(k):
    """The added wave of odd frequency k: (4/pi) sin(kx) / k."""
    return lambda x: C * np.sin(k * x) / k


def partial_sum(n):
    """S_n(x) = (4/pi) * sum_{j=1}^{n} sin((2j-1)x) / (2j-1)."""
    ks = np.arange(1, 2 * n, 2, dtype=float)
    return lambda x: float(C * np.sum(np.sin(ks * x) / ks))


def square(x):
    """Target f(x): +1 on (0, pi), -1 on (-pi, 0), period 2 pi."""
    return float(np.sign(np.sin(x)))


class Part1(Scene):
    # ----------------------------------------------------------------- helpers
    def make_axes(self):
        axes = Axes(
            x_range=[X_MIN, X_MAX, PI],
            y_range=[-1.5, 1.5, 0.5],
            x_length=12,
            y_length=4,
            tips=False,
            axis_config={"color": GREY_B, "stroke_width": 2, "tick_size": 0.07},
            x_axis_config={"exclude_origin_tick": True},
        )
        axes.shift(AXES_CENTER - axes.c2p(0, 0))
        return axes

    def make_target(self, x_lo, x_hi):
        """Dashed square wave, drawn left to right, with dashed verticals at the
        jumps strictly inside the view."""
        axes = self.axes
        jumps = [k * PI for k in range(-4, 5) if x_lo + 1e-9 < k * PI < x_hi - 1e-9]
        edges = [x_lo] + jumps + [x_hi]
        vals = [square(0.5 * (a + b)) for a, b in zip(edges[:-1], edges[1:])]
        parts = VGroup()
        for i, (a, b) in enumerate(zip(edges[:-1], edges[1:])):
            parts.add(DashedLine(axes.c2p(a, vals[i]), axes.c2p(b, vals[i]),
                                 dash_length=0.1))
            if i + 1 < len(vals):
                parts.add(DashedLine(axes.c2p(b, vals[i]), axes.c2p(b, vals[i + 1]),
                                     dash_length=0.1))
        parts.set_stroke(WHITE, width=3, opacity=0.6)
        return parts

    def curve(self, func, color, width, samples=N_SAMPLES):
        step = (X_MAX - X_MIN) / samples
        return self.axes.plot(func, x_range=[X_MIN, X_MAX, step],
                              use_smoothing=False, color=color,
                              stroke_width=width)

    def make_caption(self, s):
        t = Text(s, font_size=30, color=WHITE)
        if t.width > 13:
            t.scale_to_fit_width(13)
        return t.move_to([0, CAPTION_Y, 0])

    def swap_caption(self, old, s):
        new = self.make_caption(s)
        if old is not None:
            self.play(FadeOut(old), run_time=0.4)
        self.play(FadeIn(new), run_time=0.5)
        return new

    def make_formula(self, tex):
        m = MathTex(tex, font_size=36, color=WHITE)
        if m.width > 13:
            m.scale_to_fit_width(13)
        m.move_to([0, TOP_Y, 0])
        over = m.get_top()[1] - TOP_LIMIT
        if over > 0:
            m.shift(DOWN * over)
        return m

    def make_counter(self, n):
        """Returns ('n =' part, number part) of 'n = <n>', left-aligned at x = -6.
        The 'n =' part is the same for every n, so it stays fixed on screen and
        only the number is swapped."""
        m = MathTex("n =", str(n), font_size=28, color=WHITE)
        m.move_to([COUNTER_X, READOUT_Y, 0], aligned_edge=LEFT)
        return m[0], m[1]

    def number_swap(self, old_num, n, run_time=0.6):
        """Cross-fade the counter's number to n; returns (new number, animations)."""
        _, new_num = self.make_counter(n)
        anims = [FadeOut(old_num, shift=SWAP_SHIFT, run_time=run_time),
                 FadeIn(new_num, shift=SWAP_SHIFT, run_time=run_time)]
        return new_num, anims

    # --------------------------------------------------------------- the scene
    def construct(self):
        self.axes = axes = self.make_axes()
        x_axis = axes.x_axis  # the y-axis is never shown: the jump sits on it

        lab_p1 = MathTex("1", font_size=24, color=GREY_B)
        lab_p1.move_to([HEIGHT_LABEL_X, axes.c2p(0, 1)[1], 0])
        lab_m1 = MathTex("-1", font_size=24, color=GREY_B)
        lab_m1.move_to([HEIGHT_LABEL_X, axes.c2p(0, -1)[1], 0])

        # ---- Beat 1: title, frame, target square wave (about 9 s)
        title = Text("Can smooth waves make a sharp corner?", font_size=40, color=WHITE)
        title.move_to([0, TOP_Y, 0])
        self.play(FadeIn(title), run_time=1)
        self.wait(1)
        self.play(FadeIn(x_axis), FadeIn(lab_p1), FadeIn(lab_m1), run_time=1)

        target = self.make_target(X_MIN, X_MAX)
        self.play(Create(target), run_time=2, rate_func=linear)

        f_lab = MathTex("f(x)", font_size=26, color=WHITE)
        f_lab.move_to([6.5, axes.c2p(0, -1)[1], 0])
        self.play(FadeIn(f_lab), run_time=0.5)

        cap = self.swap_caption(None, "Target: a square wave, flipping between 1 and −1")
        self.wait(3)

        # ---- Beat 2: one sine wave, S_1 (about 8 s)
        self.play(FadeOut(title), FadeOut(f_lab), run_time=0.6)
        formula = self.make_formula(S1_TEX)
        self.play(FadeIn(formula), run_time=0.8)

        s_curve = self.curve(wave(1), BLUE, 3)  # becomes the running sum S_1
        self.play(Create(s_curve), run_time=2, rate_func=linear)
        self.wait(0.5)
        n_eq, n_num = self.make_counter(1)
        self.play(s_curve.animate.set_stroke(YELLOW, width=4),
                  FadeIn(n_eq), FadeIn(n_num), run_time=0.8)
        cap = self.swap_caption(cap, "One sine wave: smooth, but a poor fit")
        self.wait(2.5)

        # ---- Beat 3: add the 3x wave, morph to S_2 (about 13 s)
        blue = self.curve(wave(3), BLUE, 3, samples=N_SAMPLES_WAVE)
        self.play(Create(blue), run_time=1.5, rate_func=linear)
        cap = self.swap_caption(cap, "Add a wave 3 times as fast, 1/3 as tall")
        self.wait(2.5)

        x_mid = PI / 2
        arrow = Arrow(axes.c2p(x_mid, partial_sum(1)(x_mid)),   # 1.273
                      axes.c2p(x_mid, partial_sum(2)(x_mid)),   # 0.849
                      buff=0, color=RED, stroke_width=4,
                      max_tip_length_to_length_ratio=0.4)
        # the old formula leaves before the new one arrives (no glyph morph)
        self.play(GrowArrow(arrow), FadeOut(formula, shift=SWAP_SHIFT), run_time=0.6)
        formula = self.make_formula(S2_TEX)
        n_num, num_anims = self.number_swap(n_num, 2)
        self.play(Transform(s_curve, self.curve(partial_sum(2), YELLOW, 4), run_time=2),
                  FadeOut(blue, run_time=2),
                  FadeIn(formula, shift=SWAP_SHIFT, run_time=0.8),
                  *num_anims)
        self.play(FadeOut(arrow), run_time=0.5)
        self.wait(0.4)
        cap = self.swap_caption(cap, "It trims the hump and steepens the climb")
        self.wait(3)

        # ---- Beat 4: add the 5x and 7x waves (about 10 s)
        cap = self.swap_caption(cap, "Keep going: 5 times as fast, 1/5 as tall; then 7")
        self.wait(1)
        for n, k, tex in [(3, 5, S3_TEX), (4, 7, S4_TEX)]:
            blue = self.curve(wave(k), BLUE, 3, samples=N_SAMPLES_WAVE)
            self.play(Create(blue), run_time=1, rate_func=linear)
            self.play(FadeOut(formula, shift=SWAP_SHIFT), run_time=0.5)
            formula = self.make_formula(tex)
            n_num, num_anims = self.number_swap(n_num, n)
            self.play(Transform(s_curve, self.curve(partial_sum(n), YELLOW, 4),
                                run_time=1.5),
                      FadeOut(blue, run_time=1.5),
                      FadeIn(formula, shift=SWAP_SHIFT, run_time=0.8),
                      *num_anims)
            self.wait(0.5)
        self.wait(1)

        # ---- Beat 5: general S_n, many waves (about 10 s)
        # the beat-4 caption leaves with the S_4 formula; the caption row stays
        # empty while n steps up
        self.play(FadeOut(formula, shift=SWAP_SHIFT), FadeOut(cap), run_time=0.5)
        cap = None
        formula = self.make_formula(SN_TEX)
        self.play(FadeIn(formula, shift=SWAP_SHIFT), run_time=0.7)
        for n in [6, 10, 25, 50]:
            n_num, num_anims = self.number_swap(n_num, n)
            self.play(Transform(s_curve, self.curve(partial_sum(n), YELLOW, 4),
                                run_time=1.5),
                      *num_anims)
        cap = self.swap_caption(cap, "With 50 waves, the sum hugs the square wave")
        # hand-off: hold the FULL-view picture that scene 2 redraws
        self.wait(3)
