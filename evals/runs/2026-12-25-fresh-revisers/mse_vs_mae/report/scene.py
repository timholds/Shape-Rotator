from manim import *
import numpy as np
from scipy.optimize import linprog

SQFT = np.array([0.8, 1.2, 1.5, 1.9, 2.3, 2.6])      # thousands of square feet
PRICE = np.array([1.9, 2.6, 2.9, 3.6, 4.1, 6.2])     # $100k; the last house is an outlier


def fit(norm):
    """Slope and intercept minimising the L1, L2 or L-infinity norm of the residuals."""
    X = np.column_stack([SQFT, np.ones_like(SQFT)])
    if norm == 2:
        return np.linalg.lstsq(X, PRICE, rcond=None)[0]
    n = len(SQFT)
    if norm == 1:   # min sum t_i  s.t.  -t <= y - Xb <= t
        c = np.concatenate([[0, 0], np.ones(n)])
        A = np.block([[-X, -np.eye(n)], [X, -np.eye(n)]])
    else:           # min s  s.t.  -s <= y - Xb <= s
        c = np.array([0, 0, 1.0])
        A = np.block([[-X, -np.ones((n, 1))], [X, -np.ones((n, 1))]])
    b = np.concatenate([-PRICE, PRICE])
    bounds = [(None, None), (None, None)] + [(0, None)] * (len(c) - 2)
    return linprog(c, A_ub=A, b_ub=b, bounds=bounds).x[:2]


def superellipse(p, t):
    c, s = np.cos(t), np.sin(t)
    return np.array([np.sign(c) * abs(c) ** (2 / p), np.sign(s) * abs(s) ** (2 / p), 0.0])


