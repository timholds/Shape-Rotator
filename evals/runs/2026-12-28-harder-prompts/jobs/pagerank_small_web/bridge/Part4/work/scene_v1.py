from manim import *
import numpy as np

# ---------------- style guide constants ----------------
PAGES = ["A", "B", "C", "D"]
CENTERS = {
    "A": np.array([-5.2, 1.5, 0.0]),
    "B": np.array([-1.8, 1.5, 0.0]),
    "C": np.array([-1.8, -1.9, 0.0]),
    "D": np.array([-5.2, -1.9, 0.0]),
}
COLORS = {"A": BLUE, "B": GREEN, "C": ORANGE, "D": PINK}
OUT_LINKS = {"A": ["B", "D"], "B": ["D"], "C": ["B"], "D": ["A", "B", "C"]}
LINKS = [("A", "B"), ("A", "D"), ("B", "D"), ("C", "B"),
         ("D", "A"), ("D", "B"), ("D", "C")]

NODE_R = 0.45
ARROW_GAP = 0.55
PAIR_OFF = 0.15
SEAT_R = 0.45          # the surfer rides on the rim of a node

BAR_X = {"A": 1.4, "B": 2.8, "C": 4.2, "D": 5.6}
BASE_Y = -2.3
BAR_W = 0.8
H_SCALE = 7.0
LETTER_Y = -2.65
TITLE_Y = 3.4
CAP_Y = -3.3


def unit(v):
    return v / np.linalg.norm(v)


def angle_of(v):
    return float(np.arctan2(v[1], v[0]))


def link_offset(s, t):
    lower_right = unit(np.array([1.0, -1.0, 0.0]))
    offs = {
        ("A", "D"): np.array([PAIR_OFF, 0.0, 0.0]),    # x = -5.05
        ("D", "A"): np.array([-PAIR_OFF, 0.0, 0.0]),   # x = -5.35
        ("B", "D"): PAIR_OFF * lower_right,
        ("D", "B"): -PAIR_OFF * lower_right,
    }
    return offs.get((s, t), np.zeros(3))


def link_points(s, t):
    ps, pt = CENTERS[s], CENTERS[t]
    u = unit(pt - ps)
    off = link_offset(s, t)
    return ps + ARROW_GAP * u + off, pt - ARROW_GAP * u + off


# ---------------- PageRank numbers (computed, not typed) ----------------
def pr_step(pr, d=1.0):
    n = len(PAGES)
    new = {p: (1.0 - d) / n for p in PAGES}
    for q in PAGES:
        share = pr[q] / len(OUT_LINKS[q])
        for p in OUT_LINKS[q]:
            new[p] += d * share
    return new


def pr_fixed(d=1.0, iters=3000):
    pr = {p: 0.25 for p in PAGES}
    for _ in range(iters):
        pr = pr_step(pr, d)
    return pr


SETTLED = pr_fixed(1.0)
DAMPED = pr_fixed(0.85)

assert abs(SETTLED["A"] - 2 / 15) < 1e-9 and abs(SETTLED["C"] - 2 / 15) < 1e-9
assert abs(SETTLED["B"] - 1 / 3) < 1e-9 and abs(SETTLED["D"] - 2 / 5) < 1e-9
assert abs(DAMPED["A"] - 770 / 5307) < 1e-9
assert abs(sum(DAMPED.values()) - 1.0) < 1e-9


# ---------------- builders ----------------
def make_node(p):
    c = Circle(radius=NODE_R, color=COLORS[p], stroke_width=4)
    c.set_fill(COLORS[p], opacity=0.25)
    c.move_to(CENTERS[p])
    lab = Text(p, font_size=32, color=WHITE).move_to(CENTERS[p])
    return VGroup(c, lab)


def make_arrow(s, t):
    a, b = link_points(s, t)
    return Arrow(a, b, buff=0, stroke_width=3, tip_length=0.2, color=GREY_B)


def make_bar(p, share):
    h = H_SCALE * share
    r = Rectangle(width=BAR_W, height=h, stroke_width=0)
    r.set_fill(COLORS[p], opacity=0.85)
    r.move_to([BAR_X[p], BASE_Y + h / 2, 0])
    return r


def make_value(p, share, places):
    h = H_SCALE * share
    v = DecimalNumber(share, num_decimal_places=places, font_size=26, color=WHITE)
    v.move_to([BAR_X[p], BASE_Y + h + 0.25, 0])
    return v


def seat(p, toward):
    c = CENTERS[p]
    return c + SEAT_R * unit(toward - c)


def hop_path(cur, q, p):
    """Ride round q's rim to the start of arrow q->p, follow the arrow, land on p's rim."""
    s, e = link_points(q, p)
    cq = CENTERS[q]
    th0 = angle_of(cur - cq)
    th1 = angle_of(s - cq)
    dth = (th1 - th0 + PI) % TAU - PI
    n = max(1, int(np.ceil(abs(dth) / (PI / 18))))
    pts = [np.array(cur)]
    for k in range(1, n + 1):
        th = th0 + dth * k / n
        pts.append(cq + SEAT_R * np.array([np.cos(th), np.sin(th), 0.0]))
    land = seat(p, e)
    pts += [s, e, land]
    clean = [pts[0]]
    for pt in pts[1:]:
        if np.linalg.norm(pt - clean[-1]) > 1e-4:
            clean.append(pt)
    path = VMobject()
    path.set_points_as_corners(clean)
    return path, land


