from manim import *
import numpy as np

# ---- style constants (shared storyboard) ----
TITLE_SIZE = 40
CAPTION_SIZE = 30
LABEL_SIZE = 26
TITLE_Y = 3.4
CAPTION_Y = -3.3
FADE_T = 0.4

KAPPA_START = 25.0
KAPPA_END = 100.0

VALLEY_CENTER = np.array([-3.4, 0.0, 0.0])
VALLEY_WIDTHS = [6.0, 4.0, 2.0]
VALLEY_COLORS = [BLUE_E, BLUE_C, BLUE_A]

BASE_Y = -1.5
BAR_W = 1.0
# bars moved apart from the plan's 2.4 / 4.6 so the two labels do not collide
GD_X = 2.1
MOM_X = 5.0
BASE_X0 = 1.4
BASE_X1 = 5.8


def gd_height(k):
    return 0.03 * k


def mom_height(k):
    return 0.03 * np.sqrt(k)


def tex_size_matching_text(text_size):
    """Font size for Tex whose lowercase letters are as tall as Text at text_size."""
    ref_text = Text("xnuo", font_size=text_size)
    ref_tex = Tex("xnuo", font_size=text_size)
    return text_size * ref_text.height / ref_tex.height


def mathtex_size_matching_text(text_size):
    ref_text = Text("xnuo", font_size=text_size)
    ref_tex = MathTex(r"\text{xnuo}", font_size=text_size)
    return text_size * ref_text.height / ref_tex.height


def make_caption(s, tex=False):
    if tex:
        c = Tex(s, font_size=tex_size_matching_text(CAPTION_SIZE))
    else:
        c = Text(s, font_size=CAPTION_SIZE)
    if c.width > 13.0:
        c.scale_to_fit_width(13.0)
    c.move_to([0, CAPTION_Y, 0])
    return c