class NormsOfResiduals(Scene):
    def construct(self):
        self.regression()
        self.dominance()
        self.unit_balls()
        self.perpendicular()

    # ------------------------------------------------------------------ data and residuals
    def regression(self):
        title = Text("MAE, MSE and max error are norms of one vector", font_size=36).to_edge(UP, buff=0.3)
        axes = Axes(x_range=[0, 3, 0.5], y_range=[0, 7, 1], x_length=5.5, y_length=5,
                    axis_config={"include_tip": False}).add_coordinates()
        axes.to_edge(LEFT, buff=1.0).to_edge(DOWN, buff=0.9)
        x_lab = Text("square feet (1000s)", font_size=24).next_to(axes.x_axis, DOWN, buff=0.3)
        y_lab = Text("price ($100k)", font_size=24).rotate(PI / 2).next_to(axes.y_axis, LEFT, buff=0.3)
        dots = VGroup(*[Dot(axes.c2p(x, y), color=YELLOW) for x, y in zip(SQFT, PRICE)]).set_z_index(1)
        self.play(Write(title), Create(axes), FadeIn(x_lab), FadeIn(y_lab))
        self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.15))

        m, c = fit(2)
        line = axes.plot(lambda x: m * x + c, x_range=[0.5, 2.9], color=BLUE)
        residuals = VGroup(*[DashedLine(axes.c2p(x, y), axes.c2p(x, m * x + c), color=RED)
                             for x, y in zip(SQFT, PRICE)])
        self.play(Create(line))
        self.play(LaggedStart(*[Create(r) for r in residuals], lag_ratio=0.15))

        r = PRICE - (m * SQFT + c)
        vec = MathTex(r"r = (" + ",\\ ".join(f"{v:+.2f}" for v in r) + ")", font_size=27)
        losses = VGroup(
            MathTex(r"\text{MAE} = \tfrac1n \|r\|_1 = \tfrac1n \textstyle\sum |r_i|", font_size=32),
            MathTex(r"\text{MSE} = \tfrac1n \|r\|_2^2 = \tfrac1n \textstyle\sum r_i^2", font_size=32),
            MathTex(r"\text{max error} = \|r\|_\infty = \max_i |r_i|", font_size=32),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        side = VGroup(vec, losses).arrange(DOWN, aligned_edge=LEFT, buff=0.5)
        side.next_to(axes, RIGHT, buff=0.5).align_to(axes, UP)
        room = config.frame_x_radius - 0.35 - side.get_left()[0]
        if side.width > room:
            side.scale(room / side.width, about_edge=UL)
        self.play(Write(vec))
        for loss in losses:
            self.play(Write(loss))
        self.wait(1.5)

        fits = VGroup()
        for norm, color, name in ((1, GREEN, r"L_1"), (np.inf, ORANGE, r"L_\infty")):
            mm, cc = fit(norm)
            fits.add(axes.plot(lambda x, mm=mm, cc=cc: mm * x + cc, x_range=[0.5, 2.9], color=color))
        legend = VGroup(*[VGroup(Line(ORIGIN, RIGHT * 0.5, color=col), MathTex(rf"\text{{best }}{n}", font_size=28)).arrange(RIGHT)
                          for col, n in ((GREEN, "L_1"), (BLUE, "L_2"), (ORANGE, r"L_\infty"))])
        legend.arrange(DOWN, aligned_edge=LEFT, buff=0.2).next_to(side, DOWN, buff=0.4).align_to(side, LEFT)
        note = Tex(r"The outlier barely moves $L_1$, pulls $L_2$,\\and dictates $L_\infty$.", font_size=28)
        note.next_to(legend, DOWN, buff=0.35).align_to(legend, LEFT)
        room = config.frame_x_radius - 0.35 - note.get_left()[0]
        if note.width > room:
            note.scale(room / note.width, about_edge=UL)
        self.play(FadeOut(residuals), Create(fits), FadeIn(legend))
        self.play(FadeIn(note))
        self.wait(2.5)
        self.residual = r
        self.play(*[FadeOut(mob) for mob in self.mobjects])

    # ------------------------------------------------------------------ why L-infinity picks the max
    def dominance(self):
        r = np.abs(self.residual)
        heading = MathTex(r"\|r\|_p = \Big(\textstyle\sum_i |r_i|^p\Big)^{1/p}", font_size=40).to_edge(UP, buff=0.4)
        sub = Text("bar height: each house's share of the sum", font_size=26).next_to(heading, DOWN, buff=0.25)
        self.play(Write(heading), FadeIn(sub))

        p = ValueTracker(1.0)
        base = DOWN * 2.5 + LEFT * 4
        width, gap, height = 0.8, 0.4, 4.0

        def bars():
            share = r ** p.get_value() / np.sum(r ** p.get_value())
            group = VGroup()
            for i, s in enumerate(share):
                rect = Rectangle(width=width, height=max(height * s, 0.01), fill_opacity=0.8,
                                 color=RED if i == np.argmax(r) else BLUE, stroke_width=1)
                rect.move_to(base + RIGHT * i * (width + gap), aligned_edge=DOWN)
                group.add(rect)
            return group

        bar_group = always_redraw(bars)
        p_read = VGroup(MathTex("p =", font_size=36), DecimalNumber(1, num_decimal_places=1, font_size=36)).arrange(RIGHT)
        norm_read = VGroup(MathTex(r"\|r\|_p =", font_size=36), DecimalNumber(np.sum(r), num_decimal_places=3, font_size=36)).arrange(RIGHT)
        max_read = MathTex(rf"\max_i |r_i| = {r.max():.3f}", font_size=36, color=RED)
        readouts = VGroup(p_read, norm_read, max_read).arrange(DOWN, aligned_edge=LEFT, buff=0.35).to_edge(RIGHT, buff=0.8)
        p_read[1].add_updater(lambda d: d.set_value(p.get_value()))
        norm_read[1].add_updater(lambda d: d.set_value(np.sum(r ** p.get_value()) ** (1 / p.get_value())))
        self.play(FadeIn(bar_group), FadeIn(readouts))
        self.play(p.animate.set_value(2), run_time=2)
        self.wait(0.5)
        self.play(p.animate.set_value(30), run_time=5, rate_func=rate_functions.ease_in_quad)
        why = Tex(r"Raising to a high power makes the biggest residual swallow the sum,\\"
                  r"and the $p$-th root gives back just that residual: $\|r\|_p \to \max_i |r_i|$.", font_size=30)
        why.to_edge(DOWN, buff=0.3)
        self.play(FadeIn(why))
        self.wait(2.5)
        for m in (p_read[1], norm_read[1]):
            m.clear_updaters()
        self.play(*[FadeOut(mob) for mob in self.mobjects])

    # ------------------------------------------------------------------ unit balls
    def unit_balls(self):
        heading = MathTex(r"\text{The unit ball } \{x : \|x\|_p = 1\}", font_size=40).to_edge(UP, buff=0.4)
        plane = NumberPlane(x_range=[-2, 2, 1], y_range=[-2, 2, 1], x_length=5, y_length=5,
                            background_line_style={"stroke_opacity": 0.4}).shift(LEFT * 1.5)
        p = ValueTracker(1.0)
        ball = always_redraw(lambda: ParametricFunction(
            lambda t: plane.c2p(*superellipse(p.get_value(), t)[:2]), t_range=[0, TAU, 0.01], color=YELLOW, stroke_width=5))
        label = VGroup(MathTex("p =", font_size=40), DecimalNumber(1, num_decimal_places=1, font_size=40)).arrange(RIGHT)
        label.next_to(plane, RIGHT, buff=0.8)
        label[1].add_updater(lambda d: d.set_value(p.get_value()))
        names = {1: "diamond", 2: "circle", 40: "nearly a square"}
        self.play(Write(heading), Create(plane))
        self.play(Create(ball), FadeIn(label))
        tag = Text("diamond", font_size=30).next_to(label, DOWN, buff=0.4, aligned_edge=LEFT)
        self.play(FadeIn(tag))
        for target in (2, 40):
            self.play(p.animate.set_value(target), run_time=3)
            new_tag = Text(names[target], font_size=30).move_to(tag, aligned_edge=LEFT)
            self.play(Transform(tag, new_tag))
            self.wait(0.8)
        label[1].clear_updaters()
        self.play(*[FadeOut(mob) for mob in self.mobjects])

    # ------------------------------------------------------------------ why L2 is perpendicular
    def perpendicular(self):
        heading = Tex(r"Two houses: fitting $\hat y = w\,x$ means finding the closest point to $y$\\"
                      r"on the line of possible predictions", font_size=32).to_edge(UP, buff=0.3)
        axes = Axes(x_range=[-0.5, 4.5, 1], y_range=[-0.5, 4.5, 1], x_length=4.75, y_length=4.75,
                    axis_config={"include_tip": False}).to_edge(LEFT, buff=0.8).to_edge(DOWN, buff=1.2)
        ax_labels = axes.get_axis_labels(MathTex(r"\hat y_1", font_size=30), MathTex(r"\hat y_2", font_size=30))
        y_pt = np.array([3.0, 1.0])
        x_dir = np.array([1.0, 2.0])
        model = Line(axes.c2p(0, 0), axes.c2p(2.2, 4.4), color=BLUE)
        model_label = MathTex(r"\{w x\}", font_size=32, color=BLUE).next_to(model.get_end(), RIGHT, buff=0.1)
        y_dot = Dot(axes.c2p(*y_pt), color=YELLOW)
        y_label = MathTex("y", font_size=34, color=YELLOW).next_to(y_dot, RIGHT, buff=0.1)
        self.play(FadeIn(heading), Create(axes), FadeIn(ax_labels))
        self.play(Create(model), FadeIn(model_label), FadeIn(y_dot), FadeIn(y_label))

        unit = axes.c2p(1, 0)[0] - axes.c2p(0, 0)[0]
        cases = [
            ("L_1", GREEN, 2.5, np.array([0.5, 1.0]), lambda s: Square(side_length=np.sqrt(2) * s).rotate(PI / 4),
             r"$L_1$: the diamond touches at a corner\\one residual is exactly zero"),
            ("L_2", BLUE_B, np.sqrt(5), np.array([1.0, 2.0]), lambda s: Circle(radius=s),
             r"$L_2$: the circle touches where the line is tangent:\\the residual is perpendicular to the line"),
            (r"L_\infty", ORANGE, 5 / 3, np.array([4 / 3, 8 / 3]), lambda s: Square(side_length=2 * s),
             r"$L_\infty$: the square touches at a corner\\both residuals are equally large"),
        ]
        for name, color, radius, contact, shape, words in cases:
            s = ValueTracker(0.01)
            ball = always_redraw(lambda shape=shape, s=s, color=color: shape(s.get_value() * unit).set_color(color).move_to(axes.c2p(*y_pt)))
            text = Tex(words, font_size=28).to_edge(RIGHT, buff=0.4).shift(UP * 0.5)
            self.add(ball)
            self.play(s.animate.set_value(radius), run_time=2.5, rate_func=linear)
            hit = Dot(axes.c2p(*contact), color=color)
            resid = Arrow(axes.c2p(*contact), axes.c2p(*y_pt), buff=0, color=color)
            extras = [hit, resid]
            if name == "L_2":
                extras.append(RightAngle(Line(axes.c2p(*contact), axes.c2p(0, 0)), Line(axes.c2p(*contact), axes.c2p(*y_pt)),
                                         length=0.25, color=WHITE))
            self.play(FadeIn(hit), GrowArrow(resid), FadeIn(text), *[Create(e) for e in extras[2:]])
            self.wait(2)
            self.play(FadeOut(ball), FadeOut(text), *[FadeOut(e) for e in extras])

        final = Tex(r"$L_2$ is the only one whose residual is orthogonal to every possible prediction:\\"
                    r"$r \perp x$ \;and\; $r \perp \mathbf{1}$ --- the normal equations $X^\top r = 0$.", font_size=28)
        final.to_edge(DOWN, buff=0.3).add_background_rectangle(opacity=0.9)
        self.play(FadeIn(final))
        self.wait(3)
