from manim import *
import numpy as np

# ---------------- running example ----------------
Z = np.array([2.0, 1.0, 0.5, -0.5])          # scores (logits) for mat, sofa, floor, moon
WORDS = ["mat", "sofa", "floor", "moon"]
COLS = [BLUE, GREEN, YELLOW, PURPLE]
XS = [-4.8, -3.2, -1.6, 0.0]

# ---------------- standard chart layout ----------------
BASE_Y = -1.4
NAME_Y = -1.8
SCORE_Y = -2.3
BAR_W = 1.0
H_SCALE = 3.6
LABEL_BUFF = 0.25

TITLE_Y = 3.4
CAPTION_Y = -3.3

# ---------------- right panel ----------------
PANEL_X = 3.8
FORMULA_POS = np.array([3.8, 1.9, 0.0])
READOUT_POS = np.array([3.8, 0.3, 0.0])

SL_Y = -1.0
SL_X0, SL_X1 = 1.8, 5.8
SL_LABEL_Y = -1.4


def softmax_T(T):
    a = Z / T
    a = a - a.max()
    e = np.exp(a)
    return e / e.sum()


def slider_x(logT):
    # x = 3.8 + 2 log10(T)
    return PANEL_X + 2.0 * logT


def make_bar(i, p):
    h = H_SCALE * p
    bar = Rectangle(
        width=BAR_W,
        height=max(h, 0.01),
        stroke_color=COLS[i],
        stroke_width=2,
        fill_color=COLS[i],
        fill_opacity=0.8,
    )
    bar.move_to([XS[i], BASE_Y, 0], aligned_edge=DOWN)
    return bar


def make_value_label(i, p):
    lab = DecimalNumber(p, num_decimal_places=2, font_size=26, color=WHITE)
    lab.move_to([XS[i], BASE_Y + H_SCALE * p + LABEL_BUFF, 0], aligned_edge=DOWN)
    return lab


def make_score(i, T):
    s = DecimalNumber(Z[i] / T, num_decimal_places=2, font_size=26, color=WHITE)
    s.move_to([XS[i], SCORE_Y, 0])
    return s


def make_caption(text, t2c=None):
    c = Text(text, font_size=30, color=WHITE, t2c=t2c or {})
    if c.width > 13.0:
        c.scale_to_fit_width(13.0)
    c.move_to([0, CAPTION_Y, 0])
    return c


def temperature_formula():
    """p_i = e^{z_i/T} / sum_j e^{z_j/T}, with both T glyphs RED."""
    f = MathTex(r"p_i = \frac{e^{z_i/T}}{\sum_j e^{z_j/T}}", font_size=36, color=WHITE)
    # find the two superscript T glyphs by comparing shapes with a reference T
    ref = MathTex(r"e^{z_i/T}", font_size=36)[0][-1]
    rp = ref.points - ref.get_center()
    tol = 0.02 * max(ref.height, 1e-3)
    idx = []
    for k, g in enumerate(f[0]):
        gp = g.points
        if len(gp) == 0 or len(gp) != len(rp):
            continue
        if np.allclose(gp - g.get_center(), rp, atol=tol):
            idx.append(k)
    if len(idx) != 2:
        idx = [7, 15]
    for k in idx:
        f[0][k].set_color(RED)
    f.move_to(FORMULA_POS)
    return f


