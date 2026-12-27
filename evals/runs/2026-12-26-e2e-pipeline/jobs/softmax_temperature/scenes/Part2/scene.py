from manim import *
import numpy as np

# ---------------------------------------------------------------- constants
Z = np.array([2.0, 1.0, 0.5, -0.5])          # scores: mat, sofa, floor, moon
XS = [-4.8, -3.2, -1.6, 0.0]                  # bar centres
COLS = [BLUE, GREEN, YELLOW, PURPLE]
WORDS = ["mat", "sofa", "floor", "moon"]
BASE_Y = -1.4
H_SCALE = 3.6
NAME_Y = -1.8
SCORE_Y = -2.3
LABEL_X = -6.3
CAP_Y = -3.3
TITLE_Y = 3.4
FORMULA_POS = np.array([3.8, 1.9, 0.0])
READOUT_POS = np.array([3.8, 0.3, 0.0])


def softmax_T(T):
    a = Z / T
    a = a - a.max()
    e = np.exp(a)
    return e / e.sum()


def fmt_score(v):
    # 2.0, 0.5, 0.25, -0.25 ... (at least one decimal, at most two)
    s = f"{v:.2f}"
    if s.endswith("0"):
        s = s[:-1]
    return s


def same_size(a, b, tol=0.03):
    return (abs(a.width - b.width) <= tol * b.width + 0.004
            and abs(a.height - b.height) <= tol * b.height + 0.004)


def caption(s):
    c = Text(s, font_size=30, t2c={"T": RED})
    if c.width > 13.0:
        c.scale_to_fit_width(13.0)
    c.move_to([0, CAP_Y, 0])
    return c


