from manim import *
import numpy as np

# ---------------------------------------------------------------- constants
MEMBRANE_FILL = "#3A3A3A"
CAPTION_Y = -3.3
BAND_Y = 0.4            # centre line of the membrane band
BAND_H = 0.7
ION_R = 0.09

# Fixed scattered ion positions (hand-checked: >= 0.3 apart, clear of the band,
# the labels, the channels, the charge marks and the leak path).
OUT_ORANGE = [
    (-6.2, 2.4), (-6.1, 1.55), (-5.5, 2.2), (-5.2, 1.4), (-4.7, 1.95),
    (-4.1, 2.4), (-3.75, 1.5), (-3.0, 2.0), (-2.3, 1.4), (-1.75, 2.3),
    (-0.8, 2.1), (-0.3, 1.45), (0.2, 2.3), (1.55, 2.4),
]
OUT_BLUE = [(-1.4, 1.55)]
IN_BLUE = [
    (-6.0, -0.75), (-5.6, -1.45), (-4.75, -1.7), (-4.1, -1.35), (-3.0, -1.2),
    (-3.5, -1.8), (-1.95, -0.75), (-1.4, -1.5), (-0.9, -0.65), (-0.3, -1.05),
    (0.55, -0.85), (1.3, -1.15), (0.4, -1.7), (1.55, -1.75),
]
IN_ORANGE = [(-5.1, -0.8), (-0.6, -1.75)]

GAP_X = 0.9                                   # always-open leak gap
LEAK_SETTLE = [(0.5, 1.6), (1.3, 1.9)]        # where the leaked K+ end up
MARK_X = [-6.2, -5.0, -3.0, -1.0, 0.1, 1.7]   # charge marks along the band


def _check_layout():
    assert len(OUT_ORANGE) == 14 and len(OUT_BLUE) == 1
    assert len(IN_BLUE) == 14 and len(IN_ORANGE) == 2
    for pts in (OUT_ORANGE + OUT_BLUE + LEAK_SETTLE, IN_BLUE + IN_ORANGE):
        for i in range(len(pts)):
            for j in range(i + 1, len(pts)):
                d = np.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1])
                assert d >= 0.3, (pts[i], pts[j])


def unit(deg):
    a = np.deg2rad(deg)
    return np.array([np.cos(a), np.sin(a), 0.0])


def caption(*lines, color=WHITE):
    """One caption of one or two centred lines.  Each line is a list of
    pieces; a piece is a string or a (string, colour) pair."""
    rows = VGroup()
    for pieces in lines:
        strings = [p if isinstance(p, str) else p[0] for p in pieces]
        row = Tex(*strings, font_size=44, color=color)
        for part, p in zip(row, pieces):
            if not isinstance(p, str):
                part.set_color(p[1])
        rows.add(row)
    rows.arrange(DOWN, buff=0.16)
    if rows.width > 12.6:
        rows.scale_to_fit_width(12.6)
    rows.move_to([0, CAPTION_Y, 0])
    return rows


def ion(p, colour):
    return Dot([p[0], p[1], 0], radius=ION_R, color=colour).set_z_index(5)


def make_channel(cx, colour, plug=False):
    """A CLOSED gated channel standing across the band at x = cx."""
    pore = Rectangle(
        width=0.36, height=BAND_H, stroke_width=0,
        fill_color=BLACK, fill_opacity=1,
    ).move_to([cx, BAND_Y, 0]).set_z_index(2)
    left = RoundedRectangle(
        width=0.28, height=1.0, corner_radius=0.1,
        stroke_color=BLACK, stroke_width=2,
        fill_color=colour, fill_opacity=1,
    ).move_to([cx - 0.14, BAND_Y, 0]).set_z_index(3)
    right = left.copy().move_to([cx + 0.14, BAND_Y, 0])
    parts = VGroup(pore, left, right)
    if plug:
        hinge = np.array([cx + 0.14, BAND_Y - 0.5, 0.0])
        stem = Line(hinge, hinge + 0.3 * DOWN, color=colour, stroke_width=4).set_z_index(3)
        ball = Dot(hinge + 0.3 * DOWN, radius=0.12, color=colour).set_z_index(3)
        parts.add(stem, ball)
    return parts


def nearest(dots, p):
    q = np.array([p[0], p[1], 0.0])
    return min(dots, key=lambda d: np.linalg.norm(d.get_center() - q))


