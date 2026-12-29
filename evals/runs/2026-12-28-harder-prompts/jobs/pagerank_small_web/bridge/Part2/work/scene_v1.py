from manim import *
import numpy as np

# ---------------- style guide constants ----------------
TITLE_Y = 3.4
CAPTION_Y = -3.3
PAGES = ["A", "B", "C", "D"]
PAGE_COLOR = {"A": BLUE, "B": GREEN, "C": ORANGE, "D": PINK}
NODE_POS = {
    "A": np.array([-5.2, 1.5, 0.0]),
    "B": np.array([-1.8, 1.5, 0.0]),
    "C": np.array([-1.8, -1.9, 0.0]),
    "D": np.array([-5.2, -1.9, 0.0]),
}
CLUSTER_POS = {
    "A": np.array([-6.3, 1.5, 0.0]),
    "B": np.array([-0.7, 1.5, 0.0]),
    "C": np.array([-0.7, -1.9, 0.0]),
    "D": np.array([-6.3, -1.9, 0.0]),
}
# side of the node on which its dot cluster sits
CLUSTER_ANGLE = {"A": PI, "B": 0.0, "C": 0.0, "D": PI}
LINKS = [("A", "B"), ("A", "D"), ("B", "D"), ("C", "B"), ("D", "A"), ("D", "B"), ("D", "C")]
TWO_WAY = [{"A", "D"}, {"B", "D"}]

# which way travelling dots walk round a node (+1 anticlockwise, -1 clockwise),
# chosen so they never pass over a node or its letter
DEPART_DIR = {("A", "B"): -1, ("A", "D"): 1, ("B", "D"): -1, ("C", "B"): 1,
              ("D", "A"): -1, ("D", "B"): -1, ("D", "C"): 1}
ARRIVE_DIR = {("A", "B"): -1, ("A", "D"): 1, ("B", "D"): -1, ("C", "B"): 1,
              ("D", "A"): -1, ("D", "B"): -1, ("D", "C"): 1}
# which outgoing link takes which dots (lowest cluster slots first)
SPLIT_ORDER = {"A": [("A", "D"), ("A", "B")], "B": [("B", "D")], "C": [("C", "B")],
               "D": [("D", "C"), ("D", "B"), ("D", "A")]}
# order in which arriving groups fill the target cluster (bottom rows first)
ARRIVE_ORDER = {"A": ["D"], "B": ["C", "A", "D"], "C": ["D"], "D": ["B", "A"]}

ORBIT_R = 0.75      # radius of the path dots take round a node
LEAD_GAP = 0.4      # first dot of a group stops this far before the arrow's end
BEAD_STEP = 0.2     # spacing of dots lined up on an arrow

OUT = {p: [t for s, t in LINKS if s == p] for p in PAGES}


def one_round(counts):
    """Every page splits its dots evenly over its outgoing links."""
    flows = {}
    for s in PAGES:
        share = counts[s] // len(OUT[s])
        assert share * len(OUT[s]) == counts[s]
        for t in OUT[s]:
            flows[(s, t)] = share
    new = {p: sum(v for (s, t), v in flows.items() if t == p) for p in PAGES}
    assert sum(new.values()) == sum(counts.values()) == 24
    return flows, new


COUNTS0 = {p: 6 for p in PAGES}
FLOWS1, COUNTS1 = one_round(COUNTS0)
FLOWS2, COUNTS2 = one_round(COUNTS1)
assert COUNTS1 == {"A": 2, "B": 11, "C": 2, "D": 9}
assert COUNTS2 == {"A": 3, "B": 6, "C": 3, "D": 12}


def unit(v):
    return v / np.linalg.norm(v)


def angle_of(v):
    return np.arctan2(v[1], v[0])


def link_ends(s, t):
    p, q = NODE_POS[s], NODE_POS[t]
    u = unit(q - p)
    left = np.array([-u[1], u[0], 0.0])
    off = 0.15 if {s, t} in TWO_WAY else 0.0
    return p + 0.55 * u + off * left, q - 0.55 * u + off * left


