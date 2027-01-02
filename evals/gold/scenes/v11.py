from manim import *
import numpy as np

# ---------------------------------------------------------------------------
# Constants (style guide + scene 2 plan)
# ---------------------------------------------------------------------------
UNIT = 0.24          # units of height per way
BASE_Y = -2.4        # chart baseline
SPACING = 0.7        # distance between neighbouring sums
BAR_W = 0.6          # bar width
TICK_Y = -2.75
CAPTION_Y = -2.85
LAYER_COLORS = [BLUE_E, BLUE_C, BLUE_A, TEAL_E, TEAL_C, TEAL_A]
DIE_SIDE = 0.8
DIE_CENTER = np.array([5.6, 2.5, 0.0])


def sum_x(s):
    """Bar centre for sum s."""
    return -5.6 + SPACING * (s - 2)


# Two-dice counts, computed: ways to make s with two dice.
TWO = {}
for a in range(1, 7):
    for b in range(1, 7):
        TWO[a + b] = TWO.get(a + b, 0) + 1
# Three-dice counts: sum over third-die face k of two-dice count at s - k.
THREE = {s: sum(TWO.get(s - k, 0) for k in range(1, 7)) for s in range(3, 19)}

assert [TWO[s] for s in range(2, 13)] == [1, 2, 3, 4, 5, 6, 5, 4, 3, 2, 1]
assert [THREE[s] for s in range(3, 19)] == [
    1, 3, 6, 10, 15, 21, 25, 27, 27, 25, 21, 15, 10, 6, 3, 1
]
assert sum(THREE.values()) == 216

PIP_LAYOUTS = {
    1: [(0, 0)],
    2: [(-1, 1), (1, -1)],
    3: [(-1, 1), (0, 0), (1, -1)],
    4: [(-1, 1), (1, 1), (-1, -1), (1, -1)],
    5: [(-1, 1), (1, 1), (0, 0), (-1, -1), (1, -1)],
    6: [(-1, 1), (1, 1), (-1, 0), (1, 0), (-1, -1), (1, -1)],
}


def make_die_body(side, center):
    body = RoundedRectangle(
        corner_radius=0.1 * side,
        width=side,
        height=side,
        stroke_color=WHITE,
        stroke_width=3,
        fill_color=GREY_E,
        fill_opacity=1,
    )
    body.move_to(center)
    return body


def make_pips(face, side, center):
    off = 0.27 * side
    r = 0.075 * side
    return VGroup(
        *[
            Dot(point=center + np.array([dx * off, dy * off, 0.0]), radius=r, color=WHITE)
            for dx, dy in PIP_LAYOUTS[face]
        ]
    )


def make_bar(x, bottom, height, color):
    bar = Rectangle(
        width=BAR_W,
        height=height,
        stroke_width=0,
        fill_color=color,
        fill_opacity=1,
    )
    bar.move_to([x, bottom + height / 2, 0])
    return bar


def make_caption(text):
    cap = Text(text, font_size=30, color=WHITE)
    if cap.width > 13.0:
        cap.scale_to_fit_width(13.0)
    cap.move_to([0, CAPTION_Y, 0])
    return cap


def make_counter(text):
    c = Text(text, font_size=30, color=WHITE)
    c.move_to([-6.4 + c.width / 2, 2.6, 0])
    return c


def make_outline(s_lo, s_hi, top_ways, color):
    pad = 0.05
    left = sum_x(s_lo) - BAR_W / 2 - pad
    right = sum_x(s_hi) + BAR_W / 2 + pad
    bottom = BASE_Y - 0.06
    top = BASE_Y + top_ways * UNIT + 0.08
    box = Rectangle(
        width=right - left,
        height=top - bottom,
        stroke_color=color,
        stroke_width=4,
        fill_opacity=0,
    )
    box.move_to([(left + right) / 2, (bottom + top) / 2, 0])
    return box


