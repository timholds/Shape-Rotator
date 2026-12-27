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
GD_X = 2.4
MOM_X = 4.6


def gd_height(k):
    return 0.03 * k


def mom_height(k):
    return 0.03 * np.sqrt(k)


def make_caption(s, tex=False):
    if tex:
        c = Tex(s, font_size=CAPTION_SIZE)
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
        for ln, y in ((line1, 1.0), (line2, -0.2)):
            max_w = 6.75 - (-4.6)
            if ln.width > max_w:
                ln.scale_to_fit_width(max_w)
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
        kappa_label = VGroup(kf[0], kappa_num)

        self.play(LaggedStart(*[Create(e) for e in ellipses], lag_ratio=0.3),
                  run_time=1.5)
        self.play(Write(kf[0]), FadeIn(kappa_num), run_time=1.2)
        self.wait(0.6)

        # right panel: steps needed bars
        header = Text("steps needed", font_size=30).move_to([3.5, 2.0, 0])
        baseline = Line([1.5, BASE_Y, 0], [5.5, BASE_Y, 0], color=WHITE, stroke_width=2)

        gd_bar = Rectangle(width=BAR_W, height=gd_height(KAPPA_START), color=ORANGE,
                           stroke_width=0, fill_color=ORANGE, fill_opacity=0.9)
        gd_bar.move_to([GD_X, BASE_Y, 0], aligned_edge=DOWN)
        mom_bar = Rectangle(width=BAR_W, height=mom_height(KAPPA_START), color=GREEN,
                            stroke_width=0, fill_color=GREEN, fill_opacity=0.9)
        mom_bar.move_to([MOM_X, BASE_Y, 0], aligned_edge=DOWN)

        gd_top = Text("plain GD", font_size=LABEL_SIZE, color=ORANGE)
        gd_bot = MathTex(r"\propto \kappa", font_size=LABEL_SIZE, color=ORANGE)
        mom_top = Text("tuned momentum", font_size=LABEL_SIZE, color=GREEN)
        mom_bot = MathTex(r"\propto \sqrt{\kappa}", font_size=LABEL_SIZE, color=GREEN)
        gd_top.move_to([GD_X, -1.85, 0])
        mom_top.move_to([MOM_X, -1.85, 0])
        low_edge = min(gd_top.get_bottom()[1], mom_top.get_bottom()[1])
        bot_y = low_edge - 0.2 - 0.5 * max(gd_bot.height, mom_bot.height)
        gd_bot.move_to([GD_X, bot_y, 0])
        mom_bot.move_to([MOM_X, bot_y, 0])
        gd_label = VGroup(gd_top, gd_bot)
        mom_label = VGroup(mom_top, mom_bot)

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

        # ================= Beat 3: hold at kappa = 100 =================
        cap3 = make_caption("The narrower the valley, the bigger momentum's win")
        self.play(FadeOut(cap2), run_time=FADE_T)
        self.play(FadeIn(cap3), run_time=FADE_T)
        self.wait(4.3)

        self.play(*[FadeOut(m) for m in self.mobjects
                    if not isinstance(m, ValueTracker)], run_time=0.5)
