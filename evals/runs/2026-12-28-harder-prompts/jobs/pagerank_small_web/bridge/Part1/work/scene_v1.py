from manim import *

# ---------------------------------------------------------------- style guide
POS = {
    "A": np.array([-5.2, 1.5, 0.0]),
    "B": np.array([-1.8, 1.5, 0.0]),
    "C": np.array([-1.8, -1.9, 0.0]),
    "D": np.array([-5.2, -1.9, 0.0]),
}
COL = {"A": BLUE, "B": GREEN, "C": ORANGE, "D": PINK}
PAGES = "ABCD"

# exactly 7 links, in the order they are drawn
LINKS = [("A", "B"), ("A", "D"), ("B", "D"), ("C", "B"),
         ("D", "A"), ("D", "B"), ("D", "C")]

_S = 0.15 / np.sqrt(2)
OFFSET = {
    ("A", "D"): np.array([0.15, 0.0, 0.0]),    # x = -5.05
    ("D", "A"): np.array([-0.15, 0.0, 0.0]),   # x = -5.35
    ("B", "D"): np.array([_S, -_S, 0.0]),      # toward lower right
    ("D", "B"): np.array([-_S, _S, 0.0]),      # toward upper left
}

TITLE_Y = 3.4
CAPTION_Y = -3.3


def make_node(name):
    circ = Circle(radius=0.45)
    circ.set_stroke(COL[name], width=4).set_fill(COL[name], opacity=0.25)
    circ.move_to(POS[name])
    letter = Text(name, font_size=32, color=WHITE).move_to(POS[name])
    return VGroup(circ, letter)


def make_arrow(p, q):
    P, Q = POS[p], POS[q]
    d = (Q - P) / np.linalg.norm(Q - P)
    off = OFFSET.get((p, q), np.zeros(3))
    return Arrow(P + 0.55 * d + off, Q - 0.55 * d + off, buff=0,
                 stroke_width=3, tip_length=0.2, color=GREY_B)


def make_caption(s):
    t = Text(s, font_size=30, color=WHITE)
    if t.width > 13.0:
        t.scale_to_fit_width(13.0)
    t.move_to([0, CAPTION_Y, 0])
    return t


class Part1(Scene):
    def construct(self):
        # ------------------------------------------------ computed values
        links_in = {p: sum(1 for (_, b) in LINKS if b == p) for p in PAGES}
        assert [links_in[p] for p in PAGES] == [1, 3, 1, 2]
        assert sum(links_in.values()) == 7

        # ------------------------------------------------ beat 1: the web
        title = Text("Which page is most important?", font_size=40, color=WHITE)
        title.move_to([0, TITLE_Y, 0])

        nodes = {p: make_node(p) for p in PAGES}
        arrows = {l: make_arrow(*l) for l in LINKS}

        self.play(Write(title), run_time=1.0)
        self.play(LaggedStart(*[GrowFromCenter(nodes[p]) for p in PAGES],
                              lag_ratio=0.6), run_time=1.6)
        for l in LINKS:
            self.play(GrowArrow(arrows[l]), run_time=0.4)

        cap = make_caption("A tiny web: 4 pages, 7 links.")
        self.play(FadeIn(cap), run_time=0.6)
        self.wait(2.0)

        # ------------------------------------------------ beat 2: count links in
        counts = " & ".join(str(links_in[p]) for p in PAGES)
        table = MathTex(
            r"\renewcommand{\arraystretch}{1.4}\setlength{\arraycolsep}{9pt}"
            r"\begin{array}{c|cccc} \text{page} & A & B & C & D \\ \hline "
            r"\text{links in} & " + counts + r" \end{array}",
            font_size=34,
        )
        table.move_to([3.5, 0.4, 0])

        # find the glyphs geometrically: last 4 of each row (sorted by x)
        cy = table.get_center()[1]
        leaves = [m for m in table.family_members_with_points()
                  if m.width < 0.8 and m.height < 0.6]
        top = sorted([m for m in leaves if m.get_center()[1] > cy],
                     key=lambda m: m.get_center()[0])
        bot = sorted([m for m in leaves if m.get_center()[1] < cy],
                     key=lambda m: m.get_center()[0])
        head_letters = top[-4:]
        count_glyphs = bot[-4:]
        for p, g in zip(PAGES, head_letters):
            g.set_color(COL[p])
        for g in count_glyphs:
            g.scale(1.5)
            g.set_opacity(0)

        cap2 = make_caption("Naive idea: count links pointing in. B has the most.")
        self.play(FadeOut(cap), run_time=0.4)
        self.play(FadeIn(table), FadeIn(cap2), run_time=0.8)
        self.wait(1.6)

        for i, p in enumerate(PAGES):
            into = [arrows[l] for l in LINKS if l[1] == p]
            self.play(*[a.animate.set_color(YELLOW) for a in into], run_time=0.3)
            self.play(count_glyphs[i].animate.scale(1 / 1.5).set_opacity(1),
                      run_time=0.5)
            self.play(*[a.animate.set_color(GREY_B) for a in into], run_time=0.3)
            self.wait(0.3)

        ring = Circle(radius=0.65).set_stroke(WHITE, width=6).move_to(POS["B"])
        self.play(Create(ring), run_time=0.8)
        self.wait(1.5)

        # ------------------------------------------------ beat 3: weigh votes
        cap3 = make_caption("PageRank weighs each vote by how important the voter is.")
        self.play(FadeOut(cap2), run_time=0.4)
        self.play(FadeIn(cap3), run_time=0.6)
        self.wait(0.5)

        into_b = [arrows[l] for l in LINKS if l[1] == "B"]
        self.play(*[a.animate.set_color(YELLOW) for a in into_b], run_time=0.4)
        self.wait(1.0)
        self.play(*[a.animate.set_color(GREY_B) for a in into_b], run_time=0.4)
        self.wait(3.5)
