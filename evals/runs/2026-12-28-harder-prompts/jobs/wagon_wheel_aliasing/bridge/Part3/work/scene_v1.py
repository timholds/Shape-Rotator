from manim import *
import numpy as np

# ---------------------------------------------------------------------------
# Layout constants (style guide)
# ---------------------------------------------------------------------------
CENTER = np.array([-3.6, 0.3, 0.0])   # wheel centre
R = 1.9                                # wheel radius
GAP = 360 / 5                          # spoke gap = 72 degrees
FRAME0 = [90, 162, 234, 306, 18]       # frame-0 spoke angles (Manim degrees)
ARC_R = R + 0.3                        # turn-arc radius
COL_X = 0.6                            # right-column left edge


def polar(r, deg, c=CENTER):
    a = deg * DEGREES
    return c + r * np.array([np.cos(a), np.sin(a), 0.0])


def make_spokes(angles, color=WHITE, opacity=1.0, width=6):
    return VGroup(*[
        Line(CENTER, polar(R, a)).set_stroke(color, width=width, opacity=opacity)
        for a in angles
    ])


def make_caption(s):
    cap = Text(s, font_size=30, color=WHITE)
    if cap.width > 13.0:
        cap.scale_to_fit_width(13.0)
    cap.move_to([0, -3.3, 0])
    return cap


def left_at(mob, x, y):
    mob.move_to([x + mob.width / 2, y, 0])
    return mob


def turn_arc(start_deg, sweep_deg, color, radius=ARC_R):
    arc = Arc(radius=radius, start_angle=start_deg * DEGREES,
              angle=sweep_deg * DEGREES, arc_center=CENTER)
    arc.set_stroke(color, width=6)
    arc.add_tip(tip_length=0.15, tip_width=0.15)
    return arc


def nearest_multiple(t):
    return GAP * round(t / GAP)


def deg_str(v, signed=False):
    v = int(round(v))
    if signed and v > 0:
        return rf"+{v}^\circ"
    return rf"{v}^\circ"


