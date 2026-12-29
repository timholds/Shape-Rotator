from manim import *
from fractions import Fraction as Fr

# ---------------- style guide constants ----------------
PAGES = ["A", "B", "C", "D"]
COL = {"A": BLUE, "B": GREEN, "C": ORANGE, "D": PINK}
POS = {
    "A": np.array([-5.2, 1.5, 0.0]),
    "B": np.array([-1.8, 1.5, 0.0]),
    "C": np.array([-1.8, -1.9, 0.0]),
    "D": np.array([-5.2, -1.9, 0.0]),
}
CLUSTER = {
    "A": np.array([-6.3, 1.5, 0.0]),
    "B": np.array([-0.7, 1.5, 0.0]),
    "C": np.array([-0.7, -1.9, 0.0]),
    "D": np.array([-6.3, -1.9, 0.0]),
}
LINKS = [("A", "B"), ("A", "D"), ("B", "D"), ("C", "B"),
         ("D", "A"), ("D", "B"), ("D", "C")]
BAR_X = {"A": 1.4, "B": 2.8, "C": 4.2, "D": 5.6}
BASE_Y = -2.3
BAR_W = 0.8
SCALE = 7.0                 # bar height = 7 x share
UNIT = SCALE / 24           # one dot = 1/24 of all importance
TITLE_Y = 3.4
CAPTION_Y = -3.3
LETTER_Y = -2.65
COUNTER_POS = np.array([3.5, 2.3, 0.0])

# ---------------- the numbers ----------------
def step(s):
    a, b, c, d = s
    return (d / 3, a / 2 + c + d / 3, d / 3, a / 2 + b)


SHARES = {0: (Fr(1, 4),) * 4}
for _r in range(1, 21):
    SHARES[_r] = step(SHARES[_r - 1])

assert SHARES[1] == (Fr(1, 12), Fr(11, 24), Fr(1, 12), Fr(3, 8))
assert SHARES[2] == (Fr(1, 8), Fr(1, 4), Fr(1, 8), Fr(1, 2))
assert SHARES[3] == (Fr(1, 6), Fr(17, 48), Fr(1, 6), Fr(5, 16))
assert SHARES[4] == (Fr(5, 48), Fr(17, 48), Fr(5, 48), Fr(7, 16))
assert SHARES[5] == (Fr(7, 48), Fr(29, 96), Fr(7, 48), Fr(13, 32))
assert SHARES[6] == (Fr(13, 96), Fr(17, 48), Fr(13, 96), Fr(3, 8))
for _r in SHARES:
    assert sum(SHARES[_r]) == 1

SETTLED = (Fr(2, 15), Fr(1, 3), Fr(2, 15), Fr(2, 5))
assert step(SETTLED) == SETTLED
assert all(abs(float(x - y)) < 5e-4 for x, y in zip(SHARES[20], SETTLED))

H = {r: [SCALE * float(x) for x in SHARES[r]] for r in SHARES}
LABELS = [f"{float(x):.2f}" for x in SHARES[20]]
assert LABELS == [f"{float(x):.2f}" for x in SETTLED] == ["0.13", "0.33", "0.13", "0.40"]
COUNTS2 = [int(24 * x) for x in SHARES[2]]
assert COUNTS2 == [3, 6, 3, 12]


# ---------------- builders ----------------
def link_endpoints(src, dst):
    p, q = POS[src], POS[dst]
    u = (q - p) / np.linalg.norm(q - p)
    off = np.zeros(3)
    if {src, dst} == {"A", "D"}:
        off = np.array([0.15, 0, 0]) if src == "A" else np.array([-0.15, 0, 0])
    elif {src, dst} == {"B", "D"}:
        lower_right = np.array([1.0, -1.0, 0.0]) / np.sqrt(2)
        off = 0.15 * lower_right if src == "B" else -0.15 * lower_right
    return p + 0.55 * u + off, q - 0.55 * u + off


def cluster_points(page, n):
    c = CLUSTER[page]
    rows = (n + 2) // 3
    pts = []
    for k in range(n):
        r, col = divmod(k, 3)
        pts.append(np.array([c[0] + (col - 1) * 0.2,
                             c[1] - (rows - 1) * 0.1 + r * 0.2, 0.0]))
    return pts


def make_cluster(page, n):
    return VGroup(*[Dot(p, radius=0.07, color=YELLOW) for p in cluster_points(page, n)])


def bar_rect(page, h):
    r = Rectangle(width=BAR_W, height=h, stroke_width=0)
    r.set_fill(COL[page], opacity=0.85)
    r.move_to([BAR_X[page], BASE_Y + h / 2, 0])
    return r


def bar_slices(page, n):
    g = VGroup()
    for k in range(n):
        s = Rectangle(width=BAR_W, height=UNIT, stroke_width=0)
        s.set_fill(COL[page], opacity=0.85)
        s.move_to([BAR_X[page], BASE_Y + (k + 0.5) * UNIT, 0])
        g.add(s)
    return g


def make_counter(k):
    return Text(f"Round {k}", font_size=34, color=WHITE).move_to(COUNTER_POS)