def make_caption(text):
    t = Text(text, font_size=30, color=WHITE)
    if t.width > 13.0:
        t.scale_to_fit_width(13.0)
    return t.move_to([0, CAP_Y, 0])


class Part4(Scene):
    def swap_caption(self, old, text):
        new = make_caption(text)
        self.play(FadeOut(old), run_time=0.35)
        self.play(FadeIn(new), run_time=0.45)
        return new

    def hop(self, surfer, q, p, bars, run_time=0.55):
        path, _ = hop_path(surfer.get_center(), q, p)
        self.play(MoveAlongPath(surfer, path), run_time=run_time, rate_func=smooth)
        self.play(Indicate(bars[p], scale_factor=1.08), run_time=0.35)

    def construct(self):
        # ---- picture handed over by scene 3 (no counter, ring or rectangle) ----
        arrows = {lk: make_arrow(*lk) for lk in LINKS}
        nodes = {p: make_node(p) for p in PAGES}
        bars = {p: make_bar(p, SETTLED[p]) for p in PAGES}
        baseline = Line([0.8, BASE_Y, 0], [6.2, BASE_Y, 0], color=WHITE, stroke_width=3)
        letters = {p: Text(p, font_size=26, color=COLORS[p]).move_to([BAR_X[p], LETTER_Y, 0])
                   for p in PAGES}
        values = {p: make_value(p, SETTLED[p], 2) for p in PAGES}

        self.add(*arrows.values(), *nodes.values())
        self.add(*bars.values(), baseline, *letters.values(), *values.values())

        # ---- Beat 1: title, surfer hops along links ----
        title = Text("The random surfer", font_size=40, color=WHITE).move_to([0, TITLE_Y, 0])
        self.play(Write(title), run_time=1.5)

        start_pt = seat("A", link_points("A", "D")[0])
        surfer = Dot(start_pt, radius=0.12, color=WHITE).set_z_index(5)
        cap = make_caption("Another view: a surfer clicks random links, forever.")
        self.play(FadeIn(surfer, scale=0.5), FadeIn(cap), run_time=0.8)
        self.wait(0.8)

        route = ["A", "D", "B", "D", "C", "B", "D", "A", "B", "D"]
        for q, p in zip(route[:-1], route[1:]):
            assert p in OUT_LINKS[q]
            self.hop(surfer, q, p, bars)

        cap = self.swap_caption(cap, "Each bar = the share of time the surfer spends there.")
        self.wait(2.8)

        # ---- Beat 2: one more hop, then a random jump C -> A; damped formula ----
        assert "C" in OUT_LINKS["D"]
        self.hop(surfer, "D", "C", bars)
        assert "A" not in OUT_LINKS["C"]   # the leap is NOT a link

        cap = self.swap_caption(cap, "Real PageRank: 15% of the time, jump to any page.")
        self.wait(0.5)

        a_land = seat("A", CENTERS["C"])
        leap = ArcBetweenPoints(surfer.get_center(), a_land, angle=PI / 2)
        dashed = DashedVMobject(leap, num_dashes=22, dashed_ratio=0.55)
        dashed.set_stroke(WHITE, width=3)

        formula = MathTex(
            r"\mathrm{PR}(p) = \frac{1-d}{N} + d \sum_{q \to p} \frac{\mathrm{PR}(q)}{L(q)}",
            font_size=36,
        ).move_to([3.6, 2.3, 0])
        if formula.width > 6.0:
            formula.scale_to_fit_width(6.0)
        dline = MathTex(r"d = 0.85, \quad N = 4", font_size=30).move_to([3.6, 1.5, 0])
        if formula.get_bottom()[1] - dline.get_top()[1] < 0.2:
            dline.next_to(formula, DOWN, buff=0.2)

        self.play(
            Create(dashed, rate_func=linear),
            MoveAlongPath(surfer, leap, rate_func=linear),
            Write(formula),
            run_time=1.8,
        )
        self.play(
            Indicate(bars["A"], scale_factor=1.08),
            FadeOut(dashed),
            FadeIn(dline),
            run_time=0.8,
        )
        self.wait(6.0)

        # ---- Beat 3: damped scores ----
        new_bars = {p: make_bar(p, DAMPED[p]) for p in PAGES}
        new_vals = {p: make_value(p, DAMPED[p], 3) for p in PAGES}
        self.play(
            *[Transform(bars[p], new_bars[p]) for p in PAGES],
            *[Transform(values[p], new_vals[p]) for p in PAGES],
            run_time=2.0,
        )
        self.wait(0.8)
        cap = self.swap_caption(cap, "Jumps keep surfers from getting stuck. D still wins.")
        self.wait(5.0)

        # ---- Beat 4: emphasis on D, closing line ----
        ring = Circle(radius=0.65, color=WHITE, stroke_width=6).move_to(CENTERS["D"])
        rect = SurroundingRectangle(
            VGroup(bars["D"], values["D"], letters["D"]), color=WHITE, buff=0.1
        )
        self.play(Create(ring), Create(rect), run_time=1.0)
        self.wait(0.5)
        cap = self.swap_caption(cap, "PageRank: importance flows along links until it settles.")
        self.wait(4.5)