class Part2(Scene):
    def construct(self):
        T = ValueTracker(1.0)

        # ------------------------------------------------------------ title
        title = Text("Temperature T: divide every score by T",
                     font_size=40, t2c={"T": RED})
        assert same_size(title[0], title[-1]), "title glyph 0 is not a T"
        title[0].set_color(WHITE)          # the T of "Temperature" stays white
        title.move_to([0, TITLE_Y, 0])

        # ------------------------------------------------------------ chart
        baseline = Line([-5.6, BASE_Y, 0], [0.8, BASE_Y, 0],
                        color=GREY_B, stroke_width=3)
        p0 = softmax_T(1.0)
        bars = VGroup()
        for i in range(4):
            h = H_SCALE * p0[i]
            bar = Rectangle(width=1.0, height=h, fill_color=COLS[i],
                            fill_opacity=0.8, stroke_width=0)
            bar.move_to([XS[i], BASE_Y + h / 2, 0])
            bars.add(bar)

        vals = VGroup()
        for i in range(4):
            d = DecimalNumber(p0[i], num_decimal_places=2, font_size=26,
                              color=WHITE)
            d.move_to([XS[i], BASE_Y + H_SCALE * p0[i] + 0.25, 0],
                      aligned_edge=DOWN)
            vals.add(d)

        names = VGroup(*[Text(w, font_size=26, color=c)
                         for w, c in zip(WORDS, COLS)])
        hmax = max(n.height for n in names)
        for n, x in zip(names, XS):
            # none of the names has a descender: bottoms = common baseline
            n.move_to([x, NAME_Y - hmax / 2, 0], aligned_edge=DOWN)

        def make_scores(T_val):
            g = VGroup()
            for i in range(4):
                m = MathTex(fmt_score(Z[i] / T_val), font_size=26)
                m.move_to([XS[i], SCORE_Y, 0])
                g.add(m)
            return g

        scores = make_scores(1.0)
        score_bottom = scores[0].get_bottom()[1]

        def make_row_label(with_T):
            if with_T:
                m = MathTex("z_i", "/", "T", font_size=26)
                m[2].set_color(RED)
            else:
                m = MathTex("z_i", font_size=26)
            m.set_x(LABEL_X)
            # sit the z on the same baseline as the score digits
            m.shift(UP * (score_bottom - m[0][0].get_bottom()[1]))
            return m

        lab_old = make_row_label(False)
        lab_new = make_row_label(True)

        chart = VGroup(baseline, bars, vals, names, scores, lab_old)

        # ---------------------------------------------------------- formula
        f_old = MathTex(r"p_i = \frac{e^{z_i}}{\sum_j e^{z_j}}",
                        font_size=36).move_to(FORMULA_POS)
        f_new = MathTex(r"p_i = \frac{e^{z_i/T}}{\sum_j e^{z_j/T}}",
                        font_size=36).move_to(FORMULA_POS)
        ref = MathTex(r"e^{z_i/T}", font_size=36)[0]
        ref_slash, ref_T = ref[3], ref[4]
        red_idx = [k for k, g in enumerate(f_new[0])
                   if same_size(g, ref_T) or same_size(g, ref_slash)]
        keep_idx = [k for k in range(len(f_new[0])) if k not in red_idx]
        formula_ok = (len(red_idx) == 4 and len(keep_idx) == len(f_old[0]))
        assert formula_ok, (len(red_idx), len(keep_idx), len(f_old[0]))
        reds = VGroup(*[f_new[0][k] for k in red_idx])
        reds.set_color(RED)

        def make_readout(s):
            r = MathTex("T", "=", s, font_size=48, color=RED)
            r.move_to(READOUT_POS)
            return r

        # ---------------------------------------------------------- updaters
        def bar_upd(i):
            def f(m):
                h = max(H_SCALE * softmax_T(T.get_value())[i], 0.005)
                m.stretch_to_fit_height(h)
                m.move_to([XS[i], BASE_Y + h / 2, 0])
            return f

        def val_upd(i):
            def f(m):
                p = softmax_T(T.get_value())[i]
                m.set_value(p)
                m.move_to([XS[i], BASE_Y + H_SCALE * p + 0.25, 0],
                          aligned_edge=DOWN)
            return f

        def attach():
            for i in range(4):
                bars[i].add_updater(bar_upd(i))
                vals[i].add_updater(val_upd(i))

        def detach():
            for i in range(4):
                bars[i].clear_updaters()
                vals[i].clear_updaters()

        # ============================================ beat 1: T = 1 (13 s)
        self.play(FadeIn(title), run_time=1)
        self.play(FadeIn(chart), run_time=1.5)
        self.wait(0.5)
        self.play(FadeIn(f_old), run_time=1)
        self.wait(0.5)

        if formula_ok:
            src = VGroup(*f_old[0])
            tgt = VGroup(*[f_new[0][k] for k in keep_idx])
            self.play(Transform(src, tgt), FadeIn(reds),
                      TransformMatchingTex(lab_old, lab_new), run_time=2)
            self.remove(f_old, src, reds)
            self.add(f_new)
        else:
            self.play(FadeTransform(f_old, f_new),
                      TransformMatchingTex(lab_old, lab_new), run_time=2)
        self.wait(1)

        ro = make_readout("1")
        self.play(FadeIn(ro), run_time=1)
        self.wait(0.5)

        cap = caption("T = 1 changes nothing: these are the model's own probabilities.")
        self.play(FadeIn(cap), run_time=1)
        self.wait(3.5)

        # ======================================== beat 2: T = 0.5 (12 s)
        def change_T(new_T, ro_str, cap_str, cap_old, ro_old, scores_old):
            self.play(FadeOut(cap_old), run_time=0.5)
            ro_new = make_readout(ro_str)
            self.play(TransformMatchingTex(ro_old, ro_new), run_time=1)
            self.wait(0.5)
            scores_new = make_scores(new_T)
            self.play(*[ReplacementTransform(a, b)
                        for a, b in zip(scores_old, scores_new)],
                      run_time=1.5)
            self.wait(0.5)
            attach()
            self.play(T.animate.set_value(new_T), run_time=2)
            detach()
            self.wait(1)
            cap_new = caption(cap_str)
            self.play(FadeIn(cap_new), run_time=1)
            self.wait(4)
            return cap_new, ro_new, scores_new

        cap, ro, scores = change_T(
            0.5, "0.5", "Low T stretches the gaps, so the top word takes over.",
            cap, ro, scores)

        # ========================================== beat 3: T = 2 (12 s)
        cap, ro, scores = change_T(
            2.0, "2", "High T shrinks the gaps, so the chances even out.",
            cap, ro, scores)

        # --------------------------------------------------------------- end
        self.wait(0.5)
        everything = [m for m in self.mobjects if not isinstance(m, ValueTracker)]
        self.play(FadeOut(Group(*everything)), run_time=0.5)