def make_caption(s):
    t = Text(s, font_size=30, color=WHITE)
    if t.width > 13.4:
        t.scale_to_fit_width(13.4)
    return t.move_to([0, CAPTION_Y, 0])


class Part3(Scene):
    def construct(self):
        # ---- picture carried over from scene 2: graph + round-2 clusters ----
        nodes, letters, arrows, ends = {}, {}, {}, {}
        for p in PAGES:
            c = Circle(radius=0.45, color=COL[p], stroke_width=4)
            c.set_fill(COL[p], opacity=0.25).move_to(POS[p])
            nodes[p] = c
            letters[p] = Text(p, font_size=32, color=WHITE).move_to(POS[p])
        for (s, d) in LINKS:
            a, b = link_endpoints(s, d)
            ends[(s, d)] = (a, b)
            arrows[(s, d)] = Arrow(a, b, buff=0, stroke_width=3, tip_length=0.2,
                                   color=GREY_B)
        clusters = {p: make_cluster(p, n) for p, n in zip(PAGES, COUNTS2)}
        self.add(*arrows.values(), *nodes.values(), *letters.values(),
                 *clusters.values())

        # ---- beat 1: title, chart frame, clusters become bars ----
        title = Text("Repeat until it settles", font_size=40, color=WHITE)
        title.move_to([0, TITLE_Y, 0])
        self.play(Write(title), run_time=1.2)

        baseline = Line([0.8, BASE_Y, 0], [6.2, BASE_Y, 0], color=WHITE)
        bar_letters = VGroup(*[
            Text(p, font_size=26, color=COL[p]).move_to([BAR_X[p], LETTER_Y, 0])
            for p in PAGES
        ])
        cap = make_caption("Track each page's share of the dots as a bar.")
        self.play(Create(baseline), FadeIn(bar_letters), FadeIn(cap), run_time=1.0)

        arcs = {"A": 0.5, "B": 0.0, "C": 0.0, "D": -0.4 * PI}
        flights = []
        for p, n in zip(PAGES, COUNTS2):
            target = np.array([BAR_X[p], BASE_Y + n * UNIT / 2, 0])
            flights.append(clusters[p].animate(path_arc=arcs[p]).move_to(target))
        self.play(*flights, run_time=1.5)

        slices = {p: bar_slices(p, n) for p, n in zip(PAGES, COUNTS2)}
        self.play(*[ReplacementTransform(clusters[p], slices[p]) for p in PAGES],
                  run_time=1.0)
        bars = {p: bar_rect(p, h) for p, h in zip(PAGES, H[2])}
        self.remove(*slices.values())
        self.add(*bars.values())
        self.add(baseline)  # keep the baseline drawn over the bar bottoms

        counter = make_counter(2)
        self.play(FadeIn(counter), run_time=0.6)
        self.wait(1.5)

        # ---- beat 2: rounds 3 to 6 ----
        cap2 = make_caption("Same rule, again and again: the shares swing back and forth.")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.6)
        cap = cap2
        for r in range(3, 7):
            flashes = [
                ShowPassingFlash(
                    Line(*ends[k]).set_stroke(YELLOW, width=6), time_width=0.6
                )
                for k in LINKS
            ]
            self.play(*flashes, run_time=0.8)
            self.play(
                *[Transform(bars[p], bar_rect(p, h)) for p, h in zip(PAGES, H[r])],
                Transform(counter, make_counter(r)),
                run_time=1.0,
            )
            self.wait(1.1)
        self.wait(0.6)

        # ---- beat 3: fast-forward to round 20 ----
        cap3 = make_caption("By round 20 the shares have settled.")
        self.play(FadeOut(cap), FadeIn(cap3), run_time=0.6)
        cap = cap3
        for r in range(7, 21):
            self.play(
                *[Transform(bars[p], bar_rect(p, h)) for p, h in zip(PAGES, H[r])],
                Transform(counter, make_counter(r)),
                run_time=0.25, rate_func=linear,
            )
        labels = {}
        for p, txt, h in zip(PAGES, LABELS, H[20]):
            labels[p] = Text(txt, font_size=26, color=WHITE).move_to(
                [BAR_X[p], BASE_Y + h + 0.25, 0])
        self.play(FadeIn(VGroup(*labels.values())), run_time=0.8)
        self.wait(3.0)

        # ---- beat 4: D beats B ----
        ring = Circle(radius=0.65, color=WHITE, stroke_width=6).move_to(POS["D"])
        rect = SurroundingRectangle(VGroup(bars["D"], labels["D"]), color=WHITE, buff=0.1)
        self.play(Create(ring), Create(rect), run_time=1.2)
        cap4 = make_caption("D beats B: B, the most-linked page, links only to D.")
        self.play(
            arrows[("B", "D")].animate.set_color(YELLOW).set_stroke(width=6),
            FadeOut(cap), FadeIn(cap4),
            run_time=1.0,
        )
        cap = cap4
        self.wait(6.6)

        # ---- beat 5: key insight, hold ----
        cap5 = make_caption("A page is important if important pages link to it.")
        self.play(FadeOut(cap), FadeIn(cap5), run_time=0.6)
        self.wait(6.4)
