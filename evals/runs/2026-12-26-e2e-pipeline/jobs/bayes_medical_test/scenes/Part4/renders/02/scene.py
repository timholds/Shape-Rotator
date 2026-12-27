from manim import *
import numpy as np

# ---------------------------------------------------------------------------
# Numbers (storyboard): P(+|D) = 0.9, P(+|H) = 0.09, P(D) = 0.01
# ---------------------------------------------------------------------------
SENS = 0.9      # P(+ | D), the catch rate
FALSE = 0.09    # P(+ | H), the false-alarm rate
BASE = 0.01     # P(D)


def post(p):
    """P(D | +) for base rate p: 0.9p / (0.9p + 0.09(1 - p)) = 10p / (1 + 9p)."""
    return SENS * p / (SENS * p + FALSE * (1 - p))


NUM = SENS * BASE                  # 0.009
DEN = NUM + FALSE * (1 - BASE)     # 0.0981
ANSWER_PCT = 100 * NUM / DEN       # 9.17...

assert f"{NUM:.3f}" == "0.009"
assert f"{FALSE * (1 - BASE):.4f}" == "0.0891"
assert f"{DEN:.4f}" == "0.0981"
assert f"{ANSWER_PCT:.1f}" == "9.2"
for _p in (0.0, 0.01, 0.1, 0.3, 0.5):
    assert abs(post(_p) - 10 * _p / (1 + 9 * _p)) < 1e-12
assert [round(100 * post(p)) for p in (0.01, 0.10, 0.50)] == [9, 53, 91]

# ---------------------------------------------------------------------------
# Layout
# ---------------------------------------------------------------------------
TITLE_Y = 3.4
CAP_Y = -3.3
CAP_MIN_BOTTOM = -3.66
CAP_MAX_W = 12.0
AX_ORIGIN = np.array([-4.2, -2.1, 0.0])
READ_Y = -1.0


def fmt(x):
    return f"{x:g}"


def fit_width(m, w):
    if m.width > w:
        m.scale_to_fit_width(w)
    return m


def make_title(s):
    t = Text(s, font_size=40, color=WHITE)
    fit_width(t, 12.5)
    t.move_to([0, TITLE_Y, 0])
    return t


def make_caption(spec):
    """'|' marks where to break if the one-line caption is wider than 12."""
    parts = [s.strip() for s in spec.split("|")]
    one = Text(" ".join(parts), font_size=30, color=WHITE)
    if one.width <= CAP_MAX_W or len(parts) == 1:
        cap = VGroup(one)
    else:
        cap = VGroup(*[Text(s, font_size=30, color=WHITE) for s in parts])
        cap.arrange(DOWN, buff=0.16)
    fit_width(cap, CAP_MAX_W)
    cap.move_to([0, CAP_Y, 0])
    low = cap.get_bottom()[1]
    if low < CAP_MIN_BOTTOM:
        cap.shift(UP * (CAP_MIN_BOTTOM - low))
    return cap


def numeric_formula():
    """= (0.9 x 0.01)/(0.9 x 0.01 + 0.09 x 0.99) = 0.009/0.0981 ~ 9.2%,
    coloured by locating glyphs relative to the two fraction bars."""
    a, d, f, h = fmt(SENS), fmt(BASE), fmt(FALSE), fmt(1 - BASE)
    tex = (
        rf"= \frac{{{a} \times {d}}}{{{a} \times {d} + {f} \times {h}}}"
        rf" = \frac{{{NUM:.3f}}}{{{DEN:.4f}}} \approx {ANSWER_PCT:.1f}\%"
    )
    m = MathTex(tex, font_size=40, color=WHITE)
    fit_width(m, 13.0)

    glyphs = m.family_members_with_points()
    bars = sorted(
        [g for g in glyphs if g.width > 0.6 and g.height < 0.08],
        key=lambda g: g.get_center()[0],
    )
    assert len(bars) == 2, f"expected 2 fraction bars, found {len(bars)}"
    b1, b2 = bars
    groups = {k: [] for k in ("lead", "n1", "d1", "mid", "n2", "d2", "tail")}
    for g in glyphs:
        if g is b1 or g is b2:
            continue
        x, y = g.get_center()[:2]
        if x < b1.get_left()[0]:
            groups["lead"].append(g)
        elif x <= b1.get_right()[0]:
            groups["n1" if y > b1.get_center()[1] else "d1"].append(g)
        elif x < b2.get_left()[0]:
            groups["mid"].append(g)
        elif x <= b2.get_right()[0]:
            groups["n2" if y > b2.get_center()[1] else "d2"].append(g)
        else:
            groups["tail"].append(g)
    for k in groups:
        groups[k].sort(key=lambda g: g.get_center()[0])

    def cnt(s):
        return len(s.replace(r"\times", "x").replace(" ", ""))

    expected = dict(
        lead=1,
        n1=cnt(rf"{a}\times{d}"),
        d1=cnt(rf"{a}\times{d}+{f}\times{h}"),
        mid=1,
        n2=cnt(f"{NUM:.3f}"),
        d2=cnt(f"{DEN:.4f}"),
        tail=1 + cnt(f"{ANSWER_PCT:.1f}%"),
    )
    got = {k: len(v) for k, v in groups.items()}
    assert got == expected, f"glyph split {got} != {expected}"

    i0 = len(a) + 1                       # start of 0.01 after "0.9x"
    i1 = i0 + len(d) + 1 + len(f) + 1     # start of 0.99
    VGroup(*groups["n1"][i0:i0 + len(d)]).set_color(YELLOW)
    VGroup(*groups["d1"][i0:i0 + len(d)]).set_color(YELLOW)
    VGroup(*groups["d1"][i1:i1 + len(h)]).set_color(BLUE)
    VGroup(*groups["tail"][1:]).set_color(GREEN)
    return m, VGroup(*groups["tail"])