class Part3(Scene):
    def construct(self):
        # ------------------------------------------------------------------
        # Beat 1: the wheel looks the same every 72 degrees
        # ------------------------------------------------------------------
        title = Text("Only the leftover shows", font_size=40, color=WHITE)
        title.move_to([0, 3.4, 0])

        tyre = Circle(radius=R).move_to(CENTER)
        tyre.set_stroke(GREY_B, width=8).set_fill(BLACK, opacity=1)
        tyre.set_z_index(0)
        spokes = make_spokes(FRAME0).set_z_index(2)
        hub = Dot(CENTER, radius=0.12, color=WHITE).set_z_index(3)
        wheel = VGroup(tyre, spokes, hub)

        gap_arc = Arc(radius=1.0, start_angle=90 * DEGREES, angle=GAP * DEGREES,
                      arc_center=CENTER)
        gap_arc.set_stroke(GREEN, width=5).set_z_index(1)

        lbl72 = Text(f"{int(GAP)}°", font_size=26, color=GREEN).set_z_index(4)
        r = 1.35
        while True:
            lbl72.move_to(polar(r, 126))
            dmin = min(np.linalg.norm(lbl72.get_corner(v) - CENTER)
                       for v in (UL, UR, DL, DR))
            if dmin >= 1.0 + 0.15 or r > 1.6:
                break
            r += 0.01

        formula = MathTex(r"360^\circ \div 5 = 72^\circ", font_size=40, color=GREEN)
        formula.move_to([3.2, 1.6, 0])

        cap1 = make_caption("Five identical spokes: the wheel looks the same every 72°.")

        self.play(Write(title), run_time=1.2)
        self.play(FadeIn(wheel), run_time=0.8)
        self.play(FadeIn(cap1), run_time=0.6)
        self.play(Create(gap_arc), FadeIn(lbl72), run_time=0.8)
        self.play(Write(formula), run_time=1.0)
        self.wait(3.6)

        # ------------------------------------------------------------------
        # Beat 2: turn exactly 72 degrees -> frozen
        # ------------------------------------------------------------------
        ghost = make_spokes(FRAME0, color=GREY_C, opacity=0.4).set_z_index(1)
        true72 = left_at(Text(f"true turn: {int(GAP)}° per frame", font_size=26,
                              color=YELLOW), COL_X, 1.6)
        seen0 = left_at(Text("seen: 0° (frozen)", font_size=26, color=RED), COL_X, 0.9)
        cap2 = make_caption("Turn exactly 72° each frame, and the video looks frozen.")

        self.play(FadeOut(gap_arc), FadeOut(lbl72), FadeOut(formula), FadeOut(cap1),
                  run_time=0.8)
        self.add(ghost)
        self.play(FadeIn(cap2), FadeIn(true72), run_time=0.8)
        self.wait(0.6)
        self.play(Rotate(spokes, angle=-GAP * DEGREES, about_point=CENTER), run_time=2.0)
        self.play(FadeIn(seen0), run_time=0.6)
        self.wait(4.2)

        # ------------------------------------------------------------------
        # Beat 3: turn 80 degrees -> 8 degrees forward
        # ------------------------------------------------------------------
        true_turn = 80
        seen_turn = true_turn - nearest_multiple(true_turn)   # = 8
        true80 = left_at(Text(f"true turn: {true_turn}° per frame", font_size=26,
                              color=YELLOW), COL_X, 1.6)
        seen8 = left_at(Text(f"seen: {int(seen_turn)}° forward", font_size=26,
                             color=RED), COL_X, 0.9)
        cap3 = make_caption("Turn 80°: that's 8° past a gap, so it looks 8° forward.")

        # forward = clockwise = negative Manim angle
        red_arcs = VGroup(*[turn_arc(a, -seen_turn, RED) for a in FRAME0]).set_z_index(4)
        lbl8 = Text(f"{int(seen_turn)}°", font_size=26, color=RED).set_z_index(4)
        lbl8.move_to(polar(ARC_R + 0.35, 90 - seen_turn / 2))
        limit_top = title.get_bottom()[1] - 0.18
        if lbl8.get_top()[1] > limit_top:
            lbl8.shift(DOWN * (lbl8.get_top()[1] - limit_top))

        self.play(FadeOut(cap2), run_time=0.5)
        self.play(FadeIn(cap3), run_time=0.5)
        self.wait(0.3)
        self.play(Rotate(spokes, angle=-(true_turn - GAP) * DEGREES, about_point=CENTER),
                  ReplacementTransform(true72, true80), run_time=1.0)
        self.wait(0.4)
        self.play(*[Create(a) for a in red_arcs], FadeIn(lbl8), run_time=1.0)
        self.wait(0.4)
        self.play(FadeOut(seen0), run_time=0.4)
        self.play(FadeIn(seen8), run_time=0.4)
        self.wait(5.1)

        # ------------------------------------------------------------------
        # Beat 4: the rule and the table
        # ------------------------------------------------------------------
        rule = MathTex(r"\text{seen}", r"=", r"\text{true}", r"-", r"(",
                       r"\text{nearest multiple of }72^\circ", r")", font_size=30)
        rule[0].set_color(RED)
        rule[2].set_color(YELLOW)
        rule[5].set_color(GREEN)
        if rule.width > 7.0:
            rule.scale_to_fit_width(7.0)
        rule.move_to([3.2, 1.8, 0])

        rows = VGroup()
        for t, y in zip([30, 60, 72, 80], [0.9, 0.3, -0.3, -0.9]):
            m = nearest_multiple(t)
            s = t - m
            word = "forward" if s > 0 else ("backward" if s < 0 else "frozen")
            row = MathTex(deg_str(t), r"-", deg_str(m), r"=", deg_str(s, signed=True),
                          r"\quad \text{" + word + "}", font_size=30)
            row[0].set_color(YELLOW)
            row[2].set_color(GREEN)
            row[4].set_color(RED)
            row[5].set_color(RED)
            eq = row[3].get_center()
            row.shift(np.array([-eq[0], y - eq[1], 0]))
            rows.add(row)
        rows.shift(RIGHT * (3.2 - rows.get_center()[0]))

        cap4 = make_caption("Only the leftover shows: the eye assumes the smallest move.")

        self.play(FadeOut(red_arcs), FadeOut(lbl8), FadeOut(true80), FadeOut(seen8),
                  FadeOut(cap3), run_time=0.8)
        self.play(Write(rule), FadeIn(cap4), run_time=1.5)
        for row in rows:
            self.play(FadeIn(row), run_time=0.6)
        self.wait(6.3)
