from manim import *

# ---------------- style ----------------
CAPTION_Y = -3.3
CAPTION_SIZE = 30
LABEL_SIZE = 28
FORMULA_SIZE = 40

# ---------------- numbers (computed, checked) ----------------
N_SICK_POS = 90          # true positives (90% of 100 sick)
N_HEALTHY_POS = 891      # false positives (9% of 9,900 healthy)
N_POS = N_SICK_POS + N_HEALTHY_POS
assert N_POS == 981
CHANCE = N_SICK_POS / N_POS                 # 0.0917...
CHANCE_STR = f"{100 * CHANCE:.1f}"          # "9.2"
assert CHANCE_STR == "9.2"
RATIO = N_POS / N_SICK_POS                  # 10.9
N_CIRCLES = round(RATIO)                    # 11 (rounded ratio, not a count)
assert N_CIRCLES == 11

# Bar scale: 1 unit of width = 90 people
PEOPLE_PER_UNIT = 90
W_SICK = N_SICK_POS / PEOPLE_PER_UNIT        # 1.0
W_HEALTHY = N_HEALTHY_POS / PEOPLE_PER_UNIT  # 9.9
BAR_W = W_SICK + W_HEALTHY                   # 10.9
BAR_LEFT = -BAR_W / 2                        # -5.45
BAR_H = 0.8
BAR_Y = -0.4                                 # bar spans y = -0.8 .. 0.0
assert abs(W_SICK - 1.0) < 1e-9 and abs(W_HEALTHY - 9.9) < 1e-9
assert abs(BAR_LEFT + 5.45) < 1e-9

CIRCLE_R = 0.22
CIRCLE_GAP = 0.65
CIRCLE_Y = -2.2


def node_box(label, color, fill_opacity=0.3):
    """Tree node in the style guide: rounded box, 0.3 padding, stroke 3."""
    text = Text(label, font_size=LABEL_SIZE, color=color)
    box = RoundedRectangle(
        corner_radius=0.15,
        width=text.width + 0.6,
        height=text.height + 0.6,
        stroke_color=color,
        stroke_width=3,
        fill_color=color,
        fill_opacity=fill_opacity,
    )
    text.move_to(box.get_center())
    return VGroup(box, text)


def make_caption(s):
    t = Text(s, font_size=CAPTION_SIZE, color=WHITE)
    if t.width > 12:
        t.scale_to_fit_width(12)
    t.move_to([0, CAPTION_Y, 0])
    return t