class Part3(Scene):
    def construct(self):
        lt = ValueTracker(np.log10(2.0))   # log10(T)

        def T_now():
            return 10 ** lt.get_value()

        # ---------------- title ----------------
        title = Text("Turning the temperature dial", font_size=40, color=WHITE)
        title.move_to([0, TITLE_Y, 0])

        # ---------------- chart (as scene 2 left it, T = 2) ----------------
        baseline = Line([-5.6, BASE_Y, 0], [0.8, BASE_Y, 0], color=GREY_B, stroke_width=4)
        p0 = softmax_T(T_now())

        bars = VGroup(*[make_bar(i, p0[i]) for i in range(4)])
        for i, b in enumerate(bars):
            b.add_updater(lambda m, i=i: m.become(make_bar(i, softmax_T(T_now())[i])))

        vlabels = VGroup(*[make_value_label(i, p0[i]) for i in range(4)])
        for i, v in enumerate(vlabels):
            v.add_updater(lambda m, i=i: m.become(make_value_label(i, softmax_T(T_now())[i])))

        names = VGroup(*[
            Text(w, font_size=26, color=c).move_to([x, NAME_Y, 0])
            for w, c, x in zip(WORDS, COLS, XS)
        ])

        scores = VGroup(*[make_score(i, T_now()) for i in range(4)])
        for i, s in enumerate(scores):
            s.add_updater(lambda m, i=i: m.become(make_score(i, T_now())))

        row_label = MathTex(r"z_i/", r"T", font_size=26, color=WHITE)
        row_label[1].set_color(RED)
        row_label.move_to([-6.3, SCORE_Y, 0])

        chart = VGroup(baseline, bars, vlabels, names, scores, row_label)

        # ---------------- right panel ----------------
        formula = temperature_formula()

        T_eq = MathTex(r"T =", font_size=48, color=RED)
        T_num = DecimalNumber(T_now(), num_decimal_places=2, font_size=48, color=RED)
        T_num.next_to(T_eq, RIGHT, buff=0.2)
        readout = VGroup(T_eq, T_num).move_to(READOUT_POS)
        num_anchor = T_num.get_left().copy()

        def upd_T(m):
            new = DecimalNumber(T_now(), num_decimal_places=2, font_size=48, color=RED)
            new.move_to(num_anchor, aligned_edge=LEFT)
            m.become(new)

        T_num.add_updater(upd_T)

        # ---------------- slider ----------------
        track = Line([SL_X0, SL_Y, 0], [SL_X1, SL_Y, 0], color=GREY_B, stroke_width=4)
        tick_xs = [1.8, 3.8, 5.8]
        ticks = VGroup(*[
            Line([x, SL_Y - 0.12, 0], [x, SL_Y + 0.12, 0], color=GREY_B, stroke_width=3)
            for x in tick_xs
        ])
        tick_labels = VGroup(*[
            MathTex(s, font_size=24, color=WHITE).move_to([x, SL_LABEL_Y, 0])
            for s, x in zip(["0.1", "1", "10"], tick_xs)
        ])
        dot = Dot(point=[slider_x(lt.get_value()), SL_Y, 0], radius=0.11, color=RED)
        dot.add_updater(lambda d: d.move_to([slider_x(lt.get_value()), SL_Y, 0]))

        # ================= Beat 1: redraw, then T falls to 0.1 =================
        self.play(FadeIn(title), FadeIn(chart), FadeIn(formula), FadeIn(readout), run_time=1.2)
        self.wait(0.5)
        self.play(Create(track), Create(ticks), FadeIn(tick_labels), run_time=1.0)
        self.play(FadeIn(dot, scale=0.5), run_time=0.5)
        self.wait(0.5)

        self.play(lt.animate.set_value(-1.0), run_time=5, rate_func=linear)
        self.wait(0.5)

        box = SurroundingRectangle(bars[0], buff=0.1, color=TEAL)
        self.play(Create(box), run_time=0.75)

        cap1 = make_caption("Near T = 0, the model always picks the top word.", {" T ": RED})
        self.play(FadeIn(cap1), run_time=0.5)
        self.wait(3.0)

        # ================= Beat 2: T rises to 10 =================
        self.play(FadeOut(box), FadeOut(cap1), run_time=0.5)
        self.play(lt.animate.set_value(1.0), run_time=6, rate_func=linear)
        self.wait(0.5)

        quarter_y = BASE_Y + H_SCALE * 0.25   # p = 0.25 -> y = -0.5
        dashed = DashedLine([-5.6, quarter_y, 0], [0.8, quarter_y, 0],
                            color=GREY_B, stroke_width=3, dash_length=0.15)
        q_label = MathTex(r"0.25", font_size=24, color=GREY_B).move_to([-6.2, quarter_y, 0])
        self.play(Create(dashed), FadeIn(q_label), run_time=1.0)
        self.wait(0.5)

        cap2 = make_caption("Very large T: all four words head toward 0.25 each.", {" T": RED})
        self.play(FadeIn(cap2), run_time=0.5)
        self.wait(3.5)

        # ================= Beat 3: back to T = 1 =================
        self.play(FadeOut(dashed), FadeOut(q_label), FadeOut(cap2), run_time=0.5)
        self.play(lt.animate.set_value(0.0), run_time=3, rate_func=linear)
        self.wait(0.3)

        cap3 = make_caption("The order never changes. T only sets how peaked it is.", {" T ": RED})
        self.play(FadeIn(cap3), run_time=0.5)
        self.wait(4.0)

        everything = VGroup(title, chart, formula, readout, track, ticks, tick_labels, dot, cap3)
        self.play(FadeOut(everything), run_time=0.5)
