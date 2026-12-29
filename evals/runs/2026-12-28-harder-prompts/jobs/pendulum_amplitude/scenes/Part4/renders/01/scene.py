from manim import *
import numpy as np

TITLE_Y = 3.4
CAPTION_Y = -3.3
CAPTION_MAX_W = 13.2


def period_ratio(theta0_deg):
    """Exact T/T_0 = 1 / AGM(1, cos(theta0/2))."""
    a, b = 1.0, np.cos(np.radians(theta0_deg) / 2)
    while abs(a - b) > 1e-12:
        a, b = (a + b) / 2, np.sqrt(a * b)
    return 1.0 / ((a + b) / 2)


def make_caption(s, color=WHITE):
    cap = Text(s, font_size=30, color=color)
    if cap.width > CAPTION_MAX_W:
        if cap.width * (26 / 30) <= CAPTION_MAX_W:
            cap.scale_to_fit_width(CAPTION_MAX_W)
        else:
            words = s.split(" ")
            half = len(s) / 2
            best, pos = 0, 0
            for i in range(1, len(words)):
                p = len(" ".join(words[:i]))
                if abs(p - half) < abs(pos - half):
                    best, pos = i, p
            s2 = " ".join(words[:best]) + "\n" + " ".join(words[best:])
            cap = Text(s2, font_size=30, color=color, line_spacing=0.8)
    cap.move_to((0, CAPTION_Y, 0))
    if cap.get_bottom()[1] < -3.65:
        cap.shift(UP * (-3.65 - cap.get_bottom()[1]))
    return cap


class Part4(Scene):
    def construct(self):
        # ---- numbers, computed ----
        r10 = period_ratio(10)
        r20 = period_ratio(20)
        r90 = period_ratio(90)
        assert r20 < 1.01  # within 1% under 20 degrees
        pct90 = round((r90 - 1) * 100)  # 18
        rad10 = np.radians(10)
        rad10_s = f"{rad10:.4f}"  # 0.1745
        corr = float(rad10_s) ** 2 / 16  # 0.0019
        corr_s = f"{corr:.4f}"
        corr_pct_s = f"{corr * 100:.2f}"  # 0.19
        assert f"{(r10 - 1) * 100:.2f}" == corr_pct_s

        # ---- Beat 1: title, formula, correction ----
        title = Text("The verdict", font_size=40).move_to((0, TITLE_Y, 0))
        self.play(FadeIn(title), run_time=1.0)

        f1 = MathTex("T", "=", r"2\pi", r"\sqrt{\frac{L}{g}}",
                     font_size=48, color=GREEN).move_to((0, 1.6, 0))
        self.play(Write(f1), run_time=1.5)
        self.wait(0.5)

        f2 = MathTex("T", r"\approx", r"2\pi", r"\sqrt{\frac{L}{g}}",
                     r"\left(1 + \frac{\theta_0^2}{16}\right)", font_size=48)
        f2.move_to((0, 1.6, 0))
        head = MathTex("T", r"\approx", r"2\pi", r"\sqrt{\frac{L}{g}}",
                       font_size=48, color=GREEN)
        head.move_to(VGroup(*f2[:4]).get_center())
        factor = f2[4].set_color(YELLOW)

        self.play(TransformMatchingTex(f1, head, key_map={"=": r"\approx"}),
                  run_time=1.3)
        self.play(GrowFromEdge(factor, LEFT), run_time=1.0)

        formula = VGroup(head, factor)
        rad_note = MathTex(r"\theta_0 \text{ in radians}", font_size=26)
        y_note = min(0.7, formula.get_bottom()[1] - 0.25 - rad_note.height / 2)
        rad_note.move_to((0, y_note, 0))
        self.play(FadeIn(rad_note), run_time=0.7)

        cap = make_caption(
            "Add the first correction: the period grows with the swing angle squared.")
        self.play(FadeIn(cap), run_time=0.3)
        self.wait(3.7)

        # ---- Beat 2: worked example ----
        example = MathTex(
            r"10^\circ = " + rad10_s + r"\text{ rad}:\quad \frac{" + rad10_s
            + r"^2}{16} \approx " + corr_s + r" = " + corr_pct_s + r"\%",
            font_size=40,
        )
        if example.width > 13.0:
            example.scale_to_fit_width(13.0)
        example.move_to((0, -0.4, 0))
        self.play(Write(example), run_time=2.0)

        cap2 = make_caption(
            f"At 10°, the period is only {corr_pct_s}% longer than the textbook value.")
        self.play(FadeOut(cap), FadeIn(cap2), run_time=0.3)
        cap = cap2
        self.wait(5.7)

        # ---- Beat 3: summary lines ----
        line1 = Text("Under 20°: within 1% of the textbook period", font_size=34)
        line1.move_to((0, -0.4, 0))
        line2 = Text(f"At 90°: {pct90}% longer", font_size=34)
        line2.move_to((0, -1.3, 0))

        self.play(FadeOut(example), run_time=0.5)
        self.play(FadeIn(line1), run_time=0.8)
        self.wait(1.4)
        self.play(FadeIn(line2), run_time=0.8)
        cap3 = make_caption(
            "Not exactly independent of the swing, but nearly, when it's small.",
            color=YELLOW)
        self.play(FadeOut(cap), FadeIn(cap3), run_time=0.3)
        cap = cap3
        self.wait(5.2)

        # ---- Beat 4: fine print ----
        self.play(Indicate(factor, scale_factor=1.2, color=YELLOW_A), run_time=1.2)
        cap4 = make_caption(
            "Physics class's fine print: the formula is for small swings.")
        self.play(FadeOut(cap), FadeIn(cap4), run_time=0.3)
        cap = cap4
        self.wait(4.5)
