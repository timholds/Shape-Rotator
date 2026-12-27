from manim import *
import numpy as np

# ---- shared constants (style guide) ----
WORDS = ["mat", "sofa", "floor", "moon"]
COLS = [BLUE, GREEN, YELLOW, PURPLE]
Z = np.array([2.0, 1.0, 0.5, -0.5])
BAR_X = [-4.8, -3.2, -1.6, 0.0]
BASE_Y = -1.4
NAME_Y = -1.8
SCORE_Y = -2.3
CAP_Y = -3.3
H_SCALE = 3.6

# sampling strip
STRIP_X0 = 1.6
STRIP_LEN = 5.0
STRIP_Y = 0.0
STRIP_H = 0.4
TRI_START_TIP_Y = 1.0
DRAWS = [0.37, 0.71, 0.12]


def softmax(z, T=1.0):
    e = np.exp(z / T)
    return e / e.sum()


def make_caption(s):
    c = Text(s, font_size=30)
    if c.width > 13.0:
        c.scale_to_fit_width(13.0)
    c.move_to([0, CAP_Y, 0])
    return c


def place_tip(m, x, tip_y):
    """Shift a downward triangle so its tip sits at (x, tip_y)."""
    b = m.get_bottom()
    m.shift(np.array([x - b[0], tip_y - b[1], 0.0]))
    return m