class Part4(Scene):
    def construct(self):
        # ================= Beat 1: the reason in one sentence =================
        title = Text("Why momentum wins", font_size=TITLE_SIZE).move_to([0, TITLE_Y, 0])
        self.play(FadeIn(title), run_time=1.0)
        self.wait(0.3)

        line1 = Text("Steady pushes along the floor add up: big strides",
                     font_size=34, color=TEAL)
        line2 = Text("Flipping pushes across the valley cancel: no bouncing out",
                     font_size=34, color=PINK)
        # one common scale factor so both lines keep the same letter size
        max_w = 6.7 - (-4.6)
        factor = min(1.0, max_w / max(line1.width, line2.width))
        for ln, y in ((line1, 1.0), (line2, -0.2)):
            ln.scale(factor)
            ln.move_to([0, y, 0])
            ln.shift((-4.6 - ln.get_left()[0]) * RIGHT)

        icon1 = Arrow([-6.05, 1.0, 0], [-5.15, 1.0, 0], buff=0, color=TEAL,
                      tip_length=0.25, max_tip_length_to_length_ratio=0.35)
        icon2 = DoubleArrow([-5.6, -0.55, 0], [-5.6, 0.15, 0], buff=0, color=PINK,
                            tip_length=0.2, max_tip_length_to_length_ratio=0.35)

        self.play(GrowArrow(icon1), Write(line1), run_time=1.5)
        self.wait(1.8)
        self.play(GrowFromCenter(icon2), Write(line2), run_time=1.5)
        self.wait(1.8)

        cap1 = make_caption("Plain gradient descent only feels the current push")
        self.play(FadeIn(cap1), run_time=FADE_T)
        self.wait(2.7)

        # ================= Beat 2: narrower valley, bigger win =================
        self.play(FadeOut(line1), FadeOut(line2), FadeOut(icon1), FadeOut(icon2),
                  FadeOut(cap1), run_time=0.5)

        kappa = ValueTracker(KAPPA_START)

        # schematic valley: heights = width / sqrt(kappa)
        ellipses = VGroup()
        for w, col in zip(VALLEY_WIDTHS, VALLEY_COLORS):
            e = Ellipse(width=w, height=w / np.sqrt(KAPPA_START), color=col,
                        stroke_width=2)
            e.set_fill(opacity=0)
            e.move_to(VALLEY_CENTER)
            ellipses.add(e)

        # kappa formula with a live integer as its final number
        kf = MathTex(
            r"\kappa = \frac{\text{curvature across}}{\text{curvature along}} =",
            r"25",
            font_size=32,
        )
        kf.move_to([VALLEY_CENTER[0], 1.9, 0])
        kappa_num = Integer(int(KAPPA_START), font_size=32)
        kappa_num.move_to(kf[1], aligned_edge=LEFT)

        self.play(LaggedStart(*[Create(e) for e in ellipses], lag_ratio=0.3),
                  run_time=1.5)
        self.play(Write(kf[0]), FadeIn(kappa_num), run_time=1.2)
        self.wait(0.6)

        # right panel: steps needed bars
        header = Text("steps needed", font_size=30).move_to(
            [(BASE_X0 + BASE_X1) / 2, 2.0, 0])
        baseline = Line([BASE_X0, BASE_Y, 0], [BASE_X1, BASE_Y, 0], color=WHITE,
                        stroke_width=2)

        gd_top = Text("plain GD", font_size=LABEL_SIZE, color=ORANGE)
        mom_top = Text("tuned momentum", font_size=LABEL_SIZE, color=GREEN)
        gd_x, mom_x = GD_X, MOM_X
        # keep the green label inside the frame and the labels apart
        mom_x = min(mom_x, 6.7 - mom_top.width / 2)
        gap = (mom_x - mom_top.width / 2) - (gd_x + gd_top.width / 2)
        if gap < 0.35:
            gd_x -= 0.35 - gap
        gd_top.move_to([gd_x, -1.85, 0])
        mom_top.move_to([mom_x, -1.85, 0])

        prop_size = mathtex_size_matching_text(LABEL_SIZE)
        gd_bot = MathTex(r"\propto \kappa", font_size=prop_size, color=ORANGE)
        mom_bot = MathTex(r"\propto \sqrt{\kappa}", font_size=prop_size, color=GREEN)
        low_edge = min(gd_top.get_bottom()[1], mom_top.get_bottom()[1])
        top_y = low_edge - 0.15
        gd_bot.move_to([gd_x, 0, 0]).shift((top_y - gd_bot.get_top()[1]) * UP)
        mom_bot.move_to([mom_x, 0, 0]).shift((top_y - mom_bot.get_top()[1]) * UP)
        gd_label = VGroup(gd_top, gd_bot)
        mom_label = VGroup(mom_top, mom_bot)

        gd_bar = Rectangle(width=BAR_W, height=gd_height(KAPPA_START), color=ORANGE,
                           stroke_width=0, fill_color=ORANGE, fill_opacity=0.9)
        gd_bar.move_to([gd_x, BASE_Y, 0], aligned_edge=DOWN)
        mom_bar = Rectangle(width=BAR_W, height=mom_height(KAPPA_START), color=GREEN,
                            stroke_width=0, fill_color=GREEN, fill_opacity=0.9)
        mom_bar.move_to([mom_x, BASE_Y, 0], aligned_edge=DOWN)

        self.play(FadeIn(header), Create(baseline), run_time=0.8)
        self.play(GrowFromEdge(gd_bar, DOWN), GrowFromEdge(mom_bar, DOWN),
                  FadeIn(gd_label), FadeIn(mom_label), run_time=1.0)
        self.wait(0.8)

        cap2 = make_caption(
            r"Tune $\beta$ to the valley: steps grow like $\sqrt{\kappa}$, not $\kappa$",
            tex=True,
        )
        self.play(FadeIn(cap2), run_time=FADE_T)
        self.wait(1.6)

        # live updaters (they reproduce the current geometry at kappa = 25)
        for e, w in zip(ellipses, VALLEY_WIDTHS):
            e.add_updater(
                lambda m, w=w: m.stretch_to_fit_height(w / np.sqrt(kappa.get_value()))
            )
        gd_bar.add_updater(
            lambda m: m.stretch_to_fit_height(gd_height(kappa.get_value()), about_edge=DOWN)
        )
        mom_bar.add_updater(
            lambda m: m.stretch_to_fit_height(mom_height(kappa.get_value()), about_edge=DOWN)
        )
        kappa_num.add_updater(lambda m: m.set_value(kappa.get_value()))

        self.play(kappa.animate.set_value(KAPPA_END), run_time=4.0, rate_func=smooth)
        for m in list(ellipses) + [gd_bar, mom_bar, kappa_num]:
            m.clear_updaters()
        self.wait(1.0)

        # ================= Beat 3: hold at kappa = 100 (end of the video) =================
        cap3 = make_caption("The narrower the valley, the bigger momentum's win")
        self.play(FadeOut(cap2), run_time=FADE_T)
        self.play(FadeIn(cap3), run_time=FADE_T)
        # final frame stays on screen: valley at kappa = 100, bars, labels, caption
        self.wait(4.8)