def slot_positions(page, n):
    c = CLUSTER_POS[page]
    rows = int(np.ceil(n / 3))
    y0 = c[1] - (rows - 1) * 0.1
    return [np.array([c[0] + (i % 3 - 1) * 0.2, y0 + (i // 3) * 0.2, 0.0]) for i in range(n)]


def arc_points(centre, th0, th1, r0, r1, direction):
    d = th1 - th0
    if direction > 0:
        while d <= 1e-9:
            d += TAU
        while d > TAU:
            d -= TAU
    else:
        while d >= -1e-9:
            d -= TAU
        while d < -TAU:
            d += TAU
    n = int(np.ceil(abs(d) / (PI / 18))) + 1
    pts = []
    for k in range(n):
        a = k / (n - 1)
        th = th0 + d * a
        r = r0 + (r1 - r0) * a
        pts.append(centre + r * np.array([np.cos(th), np.sin(th), 0.0]))
    return pts


def polyline(points):
    pts = [np.array(points[0])]
    for p in points[1:]:
        if np.linalg.norm(p - pts[-1]) > 1e-4:
            pts.append(np.array(p))
    pts = np.array(pts)
    if len(pts) == 1:
        return lambda a: pts[0]
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    cum = np.concatenate([[0.0], np.cumsum(seg)])
    total = cum[-1]

    def f(a):
        s = float(np.clip(a, 0.0, 1.0)) * total
        i = int(np.searchsorted(cum, s, side="right") - 1)
        i = min(max(i, 0), len(seg) - 1)
        t = (s - cum[i]) / seg[i]
        return pts[i] + t * (pts[i + 1] - pts[i])

    return f


def follow(dot, points):
    f = polyline(points)
    return UpdateFromAlphaFunc(dot, lambda m, a: m.move_to(f(a)))


def tally_spec(flows, counts):
    spec = []
    for p in PAGES:
        senders = [s for s in PAGES if (s, p) in flows]
        parts = [(p, PAGE_COLOR[p]), ("=", WHITE)]
        for i, s in enumerate(senders):
            if i > 0:
                parts.append(("+", WHITE))
            parts.append((str(flows[(s, p)]), PAGE_COLOR[s]))
        if len(senders) > 1:
            parts += [("=", WHITE), (str(counts[p]), WHITE)]
        spec.append(parts)
    return spec


def build_tally(spec, shift=None):
    rows = []
    ys = [0.975, 0.325, -0.325, -0.975]
    for parts, y in zip(spec, ys):
        m = MathTex(*[tx for tx, _ in parts], font_size=34)
        for sub, (_, col) in zip(m, parts):
            sub.set_color(col)
        # align every row at its first "="
        m.shift(np.array([-m[1].get_center()[0], y - m[0].get_center()[1], 0.0]))
        rows.append(m)
    g = VGroup(*rows)
    if shift is None:
        shift = np.array([3.6, 0.0, 0.0]) - g.get_center()
    g.shift(shift)
    return g, shift


def make_caption(s):
    t = Text(s, font_size=30, color=WHITE)
    if t.width > 13.0:
        t.scale_to_fit_width(13.0)
    t.move_to([0, CAPTION_Y, 0])
    return t


class Part2(Scene):
    def swap_caption(self, s):
        new = make_caption(s)
        if self.caption is not None:
            self.play(FadeOut(self.caption), run_time=0.4)
        self.play(FadeIn(new), run_time=0.6)
        self.caption = new

    def travel(self, groups, run_time, extra=()):
        """groups: list of (s, t, dots). The dots leave s's cluster, walk round s,
        and line up on arrow s->t with the first one just before the tip."""
        anims = []
        for s, t, dots in groups:
            a, b = link_ends(s, t)
            u = unit(b - a)
            entry = a + 0.2 * u
            c = NODE_POS[s]
            for j, d in enumerate(dots):
                bead = b - (LEAD_GAP + BEAD_STEP * j) * u
                pts = ([d.get_center()]
                       + arc_points(c, CLUSTER_ANGLE[s], angle_of(entry - c),
                                    ORBIT_R, np.linalg.norm(entry - c), DEPART_DIR[(s, t)])
                       + [bead])
                anims.append(follow(d, pts))
        self.play(*anims, *extra, run_time=run_time)

    def merge(self, groups, run_time, extra=()):
        """Every travelling group walks round its target page into the target's cluster."""
        anims = []
        new_held = {}
        for t in PAGES:
            parts = [(s, groups[(s, t)]) for s in ARRIVE_ORDER[t]]
            n = sum(len(ds) for _, ds in parts)
            slots = slot_positions(t, n)
            c = NODE_POS[t]
            new_held[t] = []
            k = 0
            for s, dots in parts:
                a, b = link_ends(s, t)
                u = unit(b - a)
                exitp = b - LEAD_GAP * u
                for d in dots:
                    pts = ([d.get_center(), exitp]
                           + arc_points(c, angle_of(exitp - c), CLUSTER_ANGLE[t],
                                        np.linalg.norm(exitp - c), ORBIT_R, ARRIVE_DIR[(s, t)])
                           + [slots[k]])
                    anims.append(follow(d, pts))
                    new_held[t].append(d)
                    k += 1
        self.play(*anims, *extra, run_time=run_time)
        return new_held

    @staticmethod
    def split(held, flows):
        groups = {}
        for s in PAGES:
            k = 0
            for (s2, t) in SPLIT_ORDER[s]:
                n = flows[(s2, t)]
                groups[(s, t)] = held[s][k:k + n]
                k += n
            assert k == len(held[s])
        return groups

    def construct(self):
        self.caption = None

        # ---- the graph, exactly as scene 1 left it ----
        self.arrows = {}
        for s, t in LINKS:
            a, b = link_ends(s, t)
            self.arrows[(s, t)] = Arrow(a, b, buff=0, stroke_width=3, tip_length=0.2,
                                        color=GREY_B)
        nodes = VGroup()
        for p in PAGES:
            circ = Circle(radius=0.45, color=PAGE_COLOR[p], stroke_width=4)
            circ.set_fill(PAGE_COLOR[p], opacity=0.25).move_to(NODE_POS[p])
            letter = Text(p, font_size=32, color=WHITE).move_to(NODE_POS[p])
            nodes.add(VGroup(circ, letter))
        self.add(*self.arrows.values(), nodes)

        # ---- Beat 1: title, 24 dots ----
        title = Text("Importance flows along links", font_size=40, color=WHITE)
        title.move_to([0, TITLE_Y, 0])
        self.play(Write(title), run_time=1.5)
        self.wait(0.3)
        held = {p: [Dot(pos, radius=0.07, color=YELLOW) for pos in slot_positions(p, COUNTS0[p])]
                for p in PAGES}
        self.play(LaggedStart(*[AnimationGroup(*[FadeIn(d, scale=0.5) for d in held[p]])
                                for p in PAGES], lag_ratio=0.3), run_time=2.0)
        self.swap_caption("Start equal: every page holds 6 dots of importance.")
        self.wait(3.2)

        # ---- Beat 2: round 1, slowly ----
        self.swap_caption("Each page splits its dots evenly among its outgoing links.")
        self.wait(1.5)
        g1 = self.split(held, FLOWS1)
        d_links = [l for l in LINKS if l[0] == "D"]
        other_links = [l for l in LINKS if l[0] != "D"]
        self.play(*[self.arrows[l].animate.set_color(YELLOW) for l in d_links], run_time=0.5)
        self.travel([(s, t, g1[(s, t)]) for s, t in d_links], run_time=2.5)
        self.play(*[self.arrows[l].animate.set_color(YELLOW) for l in other_links], run_time=0.4)
        self.travel([(s, t, g1[(s, t)]) for s, t in other_links], run_time=3.0)
        held = self.merge(g1, run_time=1.2,
                          extra=[self.arrows[l].animate.set_color(GREY_B) for l in LINKS])
        assert {p: len(held[p]) for p in PAGES} == COUNTS1
        self.wait(1.5)

        # ---- Beat 3: the round-1 tally ----
        tally1, tshift = build_tally(tally_spec(FLOWS1, COUNTS1))
        self.play(LaggedStart(*[FadeIn(r) for r in tally1], lag_ratio=0.35), run_time=2.0)
        self.swap_caption("After round 1, B leads: it has the most links in.")
        self.play(*[d.animate(rate_func=there_and_back).scale(1.5) for d in held["B"]],
                  tally1[1].animate(rate_func=there_and_back).scale(1.2), run_time=1.0)
        self.wait(3.5)

        # ---- Beat 4: round 2, all at once ----
        self.swap_caption("Round 2: B hands all 11 dots to D. Now D leads.")
        self.wait(1.0)
        bd = self.arrows[("B", "D")]
        self.play(*[self.arrows[l].animate.set_color(YELLOW) for l in LINKS if l != ("B", "D")],
                  bd.animate.set_color(YELLOW).set_stroke(width=6), run_time=0.5)
        g2 = self.split(held, FLOWS2)
        self.travel([(s, t, g2[(s, t)]) for s, t in LINKS], run_time=3.0)
        held = self.merge(g2, run_time=1.2,
                          extra=[self.arrows[l].animate.set_color(GREY_B)
                                 for l in LINKS if l != ("B", "D")])
        assert {p: len(held[p]) for p in PAGES} == COUNTS2
        tally2, _ = build_tally(tally_spec(FLOWS2, COUNTS2), tshift)
        self.play(*[ReplacementTransform(a, b) for a, b in zip(tally1, tally2)],
                  bd.animate.set_color(GREY_B).set_stroke(width=3), run_time=1.5)
        self.wait(2.5)

        # ---- Beat 5: the general rule ----
        self.play(*[FadeOut(r) for r in tally2], run_time=0.7)
        formula = MathTex(r"\mathrm{PR}(p) = \sum_{q \to p} \frac{\mathrm{PR}(q)}{L(q)}",
                          font_size=40)
        d1 = Tex(r"$\mathrm{PR}(p)$: page $p$'s share of all the dots", font_size=28)
        d2 = Tex(r"$L(q)$: number of links out of page $q$", font_size=28)
        defs = VGroup(d1, d2).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        rule = VGroup(formula, defs).arrange(DOWN, buff=0.5)
        if rule.width > 6.0:
            rule.scale_to_fit_width(6.0)
        rule.move_to([3.6, 0.3, 0])
        self.play(FadeIn(rule), run_time=1.3)
        self.swap_caption("New score = the sum of shares sent in by linking pages.")
        self.wait(5.5)
