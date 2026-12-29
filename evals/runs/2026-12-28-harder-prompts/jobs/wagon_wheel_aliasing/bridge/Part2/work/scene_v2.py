from manim import *
import numpy as np

# ---------------------------------------------------------------- constants
WC = np.array([-2.6, 0.0, 0.0])      # wheel centre
R = 2.2                              # wheel radius
ARC_R = R + 0.3                      # turn-arc radius
LABEL_R = 2.85                       # radius for arc labels
FRAME0 = [90, 162, 234, 306, 18]     # frame-0 spoke angles (degrees, Manim)
STEP = -60                           # true turn per frame (clockwise)
GAP = 360 / 5                        # spoke gap = 72
SEEN = STEP + GAP                    # +12 (counterclockwise)
COL_X = 0.8                          # right column left edge
SUM_SIZE = 36                        # MathTex size of the per-second lines


def polar(r, deg, centre=WC):
    a = deg * DEGREES
    return centre + r * np.array([np.cos(a), np.sin(a), 0.0])


def make_spokes(offset_deg=0.0, yellow_idx=None, color=WHITE,
                opacity=1.0, z=2):
    g = VGroup()
    for i, a in enumerate(FRAME0):
        ln = Line(WC, polar(R, a + offset_deg), stroke_width=6)
        c = YELLOW if yellow_idx == i else color
        ln.set_stroke(color=c, width=6, opacity=opacity)
        g.add(ln)
    g.set_z_index(z)
    return g


def turn_arc(start_deg, sweep_deg, color, r=ARC_R, width=6,
             tip_len=0.17, tip_w=0.2):
    """Arc around the wheel centre with an arrow tip at the end of motion."""
    g = VGroup()
    sweep = sweep_deg * DEGREES
    if abs(sweep) < 1e-6:
        return g
    a0 = start_deg * DEGREES
    a1 = a0 + sweep
    s = 1.0 if sweep > 0 else -1.0
    arc_len = abs(sweep) * r
    L = min(tip_len, arc_len)
    W = tip_w * L / tip_len
    body = sweep - s * L / r
    if abs(body) * r > 0.01:
        g.add(Arc(radius=r, start_angle=a0, angle=body, arc_center=WC,
                  stroke_width=width, color=color))
    if L > 0.005:
        P = WC + r * np.array([np.cos(a1), np.sin(a1), 0.0])
        d = s * np.array([-np.sin(a1), np.cos(a1), 0.0])
        n = np.array([-d[1], d[0], 0.0])
        base = P - L * d
        g.add(Polygon(P, base + n * W / 2, base - n * W / 2,
                      stroke_width=0, fill_color=color, fill_opacity=1))
    return g


def make_caption(s):
    t = Text(s, font_size=30, color=WHITE)
    if t.width > 13.0:
        t.scale_to_fit_width(13.0)
    t.move_to([0, -3.3, 0])
    return t


def make_counter(k):
    t = Text(f"frame {k}", font_size=30, color=BLUE_B)
    t.move_to([0, 3.4, 0])
    t.shift(RIGHT * (-6.6 - t.get_left()[0]))
    return t


def left_at(m, x, y):
    m.move_to([0, y, 0])
    m.shift(RIGHT * (x - m.get_left()[0]))
    return m


