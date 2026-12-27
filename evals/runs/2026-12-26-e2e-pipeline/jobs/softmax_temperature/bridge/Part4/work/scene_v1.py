from manim import *

# ---------------------------------------------------------------- data
WORDS = ["mat", "sofa", "floor", "moon"]
WORD_COLORS = [BLUE, GREEN, YELLOW, PURPLE]
Z = np.array([2.0, 1.0, 0.5, -0.5])

TITLE_Y = 3.4
CAPTION_Y = -3.3

STRIP_X0 = -5.5
STRIP_LEN = 8.0
STRIP_H = 0.4

ROW_X = -4.5
ROW_YS = [0.5, -0.5, -1.5]
ROW_TS = [0.5, 1.0, 2.0]
BAR_X0 = 2.0

DRAWS_U = [0.15, 0.55, 0.72, 0.90, 0.35]


def softmax_T(z, T):
    a = np.exp(z / T)
    return a / a.sum()


# ---------------------------------------------------------------- helpers
def make_title(s, t2c=None):
    t = Text(s, font_size=40, t2c=t2c or {}, disable_ligatures=True)
    if t.width > 13.0:
        t.scale_to_fit_width(13.0)
    t.move_to([0, TITLE_Y, 0])
    return t


def make_caption(s, t2c=None):
    c = Text(s, font_size=30, t2c=t2c or {}, disable_ligatures=True)
    if c.width > 13.0:
        c.scale_to_fit_width(13.0)
    c.move_to([0, CAPTION_Y, 0])
    return c


def color_fraction(frac, top_color, bottom_color, t_color=None):
    """Colour a \\frac piece: numerator, bar, denominator found by position.
    If t_color is given, the last (rightmost) glyph of numerator and of
    denominator (the T in e^{z/T}) gets that colour."""
    glyphs = list(frac)
    bar = max(glyphs, key=lambda g: g.width / max(g.height, 1e-3))
    yb = bar.get_center()[1]
    top = [g for g in glyphs if g is not bar and g.get_center()[1] > yb]
    bot = [g for g in glyphs if g is not bar and g.get_center()[1] < yb]
    for g in top:
        g.set_color(top_color)
    for g in bot:
        g.set_color(bottom_color)
    bar.set_color(WHITE)
    if t_color is not None:
        max(top, key=lambda g: g.get_center()[0]).set_color(t_color)
        max(bot, key=lambda g: g.get_center()[0]).set_color(t_color)


def make_ratio_row(T):
    tl = f"{T:g}"
    inv = f"{1.0 / T:g}"
    ratio = float(np.exp(1.0 / T))
    row = MathTex(
        rf"T = {tl}",
        r"{:}",
        r"\quad e^{1/",
        tl + "}",
        rf"= e^{{{inv}}} \approx {ratio:.2f}",
        font_size=36,
    )
    row[0].set_color(RED)
    row[3].set_color(RED)
    return row, ratio


def place_row(row, y):
    row.shift(np.array([ROW_X - row.get_left()[0], y - row[0].get_center()[1], 0.0]))


def make_strip(probs, y):
    segs = VGroup()
    bounds = []
    x = STRIP_X0
    for p, col in zip(probs, WORD_COLORS):
        w = STRIP_LEN * p
        seg = Rectangle(width=w, height=STRIP_H, stroke_width=0,
                        fill_color=col, fill_opacity=0.85)
        seg.move_to([x + w / 2, y, 0])
        segs.add(seg)
        bounds.append((x, x + w))
        x += w
    return segs, bounds


def landing(bounds, x):
    for i, (a, b) in enumerate(bounds):
        if a <= x < b:
            return i
    return len(bounds) - 1


def make_word_list(indices, y, x0=3.0, right_limit=6.75):
    words = VGroup(*[Text(WORDS[i], font_size=26, color=WORD_COLORS[i])
                     for i in indices])
    words.arrange(RIGHT, buff=0.22, aligned_edge=DOWN)
    if x0 + words.width > right_limit:
        words.arrange(RIGHT, buff=0.16, aligned_edge=DOWN)
    if x0 + words.width > right_limit:
        words.scale_to_fit_width(right_limit - x0)
    words.move_to([x0 + words.width / 2, y, 0])
    return words


def make_strip_label(T, y):
    lab = MathTex(rf"T = {T:g}", font_size=30, color=RED)
    max_w = (STRIP_X0 - 0.22) - (-6.75)
    if lab.width > max_w:
        lab.scale_to_fit_width(max_w)
    lab.move_to([STRIP_X0 - 0.22 - lab.width / 2, y, 0])
    return lab


class StripFlash(Indicate):
    """Indicate-style flash for a strip segment: brightens to white and
    stretches vertically only, so it never spills onto neighbours/labels."""

    def __init__(self, mobject, stretch_factor=1.6, **kwargs):
        self.stretch_factor = stretch_factor
        super().__init__(mobject, color=WHITE, **kwargs)

    def create_target(self):
        target = self.mobject.copy()
        target.stretch(self.stretch_factor, 1)
        target.set_fill(self.color, opacity=1)
        return target


