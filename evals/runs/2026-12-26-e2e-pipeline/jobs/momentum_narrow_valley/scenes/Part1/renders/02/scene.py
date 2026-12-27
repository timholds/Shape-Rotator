from manim import *
import numpy as np

# ---------------------------------------------------------------- constants
S = 0.9                      # screen units per valley unit
ETA = 1.9                    # step size used throughout
ETA_BIG = 2.1                # too-large step
START = np.array([-5.0, 1.0])
N_STEPS = 20
N_BIG = 6

LEVELS = [1.0, 0.6, 0.3, 0.12, 0.03]
LEVEL_COLORS = [BLUE_E, BLUE_D, BLUE_C, BLUE_B, BLUE_A]

TITLE_Y = 3.4
FORMULA_Y = 2.4
READOUT_Y = -2.2
CAPTION_Y = -3.3

Z_LINE, Z_TRAIL, Z_DOT, Z_TOP, Z_LABEL = 1, 2, 3, 4, 6


def f(p):
    return p[0] ** 2 / 50 + p[1] ** 2 / 2


def grad(p):
    return np.array([p[0] / 25, p[1]])


def gd_path(eta, n):
    pts = [START.copy()]
    for _ in range(n):
        pts.append(pts[-1] - eta * grad(pts[-1]))
    return pts


def scr(p):
    return np.array([S * p[0], S * p[1], 0.0])


def dist(p):
    return float(np.hypot(p[0], p[1]))


def make_title(s):
    t = Text(s, font_size=40)
    if t.width > 13.0:
        t.scale_to_fit_width(13.0)
    return t.move_to([0, TITLE_Y, 0])


def make_caption(s):
    c = Tex(s, font_size=30) if "$" in s else Text(s, font_size=30)
    if c.width > 13.0:
        c.scale_to_fit_width(13.0)
    return c.move_to([0, CAPTION_Y, 0])


def with_bg(m):
    m.add_background_rectangle(color=BLACK, opacity=0.8, buff=0.04)
    m.set_z_index(Z_LABEL)
    return m