class Part2(Scene):
    def construct(self):
        # ---------------------------------------------------------- helpers
        self.caption = None
        self.counter = None

        def new_caption(s, fade_in=0.5):
            if self.caption is not None:
                self.play(FadeOut(self.caption), run_time=0.4)
            self.caption = make_caption(s)
            self.play(FadeIn(self.caption), run_time=fade_in)

        def set_counter(k):
            c = make_counter(k)
            if self.counter is not None:
                self.remove(self.counter)
            self.add(c)
            self.counter = c

        def set_spokes(offset_deg, yellow_idx=None):
            new = make_spokes(offset_deg, yellow_idx)
            self.remove(self.spokes)
            self.add(new)
            self.spokes = new

        def flash():
            sq = Square(side_length=5.4, stroke_color=BLUE_B,
                        stroke_width=6).move_to(WC)
            self.add(sq)
            self.play(FadeOut(sq), run_time=0.4)

        # ---------------------------------------------------------- beat 1 (7 s)
        title = Text("Between the frames", font_size=40, color=WHITE)
        title.move_to([0, 3.4, 0])
        self.play(Write(title), run_time=1.0)

        tyre = Circle(radius=R, stroke_color=GREY_B, stroke_width=8,
                      fill_color=BLACK, fill_opacity=1).move_to(WC)
        tyre.set_z_index(0)
        self.spokes = make_spokes(0)
        hub = Dot(WC, radius=0.12, color=WHITE).set_z_index(3)
        counter0 = make_counter(0)
        self.play(FadeIn(tyre), FadeIn(self.spokes), FadeIn(hub),
                  FadeIn(counter0), run_time=1.0)
        self.counter = counter0
        flash()

        # caption first, so the snapshot idea is stated from t = 2.4 s on
        new_caption("A video is a series of snapshots: 30 every second.")
        self.wait(0.6)
        formula = MathTex(r"1\ \text{frame every}\ \frac{1}{30}\ \text{s}",
                          font_size=36, color=BLUE_B)
        left_at(formula, COL_X, 1.6)
        self.play(FadeIn(formula), run_time=0.8)
        self.wait(2.7)

        # ---------------------------------------------------------- beat 2 (9 s)
        self.play(self.spokes[0].animate.set_color(YELLOW), run_time=0.5)
        new_caption("Track one spoke (yellow): between frames it turns 60° clockwise.")
        self.wait(0.6)

        t2 = ValueTracker(0.0)
        arc60 = always_redraw(lambda: turn_arc(90, t2.get_value(), YELLOW))
        self.add(arc60)
        self.play(Rotate(self.spokes, angle=STEP * DEGREES, about_point=WC),
                  t2.animate.set_value(STEP),
                  run_time=2.5, rate_func=smooth)
        arc60.clear_updaters()
        lab60 = Text("60°", font_size=26, color=YELLOW)
        lab60.move_to(polar(LABEL_R, 90 + STEP / 2))
        self.play(FadeIn(lab60), run_time=0.5)
        self.wait(1.0)
        set_counter(1)
        flash()
        self.wait(2.6)

        # ---------------------------------------------------------- beat 3 (7 s)
        self.play(FadeOut(arc60), FadeOut(lab60), FadeOut(formula),
                  FadeOut(self.caption),
                  self.spokes[0].animate.set_color(WHITE), run_time=0.8)
        self.caption = None

        ghost = make_spokes(0, color=GREY_C, opacity=0.4, z=1)

        def legend_row(y, color, opacity, label):
            ln = Line([COL_X, y, 0], [COL_X + 0.6, y, 0])
            ln.set_stroke(color=color, width=6, opacity=opacity)
            tx = Text(label, font_size=26, color=color)
            tx.next_to(ln, RIGHT, buff=0.2)
            return VGroup(ln, tx)

        legend = VGroup(
            legend_row(1.6, GREY_C, 0.4, "previous frame"),
            legend_row(1.0, WHITE, 1.0, "this frame"),
        )
        self.play(FadeIn(ghost), FadeIn(legend), run_time=1.0)
        self.wait(0.5)
        new_caption("But real spokes all look alike, so which is which?")
        self.wait(4.2)

        # ---------------------------------------------------------- beat 4 (8 s)
        self.play(FadeOut(self.caption), run_time=0.4)
        self.caption = None
        t4 = ValueTracker(0.0)
        red_arcs = always_redraw(lambda: VGroup(
            *[turn_arc(a, t4.get_value(), RED) for a in FRAME0]))
        self.add(red_arcs)
        self.play(t4.animate.set_value(SEEN), run_time=1.5, rate_func=smooth)
        red_arcs.clear_updaters()
        lab12 = Text("12°", font_size=26, color=RED)
        lab12.move_to(polar(LABEL_R, 90 + SEEN / 2))
        self.play(FadeIn(lab12), run_time=0.5)
        new_caption("The eye matches each spoke to the nearest one: 12° backwards.")
        self.wait(5.1)

        # ---------------------------------------------------------- beat 5 (8 s)
        self.play(FadeOut(ghost), FadeOut(red_arcs), FadeOut(lab12),
                  FadeOut(legend), FadeOut(self.caption), run_time=0.8)
        self.caption = None
        set_spokes(0)
        set_counter(0)
        self.wait(0.4)
        new_caption("Frame after frame, the wheel seems to creep backwards.")
        self.wait(0.8)
        for k in range(1, 7):
            set_spokes(STEP * k)
            set_counter(k)
            self.wait(0.6)
        seen_txt = Text("Seen: 12° backward per frame", font_size=26, color=RED)
        left_at(seen_txt, COL_X, 0.6)
        self.play(FadeIn(seen_txt), run_time=0.6)
        self.wait(1.5)

        # ---------------------------------------------------------- beat 6 (8 s)
        self.play(FadeOut(self.caption), run_time=0.4)
        self.caption = None
        set_spokes(0)
        set_counter(0)
        self.play(self.spokes[0].animate.set_color(YELLOW), run_time=0.5)
        new_caption("Really, every spoke leaps 60° forward each frame.")
        self.wait(0.8)
        for k in range(1, 7):
            set_spokes(STEP * k, yellow_idx=0)
            set_counter(k)
            self.wait(0.6)
        real_txt = Text("Real: 60° forward per frame", font_size=26, color=YELLOW)
        left_at(real_txt, COL_X, 1.4)
        self.play(FadeIn(real_txt), run_time=0.6)
        self.wait(1.6)

        # ---------------------------------------------------------- beat 7 (8 s)
        self.play(FadeOut(self.counter), FadeOut(self.caption), run_time=0.5)
        self.caption = None
        real_deg = -STEP                    # 60
        fps = 30
        real_ps = real_deg * fps            # 1800
        real_turns = real_ps // 360         # 5
        seen_deg = SEEN                     # 12
        seen_ps = seen_deg * fps            # 360
        seen_turns = seen_ps // 360         # 1
        r1 = MathTex(r"\text{Real: } %d^\circ \times %d = %d^\circ\text{/s}"
                     % (real_deg, fps, real_ps), font_size=SUM_SIZE, color=YELLOW)
        r2 = MathTex(r"= %d\ \text{turns/s forward}" % real_turns,
                     font_size=SUM_SIZE, color=YELLOW)
        s1 = MathTex(r"\text{Seen: } %d^\circ \times %d = %d^\circ\text{/s}"
                     % (seen_deg, fps, seen_ps), font_size=SUM_SIZE, color=RED)
        s2 = MathTex(r"= %d\ \text{turn/s backward}" % seen_turns,
                     font_size=SUM_SIZE, color=RED)
        left_at(r1, COL_X, 1.6)
        left_at(r2, COL_X, 1.0)
        left_at(s1, COL_X, 0.0)
        left_at(s2, COL_X, -0.6)
        self.play(ReplacementTransform(real_txt, VGroup(r1, r2)),
                  ReplacementTransform(seen_txt, VGroup(s1, s2)),
                  run_time=1.5)
        self.wait(0.5)
        new_caption("For a typical tyre, 5 turns a second is about 36 km/h.")
        self.wait(5.0)