# ---------------------------------------------------------------- scene
class Part4(Scene):
    def construct(self):
        # ============================ Beat 1: why it works (about 16 s)
        title1 = make_title("Why: T divides every gap between scores", {"T": RED})
        self.play(Write(title1), run_time=1.2)
        self.wait(0.3)

        f = MathTex(
            r"\frac{p_{\text{mat}}}{p_{\text{sofa}}}",  # 0
            r"=",                                        # 1
            r"\frac{e^{2.0/T}}{e^{1.0/T}}",             # 2
            r"=",                                        # 3
            r"e^{(",                                     # 4
            r"2.0",                                      # 5
            r"-",                                        # 6
            r"1.0",                                      # 7
            r")/",                                       # 8
            r"T}",                                       # 9
            r"=\,",                                      # 10
            r"e^{1/",                                    # 11
            r"T}",                                       # 12
            font_size=36,
        )
        color_fraction(f[0], BLUE, GREEN)
        color_fraction(f[2], BLUE, GREEN, RED)
        f[5].set_color(BLUE)
        f[7].set_color(GREEN)
        f[9].set_color(RED)
        f[12].set_color(RED)
        if f.width > 12.4:
            f.scale_to_fit_width(12.4)
        f.move_to([0, 1.9, 0])

        step1 = f[0:3]
        step2 = f[3:10]
        eq3 = f[10]
        final = f[11:13]

        self.play(Write(step1), run_time=1.5)
        self.wait(0.3)
        self.play(Write(step2), run_time=1.4)
        self.wait(0.3)
        self.play(Write(eq3), Write(final), run_time=1.1)
        self.wait(0.2)
        box = SurroundingRectangle(final, color=TEAL, buff=0.1)
        self.play(Create(box), run_time=0.6)
        self.wait(0.5)

        rows, bars = [], []
        for T in ROW_TS:
            row, ratio = make_ratio_row(T)
            rows.append(row)
            bar = Rectangle(width=0.6 * ratio, height=0.3, stroke_width=0,
                            fill_color=GREY_A, fill_opacity=1.0)
            bars.append(bar)
        # keep every row clear of the bars that start at x = 2.0
        max_w = max(r.width for r in rows)
        limit = (BAR_X0 - 0.3) - ROW_X
        if max_w > limit:
            for r in rows:
                r.scale(limit / max_w)
        for row, bar, y in zip(rows, bars, ROW_YS):
            place_row(row, y)
            bar.move_to([BAR_X0 + bar.width / 2, y, 0])

        for row, bar in zip(rows, bars):
            self.play(Write(row), run_time=1.0)
            bar.save_state()
            bar.stretch(0.005, 0, about_edge=LEFT)
            self.play(Restore(bar), run_time=0.7)
            self.wait(0.4)

        cap1 = make_caption(
            "Only the gaps between scores matter, and T divides every gap.",
            {"T": RED},
        )
        self.play(FadeIn(cap1), run_time=0.5)
        self.wait(3.4)

        # ============================ Beat 2: same draws, two T (about 18 s)
        title2 = make_title("Same random draws, two temperatures")
        self.play(
            FadeOut(step1, step2, eq3, final, box, *rows, *bars, cap1),
            FadeTransform(title1, title2, stretch=False),
            run_time=1.0,
        )

        p_low = np.round(softmax_T(Z, 0.5), 2)   # 0.84, 0.11, 0.04, 0.01
        p_high = np.round(softmax_T(Z, 2.0), 2)  # 0.42, 0.26, 0.20, 0.12
        top_y, bot_y = 1.2, -0.8
        top, top_b = make_strip(p_low, top_y)
        bot, bot_b = make_strip(p_high, bot_y)
        lab_top = make_strip_label(0.5, top_y)
        lab_bot = make_strip_label(2.0, bot_y)

        self.play(FadeIn(top), FadeIn(bot), run_time=0.8)
        self.play(FadeIn(lab_top), FadeIn(lab_bot), run_time=0.6)
        self.wait(0.5)

        xs = [STRIP_X0 + STRIP_LEN * u for u in DRAWS_U]
        res_top = [landing(top_b, x) for x in xs]
        res_bot = [landing(bot_b, x) for x in xs]
        list_top = make_word_list(res_top, top_y)
        list_bot = make_word_list(res_bot, bot_y)

        for k, x in enumerate(xs):
            line = DashedLine([x, 2.0, 0], [x, -1.3, 0], color=WHITE,
                              dash_length=0.12, dashed_ratio=0.55, stroke_width=3)
            self.play(Create(line), run_time=0.6)
            self.play(
                StripFlash(top[res_top[k]]),
                StripFlash(bot[res_bot[k]]),
                FadeIn(list_top[k]),
                FadeIn(list_bot[k]),
                run_time=0.9,
            )
            self.wait(0.4)
            self.play(FadeOut(line), run_time=0.3)

        cap2 = make_caption(
            "Low T repeats “mat”; high T explores, even “moon”.",
            {"T": RED, "mat": BLUE, "moon": PURPLE},
        )
        self.play(FadeIn(cap2), run_time=0.5)
        self.wait(3.2)

        # ============================ Beat 3: summary (about 12 s)
        title3 = make_title("In short")
        self.play(
            FadeOut(top, bot, lab_top, lab_bot, list_top, list_bot, cap2),
            FadeTransform(title2, title3, stretch=False),
            run_time=1.0,
        )

        line_texts = [
            "T < 1: sharper, safer, more repetitive",
            "T = 1: the model's own probabilities",
            "T > 1: flatter, more varied, more odd picks",
        ]
        lines = []
        for s, y in zip(line_texts, [1.4, 0.3, -0.8]):
            ln = Text(s, font_size=34, t2c={"T": RED}, disable_ligatures=True)
            ln.move_to([ROW_X + ln.width / 2, y, 0])
            lines.append(ln)
        for ln in lines:
            self.play(Write(ln), run_time=1.2)
            self.wait(1.3)

        cap3 = make_caption("Temperature sets how peaked the choice is, never the ranking.")
        box3 = SurroundingRectangle(cap3, color=TEAL, buff=0.1)
        self.play(FadeIn(cap3), run_time=0.6)
        self.play(Create(box3), run_time=0.6)
        self.wait(2.5)

        self.play(FadeOut(*self.mobjects), run_time=0.5)