def make_readout(p):
    r = MathTex(
        rf"P(D) = {round(100 * p)}\%",
        r"\;\Rightarrow\;",
        rf"P(D \mid +) \approx {round(100 * post(p))}\%",
        font_size=34,
        color=WHITE,
    )
    r[2].set_color(GREEN)
    return r


class Part4(Scene):
    def construct(self):
        # ================= Beat 1: Bayes' rule (12 s) =================
        title = make_title("Bayes' rule")
        legend = Tex(
            r"$D$ = has the disease \quad $H$ = healthy \quad "
            r"$+$ = tests positive \quad $\mid$ = given",
            font_size=26,
            color=GREY_A,
        )
        fit_width(legend, 13.0)
        legend.move_to([0, 2.55, 0])

        gen = MathTex(
            r"P(D \mid +) = \frac{P(+ \mid D)\,P(D)}"
            r"{P(+ \mid D)\,P(D) + P(+ \mid H)\,P(H)}",
            font_size=40,
            color=WHITE,
        )
        fit_width(gen, 13.0)
        gen.move_to([0, 1.2, 0])

        cap1 = make_caption(
            "Top: sick and positive.|Bottom: everyone who tests positive."
        )

        self.play(Write(title), run_time=1.0)
        self.play(FadeIn(legend), run_time=1.0)
        self.wait(1.0)
        self.play(Write(gen), run_time=2.0)
        self.play(FadeIn(cap1), run_time=0.5)
        self.wait(6.5)

        # ================= Beat 2: the numbers (10 s) =================
        num, tail = numeric_formula()
        num.move_to([0, -0.9, 0])
        cap2 = make_caption(
            f"With {round(100 * BASE)}% sick and {round(100 * (1 - BASE))}% healthy,"
            f"|it comes to {ANSWER_PCT:.1f}%."
        )
        self.play(Write(num), run_time=2.5)
        self.play(FadeOut(cap1), run_time=0.5)
        self.play(FadeIn(cap2), run_time=0.5)
        self.play(Circumscribe(tail, color=GREEN, run_time=1.2))
        self.wait(5.3)

        # ================= Beat 3: the curve (17 s) =================
        title2 = make_title("Same test, different base rates")
        self.play(
            FadeOut(legend),
            FadeOut(gen),
            FadeOut(num),
            FadeOut(cap2),
            ReplacementTransform(title, title2),
            run_time=1.2,
        )

        axes = Axes(
            x_range=[0, 0.5, 0.1],
            y_range=[0, 1, 0.2],
            x_length=9,
            y_length=4.5,
            tips=False,
            axis_config={"color": WHITE, "stroke_width": 3},
        )
        axes.shift(AX_ORIGIN - axes.c2p(0, 0))

        xticks = VGroup()
        for k in range(1, 6):
            lab = MathTex(rf"{10 * k}\%", font_size=24, color=WHITE)
            lab.next_to(axes.c2p(k / 10, 0), DOWN, buff=0.17)
            xticks.add(lab)
        yticks = VGroup()
        for k in range(1, 6):
            lab = MathTex(rf"{20 * k}\%", font_size=24, color=WHITE)
            lab.next_to(axes.c2p(0, k / 5), LEFT, buff=0.2)
            yticks.add(lab)
        zero = MathTex(r"0\%", font_size=24, color=WHITE)
        zero.next_to(axes.c2p(0, 0), DL, buff=0.12)
        ticks = VGroup(zero, xticks, yticks)

        xlab = MathTex(r"P(D)", font_size=28, color=WHITE)
        xlab.next_to(axes.c2p(0.5, 0), RIGHT, buff=0.2)
        need = xticks[-1].get_right()[0] + 0.2
        if xlab.get_left()[0] < need:
            xlab.shift(RIGHT * (need - xlab.get_left()[0]))

        ylab = MathTex(r"P(D \mid +)", font_size=28, color=WHITE)
        y_top = axes.c2p(0, 1)
        room = title2.get_bottom()[1] - 0.18 - (y_top[1] + 0.1)
        if ylab.height > room:
            ylab.scale_to_fit_height(room)
        ylab.next_to(y_top, UP, buff=0.1)
        ylab.align_to(y_top, LEFT)

        cap3 = make_caption("Same test.|Only how common the disease is changes.")

        self.play(Create(axes), FadeIn(ticks), FadeIn(xlab), FadeIn(ylab), run_time=1.5)
        self.play(FadeIn(cap3), run_time=0.5)

        curve = axes.plot(post, x_range=[0, 0.5, 0.005], color=GREEN, stroke_width=4)
        self.play(Create(curve), run_time=2.0)
        self.wait(1.0)

        t = ValueTracker(BASE)

        def pt():
            p = t.get_value()
            return axes.c2p(p, post(p))

        dot = Dot(pt(), radius=0.09, color=WHITE)
        dot.set_z_index(4)
        dot.add_updater(lambda m: m.move_to(pt()))

        def slide_to(p1, run_time):
            # drives the tracker from the dot, so the tracker never joins the scene
            p0 = t.get_value()

            def upd(m, a):
                t.set_value(p0 + (p1 - p0) * a)
                m.move_to(pt())

            return UpdateFromAlphaFunc(dot, upd, run_time=run_time, rate_func=smooth)
        vline = always_redraw(
            lambda: DashedLine(
                pt(), axes.c2p(t.get_value(), 0),
                color=GREY_B, stroke_width=2.5, dash_length=0.08,
            )
        )
        hline = always_redraw(
            lambda: DashedLine(
                pt(), axes.c2p(0, post(t.get_value())),
                color=GREY_B, stroke_width=2.5, dash_length=0.08,
            )
        )

        # readouts: same scale and left edge, kept between the dashed lines
        # at P(D) = 10% (x = -2.4) and 50% (x = 4.8)
        r_w = max(make_readout(p).width for p in (0.01, 0.10, 0.50))
        r_scale = min(1.0, 6.3 / r_w)
        w = r_w * r_scale
        r_left = max(-2.1, min(2.6 - w / 2, 4.5 - w))

        def readout(p):
            r = make_readout(p)
            r.scale(r_scale)
            r.move_to([0, READ_Y, 0])
            r.align_to([r_left, 0, 0], LEFT)
            r.add_background_rectangle(opacity=1.0, buff=0.1)
            r.set_z_index(5)
            return r

        self.play(FadeIn(dot, scale=0.5), Create(vline), Create(hline), run_time=0.8)
        r1 = readout(0.01)
        self.play(FadeIn(r1), run_time=0.6)
        self.wait(1.4)

        r10 = readout(0.10)
        self.play(
            AnimationGroup(
                slide_to(0.10, 2.0),
                ReplacementTransform(r1, r10, run_time=0.7),
                lag_ratio=0.65,
            )
        )
        self.wait(1.5)

        r50 = readout(0.50)
        self.play(
            AnimationGroup(
                slide_to(0.50, 2.5),
                ReplacementTransform(r10, r50, run_time=0.7),
                lag_ratio=0.72,
            )
        )
        self.wait(2.0)

        # ================= Beat 4: back to 1% (about 11 s) =================
        cap4 = make_caption("The rarer the disease,|the more positives are false alarms.")
        self.play(FadeOut(cap3), run_time=0.5)
        self.play(FadeIn(cap4), run_time=0.5)

        r1b = readout(0.01)
        self.play(
            AnimationGroup(
                slide_to(BASE, 2.5),
                ReplacementTransform(r50, r1b, run_time=0.7),
                lag_ratio=0.72,
            )
        )
        self.wait(2.0)

        cap5 = make_caption(
            f"Still, testing positive|raised the risk from {round(100 * BASE)}% "
            f"to {round(ANSWER_PCT)}%."
        )
        self.play(FadeOut(cap4), run_time=0.5)
        self.play(FadeIn(cap5), run_time=0.5)
        self.wait(3.0)

        self.play(
            FadeOut(*[m for m in self.mobjects if not isinstance(m, ValueTracker)]),
            run_time=0.5,
        )