class Part1(Scene):
    def construct(self):
        E = np.exp(Z)
        S = E.sum()
        P = E / S

        # ================= Beat 1: scores =================
        sentence = Text("The cat sat on the", font_size=40)
        blank = Line(ORIGIN, RIGHT * 1.6, color=WHITE, stroke_width=3)
        blank.next_to(sentence, RIGHT, buff=0.25)
        blank.set_y(sentence.get_bottom()[1] - 0.1)
        head = VGroup(sentence, blank).move_to([0, 3.4, 0])

        self.play(Write(sentence), run_time=1.5)
        self.play(Create(blank), run_time=0.5)

        baseline = Line([-5.6, BASE_Y, 0], [0.8, BASE_Y, 0], color=GREY_B, stroke_width=3)
        self.play(Create(baseline), run_time=1.0)

        names = VGroup(*[Text(w, font_size=26, color=c) for w, c in zip(WORDS, COLS)])
        tallest = max(n.height for n in names)
        name_bottom = NAME_Y - tallest / 2
        for n, x in zip(names, BAR_X):
            n.move_to([x, NAME_Y, 0])
            n.shift(UP * (name_bottom - n.get_bottom()[1]))
        self.play(LaggedStart(*[FadeIn(n) for n in names], lag_ratio=0.25), run_time=1.2)

        scores = VGroup(*[
            MathTex(f"{z:.1f}", font_size=26).move_to([x, SCORE_Y, 0])
            for z, x in zip(Z, BAR_X)
        ])
        row_label = MathTex("z_i", font_size=26).move_to([-6.3, SCORE_Y, 0])
        self.play(FadeIn(row_label), FadeIn(scores), run_time=1.0)
        self.wait(0.5)

        cap1 = make_caption("A toy model scores four candidate next words.")
        self.play(FadeIn(cap1), run_time=0.5)
        self.wait(3.5)

        # ================= Beat 2: softmax =================
        formula = MathTex(r"p_i = \frac{e^{z_i}}{\sum_j e^{z_j}}", font_size=36)
        formula.move_to([3.8, 1.9, 0])
        self.play(Write(formula), run_time=1.5)
        self.wait(1.0)

        fs = 28
        num = MathTex(f"e^{{{Z[0]:.1f}}}", font_size=fs, color=COLS[0])
        den_parts = []
        for i, z in enumerate(Z):
            if i > 0:
                den_parts.append("+")
            den_parts.append(f"e^{{{z:.1f}}}")
        den = MathTex(*den_parts, font_size=fs)
        for i, c in enumerate(COLS):
            den[2 * i].set_color(c)
        rule = Line(ORIGIN, RIGHT * (den.width + 0.1), color=WHITE, stroke_width=2)
        frac = VGroup(num, rule, den).arrange(DOWN, buff=0.1)
        lhs = MathTex(r"p_{\text{mat}}", "=", font_size=fs)
        lhs[0].set_color(COLS[0])
        lhs.next_to(frac, LEFT, buff=0.15)
        lhs.shift(UP * (rule.get_center()[1] - lhs[1].get_center()[1]))
        line1 = VGroup(lhs, frac)
        if line1.width > 5.0:
            line1.scale_to_fit_width(5.0)
        line1.move_to([4.0, 0.5, 0])

        line2 = MathTex(
            r"= \frac{" + f"{E[0]:.2f}" + "}{" + f"{S:.2f}" + r"} \approx " + f"{P[0]:.2f}",
            font_size=fs,
        )
        line2.move_to([4.0, -0.6, 0])

        self.play(Write(line1), run_time=2.0)
        self.wait(0.5)
        self.play(Write(line2), run_time=1.5)
        self.wait(1.0)

        bars = VGroup()
        for p, x, c in zip(P, BAR_X, COLS):
            h = H_SCALE * p
            b = Rectangle(width=1.0, height=h, fill_color=c, fill_opacity=0.8,
                          stroke_color=c, stroke_width=2)
            b.move_to([x, BASE_Y + h / 2, 0])
            bars.add(b)
        self.play(*[GrowFromEdge(b, DOWN) for b in bars], run_time=2.0)

        labels = VGroup(*[
            DecimalNumber(p, num_decimal_places=2, font_size=26).next_to(b, UP, buff=0.25)
            for p, b in zip(P, bars)
        ])
        self.play(FadeIn(labels), run_time=0.7)

        self.play(FadeOut(cap1), run_time=0.5)
        cap2 = make_caption("Softmax turns scores into probabilities that add up to 1.")
        self.play(FadeIn(cap2), run_time=0.5)
        self.wait(3.5)

        # ================= Beat 3: sampling =================
        self.play(FadeOut(line1), FadeOut(line2), FadeOut(cap2), run_time=0.7)
        cap3 = make_caption("Sampling: drop a random point; the word it hits comes next.")
        self.play(FadeIn(cap3), run_time=0.5)

        p_shown = np.round(P, 2)
        cum = np.cumsum(p_shown)
        segs = VGroup()
        left = STRIP_X0
        for p, c in zip(p_shown, COLS):
            w = STRIP_LEN * p
            s = Rectangle(width=w, height=STRIP_H, fill_color=c, fill_opacity=0.9, stroke_width=0)
            s.move_to([left + w / 2, STRIP_Y, 0])
            segs.add(s)
            left += w
        tick0 = MathTex("0", font_size=24).move_to([STRIP_X0, -0.45, 0])
        tick1 = MathTex("1", font_size=24).move_to([STRIP_X0 + STRIP_LEN, -0.45, 0])
        self.play(FadeIn(segs), run_time=1.0)
        self.play(FadeIn(tick0), FadeIn(tick1), run_time=0.5)
        self.wait(1.2)

        strip_top = STRIP_Y + STRIP_H / 2
        drop = TRI_START_TIP_Y - strip_top
        tri = Triangle(fill_color=WHITE, fill_opacity=1, stroke_width=0).rotate(PI).scale(0.15)

        word_on_blank = None
        for k, u in enumerate(DRAWS):
            x = STRIP_X0 + STRIP_LEN * u
            idx = int(np.searchsorted(cum, u, side="right"))
            if k == 0:
                place_tip(tri, x, TRI_START_TIP_Y)
                self.play(FadeIn(tri), run_time=0.4)
            else:
                self.play(tri.animate.shift(UP * drop), run_time=0.35)
                self.play(tri.animate.shift(RIGHT * (x - tri.get_bottom()[0])), run_time=0.45)
            self.play(tri.animate.shift(DOWN * drop), run_time=0.45)
            self.play(Indicate(segs[idx], color=WHITE, scale_factor=1.1), run_time=0.7)

            wd = Text(WORDS[idx], font_size=40, color=COLS[idx])
            wd.move_to([blank.get_center()[0], sentence.get_center()[1], 0])
            wd.align_to(sentence, DOWN)
            if word_on_blank is None:
                self.play(FadeIn(wd), run_time=0.5)
            else:
                self.play(ReplacementTransform(word_on_blank, wd), run_time=0.5)
            word_on_blank = wd
            self.wait(0.5)

        self.play(FadeOut(tri, shift=UP * 0.3), run_time=0.5)
        self.wait(1.0)
        self.play(FadeOut(cap3), run_time=0.5)
        self.wait(0.3)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.5)