class Part1(Scene):
    def construct(self):
        pts = gd_path(ETA, N_STEPS)
        big = gd_path(ETA_BIG, N_BIG)

        # ------------------------------------------------ beat 1: the valley
        title = make_title("Why does momentum get down a narrow valley faster?")
        self.play(Write(title), run_time=1.0)
        self.wait(0.5)

        contours = VGroup(*[
            Ellipse(width=2 * S * np.sqrt(50 * c), height=2 * S * np.sqrt(2 * c),
                    color=col, stroke_width=2)
            for c, col in zip(LEVELS, LEVEL_COLORS)
        ])
        self.play(AnimationGroup(*[Create(c) for c in contours], lag_ratio=1.0),
                  run_time=2.5)
        min_dot = Dot(ORIGIN, radius=0.07, color=WHITE).set_z_index(Z_TRAIL)
        self.play(FadeIn(min_dot), run_time=0.4)

        f_tex = MathTex(r"f(x,y) = \frac{x^2}{50} + \frac{y^2}{2}", font_size=36)
        f_tex.move_to([-2.5, FORMULA_Y, 0])
        self.play(Write(f_tex), run_time=1.0)
        self.wait(0.5)

        cap1 = make_caption("A long, narrow valley: steep walls, gentle floor")
        self.play(FadeIn(cap1), run_time=0.4)
        self.wait(3.0)

        # ------------------------------------------------ beat 2: one push
        title2 = make_title("Plain gradient descent in a narrow valley")
        self.play(ReplacementTransform(title, title2), FadeOut(cap1), run_time=0.8)
        self.wait(0.4)

        rule = MathTex(r"\theta_{k+1} = \theta_k - \eta\,\nabla f(\theta_k), \quad \eta =",
                       f"{ETA:.1f}", font_size=36)
        rule.move_to([-2.5, FORMULA_Y, 0])
        self.play(ReplacementTransform(f_tex, rule), run_time=1.0)
        self.wait(1.0)

        p0, p1 = pts[0], pts[1]
        dot = Dot(scr(p0), radius=0.12, color=ORANGE).set_z_index(Z_DOT)
        self.play(FadeIn(dot), run_time=0.4)

        push = -ETA * grad(p0)               # (0.38, -1.9)
        push_arrow = Arrow(scr(p0), scr(p1), buff=0, color=YELLOW,
                           stroke_width=5, tip_length=0.25).set_z_index(Z_LINE)
        self.play(GrowArrow(push_arrow), run_time=0.8)
        push_lab = with_bg(MathTex(r"-\eta\nabla f", font_size=26, color=YELLOW))
        push_lab.move_to([-5.25, -0.1, 0])
        # keep the label box just clear of the tip of the f = 0.6 contour
        tip_06 = -S * np.sqrt(50 * 0.6)
        overlap = push_lab.get_right()[0] - (tip_06 - 0.1)
        if overlap > 0:
            push_lab.shift(LEFT * overlap)
        self.play(FadeIn(push_lab), run_time=0.4)
        self.wait(0.6)

        corner = np.array([scr(p1)[0], scr(p0)[1], 0.0])
        along_arrow = Arrow(scr(p0), corner, buff=0, color=TEAL, stroke_width=5,
                            tip_length=0.12, max_tip_length_to_length_ratio=0.5,
                            max_stroke_width_to_length_ratio=20).set_z_index(Z_LINE)
        across_arrow = Arrow(corner, scr(p1), buff=0, color=PINK, stroke_width=5,
                             tip_length=0.25).set_z_index(Z_LINE)
        self.play(TransformFromCopy(push_arrow, along_arrow),
                  TransformFromCopy(push_arrow, across_arrow), run_time=1.0)
        along_lab = with_bg(Text(f"along: {abs(push[0]):.2f}", font_size=26, color=TEAL))
        along_lab.move_to([-4.3, 1.45, 0])
        across_lab = with_bg(Text(f"across: {abs(push[1]):g}", font_size=26, color=PINK))
        across_lab.move_to([-3.1, 0.05, 0])
        self.play(FadeIn(along_lab), FadeIn(across_lab), run_time=0.5)
        self.wait(0.5)

        cap2 = make_caption("Downhill points mostly across the valley, not along it")
        self.play(FadeIn(cap2), run_time=0.4)
        self.wait(3.0)

        # ------------------------------------------------ beat 3: 20 GD steps
        self.play(FadeOut(along_arrow), FadeOut(across_arrow), FadeOut(along_lab),
                  FadeOut(across_lab), FadeOut(push_lab), FadeOut(cap2), run_time=0.6)

        def counter_text(k, color=WHITE):
            return Text(f"step {k}", font_size=26, color=color).move_to([5.6, FORMULA_Y, 0])

        def readout_text(p):
            return Text(f"distance to minimum: {dist(p):.2f}", font_size=26).move_to(
                [0, READOUT_Y, 0])

        counter = counter_text(0)
        readout = readout_text(p0)
        self.play(FadeIn(counter), FadeIn(readout), run_time=0.5)
        self.wait(0.4)

        cap3 = make_caption("It zigzags between the walls and creeps along the floor")
        orange_lines, orange_trail = [], []
        for k in range(1, N_STEPS + 1):
            seg = Line(scr(pts[k - 1]), scr(pts[k]), color=ORANGE,
                       stroke_width=3).set_z_index(Z_LINE)
            trail = Dot(scr(pts[k - 1]), radius=0.04, color=ORANGE).set_z_index(Z_TRAIL)
            orange_lines.append(seg)
            orange_trail.append(trail)
            self.add(trail)
            anims = [dot.animate.move_to(scr(pts[k])), Create(seg),
                     Transform(counter, counter_text(k)),
                     Transform(readout, readout_text(pts[k]))]
            rt = 0.35
            if k == 1:
                anims += [FadeOut(push_arrow), FadeIn(cap3)]
                rt = 0.4
            self.play(*anims, run_time=rt, rate_func=linear)
        self.wait(3.0)

        # ------------------------------------------------ beat 4: too big a step
        orange_line_grp = VGroup(*orange_lines)
        orange_dot_grp = VGroup(*orange_trail, dot)
        self.play(FadeOut(counter), FadeOut(readout), FadeOut(cap3),
                  orange_line_grp.animate.set_stroke(opacity=0.3),
                  orange_dot_grp.animate.set_fill(opacity=0.3), run_time=0.6)

        red_val = MathTex(f"{ETA_BIG:.1f}", font_size=36, color=RED)
        red_val.move_to(rule[1]).align_to(rule[1], LEFT)
        self.play(Transform(rule[1], red_val), run_time=0.6)
        self.wait(0.5)

        red_dot = Dot(scr(big[0]), radius=0.12, color=RED).set_z_index(Z_TOP)
        self.play(FadeIn(red_dot), run_time=0.3)
        red_parts = []
        for k in range(1, N_BIG + 1):
            seg = Line(scr(big[k - 1]), scr(big[k]), color=RED,
                       stroke_width=3).set_z_index(Z_LINE)
            trail = Dot(scr(big[k - 1]), radius=0.04, color=RED).set_z_index(Z_TRAIL)
            red_parts += [seg, trail]
            self.add(trail)
            self.play(red_dot.animate.move_to(scr(big[k])), Create(seg),
                      run_time=0.6, rate_func=linear)
        self.wait(0.4)

        cap4 = make_caption(r"A bigger step, $\eta = 2.1$, bounces out of the valley")
        self.play(FadeIn(cap4), run_time=0.4)
        self.wait(3.2)

        # ------------------------------------------------ beat 5: the cap
        self.play(FadeOut(VGroup(*red_parts, red_dot)), FadeOut(cap4),
                  orange_line_grp.animate.set_stroke(opacity=1.0),
                  orange_dot_grp.animate.set_fill(opacity=1.0), run_time=0.6)
        white_val = MathTex(f"{ETA:.1f}", font_size=36, color=WHITE)
        white_val.move_to(rule[1]).align_to(rule[1], LEFT)
        self.play(Transform(rule[1], white_val), run_time=0.6)

        frac = ETA / 25 * 100      # share of the gap closed per step along x
        floor_lab = Text(f"Along the floor, each step closes only {frac:.1f}% of the gap",
                         font_size=26, color=TEAL).move_to([0, READOUT_Y, 0])
        self.play(FadeIn(floor_lab), run_time=0.5)
        self.wait(2.5)

        cap5 = make_caption("The steep walls cap the step size below 2")
        self.play(FadeIn(cap5), run_time=0.4)
        self.wait(3.0)

        self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.5)
