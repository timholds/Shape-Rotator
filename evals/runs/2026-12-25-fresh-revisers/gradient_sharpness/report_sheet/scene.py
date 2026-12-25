from manim import *
import numpy as np

THETA = 30 * DEGREES
V_FLAT = np.array([np.cos(THETA), np.sin(THETA)])
V_SHARP = np.array([-np.sin(THETA), np.cos(THETA)])
LAM_MAX, LAM_MIN = 10.0, 1.0
H = LAM_MAX * np.outer(V_SHARP, V_SHARP) + LAM_MIN * np.outer(V_FLAT, V_FLAT)
W0 = 3.2 * V_FLAT + 0.8 * V_SHARP


def gd_path(lr, steps):
    path = [W0]
    for _ in range(steps):
        path.append(path[-1] - lr * H @ path[-1])
    return path


class GradientSharpness(Scene):
    def construct(self):
        self.one_dimension()
        self.two_dimensions()

    # ------------------------------------------------------------------ 1D
    def one_dimension(self):
        title = Text("What is the sharpness of a loss?", font_size=40).to_edge(UP)
        self.play(Write(title))

        premise = Tex(r"Sharpness belongs to the \emph{loss surface}, not to the gradient:\\"
                      r"it is how fast the slope changes --- the curvature.", font_size=34)
        premise.next_to(title, DOWN, buff=0.3)
        self.play(FadeIn(premise))

        panels = VGroup()
        for lam, name, color in ((8.0, "sharp minimum", RED), (1.0, "flat minimum", GREEN)):
            axes = Axes(x_range=[-2, 2, 1], y_range=[0, 4, 1], x_length=4.5, y_length=3,
                        axis_config={"include_tip": False})
            w_max = min(np.sqrt(8 / lam), 2)  # keep the curve inside its axes (x_range is [-2, 2])
            curve = axes.plot(lambda w, lam=lam: 0.5 * lam * w ** 2, x_range=[-w_max, w_max],
                              color=color)
            label = MathTex(rf"L(w) = \tfrac{{{lam:g}}}{{2}} w^2,\quad L''(w) = {lam:g}", font_size=32)
            label.next_to(axes, DOWN, buff=0.25)
            caption = Text(name, font_size=28, color=color).next_to(axes, UP, buff=0.15)
            panels.add(VGroup(axes, curve, label, caption))
        panels.arrange(RIGHT, buff=1.2).to_edge(DOWN, buff=0.4)
        for panel in panels:
            self.play(Create(panel[0]), Create(panel[1]), FadeIn(panel[3]))
            self.play(Write(panel[2]))
        self.wait(2)
        self.play(FadeOut(VGroup(title, premise, panels)))

    # ------------------------------------------------------------------ 2D
    def two_dimensions(self):
        # smaller plot (same 1:1 aspect), lifted so the bottom strip stays free for the takeaway
        # and the right-hand column has room for its widest line
        axes = Axes(x_range=[-5, 5, 1], y_range=[-3, 3, 1], x_length=8, y_length=4.8,
                    axis_config={"include_tip": False, "stroke_opacity": 0.4})
        axes.to_edge(LEFT, buff=0.3).to_edge(DOWN, buff=1.7)

        def to_scene(w):
            return axes.c2p(w[0], w[1])

        contours = VGroup()
        levels = [0.25, 1, 2.25, 4, 6.25]
        for i, c in enumerate(levels):
            a, b = np.sqrt(2 * c / LAM_MIN), np.sqrt(2 * c / LAM_MAX)
            contours.add(ParametricFunction(
                lambda t, a=a, b=b: to_scene(a * np.cos(t) * V_FLAT + b * np.sin(t) * V_SHARP),
                t_range=[0, TAU], color=interpolate_color(BLUE_E, BLUE_A, i / (len(levels) - 1))))

        heading = Text("Two weights: contours of the loss", font_size=34).to_edge(UP, buff=0.3)
        self.play(Write(heading), Create(axes), Create(contours), run_time=2)

        origin = to_scene(np.zeros(2))
        sharp_arrow = Arrow(origin, to_scene(1.4 * V_SHARP), buff=0, color=RED)
        flat_arrow = Arrow(origin, to_scene(3.0 * V_FLAT), buff=0, color=GREEN)
        sharp_label = MathTex(r"\lambda_{\max} = 10", font_size=32, color=RED).next_to(sharp_arrow.get_end(), UL, buff=0.1)
        # placed just outside the outermost contour, on the arrow's line, so no contour runs through it
        flat_label = MathTex(r"\lambda_{\min} = 1", font_size=32, color=GREEN).next_to(to_scene(3.8 * V_FLAT), RIGHT, buff=0.1)
        self.play(GrowArrow(sharp_arrow), GrowArrow(flat_arrow), FadeIn(sharp_label), FadeIn(flat_label))

        side = VGroup(
            MathTex(r"H = \nabla^2 L(w)", font_size=36),
            Tex(r"eigenvectors: principal\\directions of curvature", font_size=28),
            MathTex(r"\text{sharpness} = \lambda_{\max}(H)", font_size=36, color=YELLOW),
        ).arrange(DOWN, buff=0.35)
        update = VGroup(
            MathTex(r"w \leftarrow w - \eta \nabla L = (I - \eta H)\, w", font_size=32),
            Tex(r"along eigenvector $i$: multiply by $1 - \eta\lambda_i$", font_size=28),
            MathTex(r"\text{stable} \iff \eta < 2 / \lambda_{\max} = 0.2", font_size=32, color=YELLOW),
        ).arrange(DOWN, buff=0.3)
        # one right-hand column positioned by its widest line, so nothing crosses the right edge
        VGroup(side, update).arrange(DOWN, buff=0.6).to_edge(RIGHT, buff=0.3).set_y(axes.get_y())
        for m in side:
            self.play(FadeIn(m, shift=LEFT * 0.3))
        self.wait(1.5)

        self.play(FadeOut(sharp_label), FadeOut(flat_label))
        for m in update:
            self.play(Write(m))
        self.wait(1)

        start = Dot(to_scene(W0), color=WHITE)
        self.play(FadeIn(start))
        for lr, steps, color in ((0.05, 20, GREEN), (0.18, 16, ORANGE), (0.21, 12, RED)):
            readout = MathTex(rf"\eta = {lr:g},\quad \eta\lambda_{{\max}} = {lr * LAM_MAX:g}", font_size=32, color=color)
            readout.next_to(heading, DOWN, buff=0.2)
            pts = [to_scene(w) for w in gd_path(lr, steps)]
            path = VMobject(color=color, stroke_width=3).set_points_as_corners(pts)
            dots = VGroup(*[Dot(p, radius=0.04, color=color) for p in pts])
            self.play(FadeIn(readout))
            self.play(Create(path), LaggedStart(*[FadeIn(d) for d in dots], lag_ratio=0.15), run_time=3)
            self.wait(1)
            self.play(FadeOut(path), FadeOut(dots), FadeOut(readout))

        takeaway = Tex(r"The sharpest direction sets the largest stable step size.\\"
                       r"(In practice $\lambda_{\max}$ often rises until it hovers near $2/\eta$:\\"
                       r"the ``edge of stability''.)", font_size=30)
        takeaway.to_edge(DOWN, buff=0.3).add_background_rectangle(opacity=0.9)
        self.play(FadeIn(takeaway))
        self.wait(3)