class Part2(Scene):
    def construct(self):
        # ---------- Beat 1: the two positive boxes, total 981 (7 s) ----------
        box_sick = node_box(f"{N_SICK_POS} positive", YELLOW).move_to([-5.3, -1.3, 0])
        box_healthy = node_box(f"{N_HEALTHY_POS} positive", BLUE).move_to([1.9, -1.3, 0])
        self.add(box_sick, box_healthy)
        self.wait(0.5)

        self.play(
            box_sick.animate.move_to([-3.2, 2.0, 0]),
            box_healthy.animate.move_to([3.2, 2.0, 0]),
            run_time=1.5,
        )

        total = MathTex(
            str(N_SICK_POS), "+", str(N_HEALTHY_POS), "=", str(N_POS),
            font_size=FORMULA_SIZE,
        )
        total[0].set_color(YELLOW)
        total[2].set_color(BLUE)
        total.move_to([0, 0.6, 0])
        self.play(Write(total), run_time=1.2)

        cap = make_caption("In all, 981 people test positive.")
        self.play(FadeIn(cap), run_time=0.5)
        self.wait(3.3)

        # ---------- Beat 2: boxes become a to-scale stacked bar (9 s) ----------
        self.play(FadeOut(total), run_time=0.5)

        seg_sick = Rectangle(
            width=W_SICK, height=BAR_H, color=YELLOW,
            fill_color=YELLOW, fill_opacity=1, stroke_width=0,
        ).move_to([BAR_LEFT + W_SICK / 2, BAR_Y, 0])
        seg_healthy = Rectangle(
            width=W_HEALTHY, height=BAR_H, color=BLUE,
            fill_color=BLUE, fill_opacity=1, stroke_width=0,
        ).move_to([BAR_LEFT + W_SICK + W_HEALTHY / 2, BAR_Y, 0])

        self.play(
            ReplacementTransform(box_sick, seg_sick),
            ReplacementTransform(box_healthy, seg_healthy),
            run_time=1.5,
        )

        bar = VGroup(seg_sick, seg_healthy)
        brace = Brace(bar, UP, buff=0.1, color=WHITE)
        brace_label = Text(f"{N_POS} test positive", font_size=LABEL_SIZE, color=WHITE)
        brace_label.next_to(brace, UP, buff=0.15)
        self.play(GrowFromCenter(brace), FadeIn(brace_label), run_time=1.0)

        lab_sick = Text(f"{N_SICK_POS} sick", font_size=LABEL_SIZE, color=YELLOW)
        lab_sick.move_to([seg_sick.get_center()[0], -1.2, 0])
        lab_healthy = Text(f"{N_HEALTHY_POS} healthy", font_size=LABEL_SIZE, color=BLUE)
        lab_healthy.move_to([seg_healthy.get_center()[0], -1.2, 0])
        self.play(FadeIn(lab_sick), FadeIn(lab_healthy), run_time=1.0)

        self.play(FadeOut(cap), run_time=0.5)
        cap = make_caption("Only 90 of the 981 actually have the disease.")
        self.play(FadeIn(cap), run_time=0.5)
        self.wait(4.0)

        # ---------- Beat 3: the chance of disease, about 9.2% (9 s) ----------
        chance = MathTex(
            r"\text{chance of disease}", "=",
            "{" + str(N_SICK_POS), r"\over", str(N_SICK_POS), "+", str(N_HEALTHY_POS) + "}",
            "=",
            "{" + str(N_SICK_POS), r"\over", str(N_POS) + "}",
            r"\approx", CHANCE_STR + r"\%",
            font_size=FORMULA_SIZE,
        )
        chance[2].set_color(YELLOW)   # numerator 90
        chance[4].set_color(YELLOW)   # 90 in the denominator
        chance[6].set_color(BLUE)     # 891
        chance[8].set_color(YELLOW)   # numerator 90
        chance[12].set_color(GREEN)   # 9.2%
        if chance.width > 12:
            chance.scale_to_fit_width(12)
        chance.move_to([0, 1.9, 0])
        self.play(Write(chance), run_time=2.0)

        self.play(FadeOut(cap), run_time=0.5)
        cap = make_caption("A positive test means about a 9% chance of disease.")
        self.play(FadeIn(cap), run_time=0.5)
        self.play(Circumscribe(VGroup(chance[11], chance[12]), color=GREEN, run_time=1.2))
        self.wait(4.8)

        # ---------- Beat 4: roughly 1 in 11 (8 s) ----------
        x0 = -(N_CIRCLES - 1) * CIRCLE_GAP / 2      # -3.25
        circles = VGroup(*[
            Circle(
                radius=CIRCLE_R,
                color=YELLOW if k == 0 else BLUE,
                fill_color=YELLOW if k == 0 else BLUE,
                fill_opacity=1,
                stroke_width=0,
            ).move_to([x0 + CIRCLE_GAP * k, CIRCLE_Y, 0])
            for k in range(N_CIRCLES)
        ])
        self.play(
            LaggedStart(*[GrowFromCenter(c) for c in circles], lag_ratio=0.15),
            run_time=1.5,
        )

        self.play(FadeOut(cap), run_time=0.5)
        cap = make_caption("Roughly 1 in 11 positives is really sick.")
        self.play(FadeIn(cap), run_time=0.5)
        self.wait(5.0)

        # Scene 3 starts from an empty frame
        self.play(FadeOut(*self.mobjects), run_time=0.5)