class Part1(Scene):
    def construct(self):
        _check_layout()

        # ============ Beat 1: a neuron, and the spike running down its axon
        title = Tex("How does a neuron fire?", font_size=60).move_to([0, 3.4, 0])

        soma_c = np.array([-5.0, 0.5, 0.0])
        soma = Circle(radius=0.6, color=WHITE, stroke_width=4)
        soma.set_fill(MEMBRANE_FILL, opacity=1).move_to(soma_c).set_z_index(1)
        dendrites = VGroup(*[
            Line(soma_c + 0.6 * unit(a), soma_c + 1.5 * unit(a), color=WHITE, stroke_width=4)
            for a in (120, 150, 180, 210, 240)
        ])
        axon_a = np.array([-4.4, 0.5, 0.0])
        axon_b = np.array([4.6, 0.5, 0.0])
        axon = Line(axon_a, axon_b, color=WHITE, stroke_width=6)
        branches = VGroup()
        tips = VGroup()
        for a in (30, 0, -30):
            end = axon_b + 0.8 * unit(a)
            branches.add(Line(axon_b, end, color=WHITE, stroke_width=4))
            tips.add(Dot(end, radius=0.07, color=WHITE))
        neuron = VGroup(soma, dendrites, axon, branches, tips)

        lab_body = Tex("cell body", font_size=36).move_to([-4.2, 1.6, 0])
        lab_axon = Tex("axon", font_size=36).move_to([0, -0.1, 0])

        self.play(
            FadeIn(title),
            Create(soma),
            LaggedStart(*[Create(d) for d in dendrites], lag_ratio=0.15),
            run_time=1.0,
        )
        self.play(Create(axon), run_time=0.7)
        self.play(
            *[Create(b) for b in branches],
            FadeIn(tips), FadeIn(lab_body), FadeIn(lab_axon),
            run_time=0.6,
        )
        self.wait(0.3)

        def make_spike():
            halo = Circle(radius=0.3, stroke_width=0, fill_color=YELLOW, fill_opacity=0.25)
            core = Dot(radius=0.16, color=YELLOW)
            return VGroup(halo, core).move_to(axon_a).set_z_index(3)

        cap1 = caption(
            ["A neuron fires by sending a brief"],
            ["electrical spike down its axon."],
        )

        # first run, left (cell body) to right (branched end); caption fades in
        spike = make_spike()
        self.play(FadeIn(spike, scale=0.5), run_time=0.3)
        self.play(
            spike.animate(rate_func=linear).move_to(axon_b),
            FadeIn(cap1),
            run_time=1.5,
        )
        self.play(FadeOut(spike), run_time=0.3)

        # second run, same direction
        spike2 = make_spike()
        self.play(FadeIn(spike2, scale=0.5), run_time=0.3)
        self.play(spike2.animate(rate_func=linear).move_to(axon_b), run_time=1.5)
        self.play(FadeOut(spike2), run_time=0.3)
        self.wait(2.0)

        # ============ Beat 2: zoom into a patch of membrane; the ion gradients
        square = Square(side_length=0.5, color=WHITE, stroke_width=3).move_to([0, 0.5, 0])
        self.play(Create(square), run_time=0.5)
        self.wait(0.4)

        band = Rectangle(
            width=8.8, height=BAND_H,
            stroke_color=GREY_B, stroke_width=2,
            fill_color=MEMBRANE_FILL, fill_opacity=1,
        ).move_to([-2.2, BAND_Y, 0])
        self.play(
            FadeOut(title), FadeOut(neuron), FadeOut(lab_body), FadeOut(lab_axon),
            FadeOut(cap1),
            ReplacementTransform(square, band),
            run_time=1.5,
        )

        lab_out = Tex("outside", font_size=30, color=GREY_A).move_to([-5.9, 3.0, 0])
        lab_in = Tex("inside", font_size=30, color=GREY_A).move_to([-5.9, -2.35, 0])

        out_orange = [ion(p, ORANGE) for p in OUT_ORANGE]
        out_blue = [ion(p, BLUE) for p in OUT_BLUE]
        in_blue = [ion(p, BLUE) for p in IN_BLUE]
        in_orange = [ion(p, ORANGE) for p in IN_ORANGE]
        all_ions = sorted(
            out_orange + out_blue + in_blue + in_orange, key=lambda d: d.get_x()
        )

        na_dot = nearest(out_orange, (-3.0, 2.0))
        k_dot = nearest(in_blue, (-3.0, -1.2))
        lab_na = Tex("Na$^+$", font_size=36, color=ORANGE).next_to(na_dot, RIGHT, buff=0.12)
        lab_k = Tex("K$^+$", font_size=36, color=BLUE).next_to(k_dot, RIGHT, buff=0.12)

        cap2 = caption(
            ["Pumps keep ", ("Na$^+$", ORANGE), " crowded outside"],
            ["and ", ("K$^+$", BLUE), " crowded inside."],
        )

        self.play(FadeIn(lab_out), FadeIn(lab_in), run_time=0.5)
        self.play(
            LaggedStart(*[FadeIn(d, scale=0.5) for d in all_ions], lag_ratio=0.04),
            FadeIn(cap2),
            run_time=1.3,
        )
        self.play(FadeIn(lab_na), FadeIn(lab_k), run_time=0.6)
        self.wait(3.3)

        # ============ Beat 3: K+ leaks out, the inside rests at -70 mV
        cap3 = caption(
            ["A little ", ("K$^+$", BLUE), " leaks out, so the inside"],
            ["rests at $-70$ mV."],
        )
        gap = VGroup(
            Rectangle(
                width=0.3, height=BAND_H,
                stroke_color=BLACK, stroke_width=2,
                fill_color=BLACK, fill_opacity=1,
            ).move_to([GAP_X, BAND_Y, 0]),
            Line([GAP_X - 0.15, BAND_Y - 0.35, 0], [GAP_X - 0.15, BAND_Y + 0.35, 0],
                 color=GREY_B, stroke_width=2),
            Line([GAP_X + 0.15, BAND_Y - 0.35, 0], [GAP_X + 0.15, BAND_Y + 0.35, 0],
                 color=GREY_B, stroke_width=2),
        ).set_z_index(1)

        self.play(FadeOut(cap2), run_time=0.4)
        self.play(FadeIn(gap), FadeIn(cap3), run_time=0.6)

        plus_marks = [MathTex("+", font_size=30).move_to([x, 0.95, 0]) for x in MARK_X]
        minus_marks = [MathTex("-", font_size=30).move_to([x, -0.15, 0]) for x in MARK_X]

        # the two BLUE dots nearest the gap's inside mouth leak out, one by one
        mouth = np.array([GAP_X, BAND_Y - 0.35, 0.0])
        leakers = sorted(in_blue, key=lambda d: np.linalg.norm(d.get_center() - mouth))[:2]
        mark_sets = [(3, 4, 5), (0, 1, 2)]   # marks nearest the gap come first
        for dot, settle, idx in zip(leakers, LEAK_SETTLE, mark_sets):
            self.play(dot.animate.move_to([GAP_X, -0.3, 0]), run_time=0.5)
            self.play(
                dot.animate(rate_func=linear).move_to([GAP_X, 1.1, 0]),
                *[FadeIn(plus_marks[i]) for i in idx],
                *[FadeIn(minus_marks[i]) for i in idx],
                run_time=0.8,
            )
            self.play(dot.animate.move_to([settle[0], settle[1], 0]), run_time=0.5)

        # voltmeter: outside probe above the band, inside probe below it
        meter_box = RoundedRectangle(
            width=2.6, height=1.1, corner_radius=0.15, color=WHITE, stroke_width=3,
        ).move_to([4.9, 0.4, 0])
        reading = Tex("$-70$ mV", font_size=48, color=YELLOW).move_to(meter_box.get_center())
        wire_out = VMobject(color=GREY_B, stroke_width=3).set_points_as_corners(
            [[3.6, 0.7, 0], [2.6, 0.7, 0], [2.6, 1.3, 0], [2.0, 1.3, 0]]
        )
        wire_in = VMobject(color=GREY_B, stroke_width=3).set_points_as_corners(
            [[3.6, 0.1, 0], [2.6, 0.1, 0], [2.6, -0.5, 0], [2.0, -0.5, 0]]
        )
        probe_out = Dot([2.0, 1.3, 0], radius=0.07, color=GREY_B)
        probe_in = Dot([2.0, -0.5, 0], radius=0.07, color=GREY_B)

        self.play(
            Create(meter_box), Create(wire_out), Create(wire_in),
            FadeIn(probe_out), FadeIn(probe_in),
            run_time=0.9,
        )
        self.play(FadeIn(reading), run_time=0.5)
        self.wait(2.4)

        # ============ Beat 4: the gated channels, shut
        cap4 = caption(
            ["Gated channels for ", ("Na$^+$", ORANGE), " and ", ("K$^+$", BLUE), " sit in"],
            ["the membrane, shut. For now."],
            color=YELLOW,
        )
        na_c = np.array([-4.0, BAND_Y, 0.0])
        k_c = np.array([-2.2, BAND_Y, 0.0])
        na_ch = make_channel(na_c[0], ORANGE, plug=True)
        k_ch = make_channel(k_c[0], BLUE, plug=False)

        lab_na_ch = Tex("Na$^+$", " channel", font_size=30)
        lab_na_ch[0].set_color(ORANGE)
        lab_na_ch.move_to([0, BAND_Y, 0]).align_to(np.array([-4.6, 0, 0]), RIGHT)
        lab_na_ch.set_z_index(4)
        lab_k_ch = Tex("K$^+$", " channel", font_size=30)
        lab_k_ch[0].set_color(BLUE)
        lab_k_ch.move_to([0, BAND_Y, 0]).align_to(np.array([-1.6, 0, 0]), LEFT)
        lab_k_ch.set_z_index(4)

        self.play(FadeOut(lab_na), FadeOut(lab_k), FadeOut(cap3), run_time=0.5)
        self.play(FadeIn(na_ch), FadeIn(k_ch), FadeIn(cap4), run_time=0.8)
        # each channel pulses once as its label appears (scale only: colours stay)
        self.play(
            FadeIn(lab_na_ch),
            na_ch.animate(rate_func=there_and_back).scale(1.15, about_point=na_c),
            run_time=0.8,
        )
        self.play(
            FadeIn(lab_k_ch),
            k_ch.animate(rate_func=there_and_back).scale(1.15, about_point=k_c),
            run_time=0.8,
        )
        self.wait(4.8)