class Part2(Scene):
    def construct(self):
        # ---------------- Beat 1: two-dice chart (about 7 s) ----------------
        title = Text("Adding a third die", font_size=40, color=WHITE)
        title.move_to([0, 3.4, 0])
        self.play(Write(title), run_time=1.2)

        baseline = Line([-6.0, BASE_Y, 0], [6.0, BASE_Y, 0], color=WHITE, stroke_width=2)
        ticks = VGroup(
            *[
                Text(str(s), font_size=22, color=WHITE).move_to([sum_x(s), TICK_Y, 0])
                for s in range(2, 19)
            ]
        )
        self.play(Create(baseline), FadeIn(ticks), run_time=1.0)

        bars2 = VGroup(
            *[make_bar(sum_x(s), BASE_Y, TWO[s] * UNIT, BLUE) for s in range(2, 13)]
        )
        self.play(
            LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars2], lag_ratio=0.1),
            run_time=1.5,
        )
        counter = make_counter("2 dice")
        self.play(FadeIn(counter), run_time=0.5)
        cap = make_caption("Two dice: number of ways to make each sum.")
        self.play(FadeIn(cap), run_time=0.5)
        self.wait(2.3)

        # ---------------- Beat 2: stack six shifted layers (about 15 s) ------
        die_body = make_die_body(DIE_SIDE, DIE_CENTER)
        pips = make_pips(1, DIE_SIDE, DIE_CENTER)
        self.play(FadeIn(die_body), FadeIn(pips), run_time=0.6)
        self.play(
            bars2.animate.set_fill(BLUE_E, opacity=1).shift(RIGHT * SPACING),
            run_time=1.0,
        )
        self.play(FadeOut(cap), run_time=0.3)
        cap1 = make_caption("Third die shows 1: every sum goes up by 1.")
        self.play(FadeIn(cap1), run_time=0.4)
        self.wait(2.5)

        # stack height (in ways) already used at each three-dice sum
        stacked = {s: 0 for s in range(3, 19)}
        for s2 in range(2, 13):
            stacked[s2 + 1] += TWO[s2]
        layers = [bars2]

        cap2 = make_caption("Each face adds the same triangle, shifted one step further.")
        for k in range(2, 7):
            layer = VGroup()
            for s2 in range(2, 13):
                s = s2 + k
                h = TWO[s2] * UNIT
                bottom = BASE_Y + stacked[s] * UNIT
                layer.add(make_bar(sum_x(s), bottom, h, LAYER_COLORS[k - 1]))
                stacked[s] += TWO[s2]

            new_pips = make_pips(k, DIE_SIDE, DIE_CENTER)
            first = [FadeOut(pips), FadeIn(new_pips)]
            if k == 2:
                first.append(FadeOut(cap1))
            self.play(*first, run_time=0.4)
            pips = new_pips

            grow = [LaggedStart(*[GrowFromEdge(b, DOWN) for b in layer], lag_ratio=0.05)]
            if k == 2:
                grow.append(FadeIn(cap2))
            self.play(*grow, run_time=1.1)
            layers.append(layer)
            self.wait(0.5)

        assert all(stacked[s] == THREE[s] for s in range(3, 19))
        self.wait(0.6)

        # ---------------- Beat 3: middle vs edge (about 9 s) ----------------
        green_box = make_outline(10, 11, THREE[10], GREEN)
        red3 = make_outline(3, 3, THREE[3], RED)
        red18 = make_outline(18, 18, THREE[18], RED)

        self.play(FadeOut(cap2), run_time=0.3)
        cap3 = make_caption("Middle sums collect from all six copies. Edge sums, from one.")
        self.play(Create(green_box), FadeIn(cap3), run_time=1.0)
        self.wait(2.2)
        self.play(Create(red3), Create(red18), run_time=0.8)
        self.wait(4.5)

        # ---------------- Beat 4: three dice as one chart (about 9 s) -------
        self.play(
            FadeOut(green_box),
            FadeOut(red3),
            FadeOut(red18),
            FadeOut(die_body),
            FadeOut(pips),
            run_time=0.6,
        )

        all_pieces = VGroup(*layers)
        bars3 = VGroup(
            *[make_bar(sum_x(s), BASE_Y, THREE[s] * UNIT, BLUE) for s in range(3, 19)]
        )
        counter3 = make_counter("3 dice")
        self.play(
            all_pieces.animate.set_fill(BLUE, opacity=1),
            FadeIn(bars3),
            ReplacementTransform(counter, counter3),
            run_time=1.0,
        )
        self.remove(all_pieces)

        lbl10 = Text("27", font_size=26, color=WHITE).next_to(bars3[10 - 3], UP, buff=0.15)
        lbl11 = Text("27", font_size=26, color=WHITE).next_to(bars3[11 - 3], UP, buff=0.15)
        self.play(FadeIn(lbl10), FadeIn(lbl11), run_time=0.6)

        pts = [np.array([sum_x(s), BASE_Y + THREE[s] * UNIT, 0.0]) for s in range(3, 19)]
        trace = VMobject(stroke_color=WHITE, stroke_width=2)
        trace.set_points_as_corners(pts)
        self.play(Create(trace), run_time=1.5)

        self.play(FadeOut(cap3), run_time=0.3)
        cap4 = make_caption("Three dice: 216 rolls, and the sharp peak has rounded off.")
        self.play(FadeIn(cap4), run_time=0.4)
        self.wait(4.0)

        self.play(FadeOut(Group(*self.mobjects)), run_time=0.5)
