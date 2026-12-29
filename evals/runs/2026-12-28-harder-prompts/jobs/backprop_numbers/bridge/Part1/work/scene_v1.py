from manim import *
import numpy as np

# ---------------- Fixed numbers (style guide) ----------------
X = 2.0
W1, W2 = 0.5, 1.5
V1, V2 = 2.0, -1.0
Y = 1.0


def relu(z):
    return max(0.0, z)


Z1 = W1 * X
Z2 = W2 * X
H1 = relu(Z1)
H2 = relu(Z2)
YHAT = V1 * H1 + V2 * H2
LOSS = 0.5 * (YHAT - Y) ** 2

# must_be_correct checks
assert abs(Z1 - 1) < 1e-12 and abs(H1 - 1) < 1e-12
assert abs(Z2 - 3) < 1e-12 and abs(H2 - 3) < 1e-12
assert abs(YHAT - (-1)) < 1e-12
assert abs(LOSS - 2) < 1e-12


def fmt(v):
    v = round(float(v), 6)
    if abs(v - round(v)) < 1e-9:
        return str(int(round(v)))
    return f"{v:g}"


def par(v):
    s = fmt(v)
    return f"({s})" if v < 0 else s


# ---------------- Layout constants (style guide) ----------------
R = 0.45
P_IN = np.array([-6.0, 0.4, 0.0])
P_H1 = np.array([-3.6, 1.7, 0.0])
P_H2 = np.array([-3.6, -0.9, 0.0])
P_OUT = np.array([-1.2, 0.4, 0.0])
P_LOSS = np.array([1.0, 0.4, 0.0])
LOSS_W, LOSS_H = 1.6, 0.8

PANEL_X = 2.2
PANEL_W = 4.7
PANEL_YS = [2.5, 1.55, 0.6, -0.35, -1.3]
TITLE_Y = 3.4
CAPTION_Y = -3.3


def edge_between(a, b, color):
    d = (b - a) / np.linalg.norm(b - a)
    return Line(a + R * d, b - R * d, color=color, stroke_width=4)


def label(tex, pos, color=WHITE, size=26):
    return MathTex(tex, font_size=size, color=color).move_to(pos)


def circle_value(tex, center, color):
    m = MathTex(tex, font_size=28, color=color)
    max_w = 1.5 * R
    if m.width > max_w:
        m.scale_to_fit_width(max_w)
    return m.move_to(center)


def panel_line(tex, row):
    m = MathTex(tex, font_size=30, color=WHITE)
    if m.width > PANEL_W:
        m.scale(max(PANEL_W / m.width, 22 / 30))
    m.move_to([0, PANEL_YS[row], 0])
    m.shift((PANEL_X - m.get_left()[0]) * RIGHT)
    return m


def caption(text):
    return Tex(text, font_size=30, color=WHITE).move_to([0, CAPTION_Y, 0])


def together(*anims):
    return AnimationGroup(*anims, lag_ratio=0)


class Part1(Scene):
    def construct(self):
        # ================= Beat 1: title, network, symbol labels (9 s) =================
        title = Tex("Backprop on a tiny network", font_size=40, color=WHITE)
        title.move_to([0, TITLE_Y, 0])
        self.play(Write(title), run_time=1.5)

        c_in = Circle(radius=R, color=TEAL, stroke_width=3).move_to(P_IN)
        c_h1 = Circle(radius=R, color=WHITE, stroke_width=3).move_to(P_H1)
        c_h2 = Circle(radius=R, color=WHITE, stroke_width=3).move_to(P_H2)
        c_out = Circle(radius=R, color=WHITE, stroke_width=3).move_to(P_OUT)
        e_x1 = edge_between(P_IN, P_H1, BLUE)
        e_x2 = edge_between(P_IN, P_H2, BLUE)
        e_1o = edge_between(P_H1, P_OUT, GREEN)
        e_2o = edge_between(P_H2, P_OUT, GREEN)
        loss_box = RoundedRectangle(
            width=LOSS_W, height=LOSS_H, corner_radius=0.15, color=RED, stroke_width=3
        ).move_to(P_LOSS)
        arrow = Arrow(
            P_OUT + R * RIGHT,
            P_LOSS + (LOSS_W / 2) * LEFT,
            buff=0,
            color=WHITE,
            stroke_width=4,
        )
        loss_txt = MathTex("L", font_size=28, color=RED).move_to(P_LOSS)

        self.play(
            LaggedStart(
                Create(c_in),
                together(Create(e_x1), Create(e_x2)),
                together(Create(c_h1), Create(c_h2)),
                together(Create(e_1o), Create(e_2o)),
                Create(c_out),
                GrowArrow(arrow),
                together(Create(loss_box), FadeIn(loss_txt)),
                lag_ratio=0.6,
            ),
            run_time=3,
        )

        lab_x = label("x", [-6.0, 1.1, 0], TEAL)
        lab_h1 = label("h_1", [-3.6, 2.45, 0])
        lab_h2 = label("h_2", [-3.6, -1.65, 0])
        lab_yhat = label(r"\hat{y}", [-1.2, 1.1, 0])
        self.play(
            LaggedStart(
                *[FadeIn(m) for m in (lab_x, lab_h1, lab_h2, lab_yhat)], lag_ratio=0.25
            ),
            run_time=1.0,
        )
        cap = caption("One input, two hidden ReLU neurons, one output. No biases.")
        self.play(FadeIn(cap), run_time=0.5)
        self.wait(3.3)

        # ================= Beat 2: weights, input value, target (9 s) =================
        lab_w1 = label(rf"w_1 = {fmt(W1)}", [-5.2, 1.55, 0], BLUE)
        lab_w2 = label(rf"w_2 = {fmt(W2)}", [-5.2, -0.8, 0], BLUE)
        lab_v1 = label(rf"v_1 = {fmt(V1)}", [-2.0, 1.55, 0], GREEN)
        lab_v2 = label(rf"v_2 = {fmt(V2)}", [-2.3, -0.8, 0], GREEN)
        self.play(
            together(
                FadeOut(cap, run_time=0.5),
                LaggedStart(
                    *[Write(m) for m in (lab_w1, lab_w2, lab_v1, lab_v2)],
                    lag_ratio=0.35,
                    run_time=2.4,
                ),
            )
        )
        self.wait(0.3)
        val_in = circle_value(fmt(X), P_IN, TEAL)
        self.play(FadeIn(val_in, scale=0.6), run_time=0.7)
        self.wait(0.3)
        lab_y = label(rf"y = {fmt(Y)}", [1.0, -0.35, 0], GREY_A)
        self.play(FadeIn(lab_y), run_time=0.7)
        cap = caption(
            rf"Input $x = {fmt(X)}$, target $y = {fmt(Y)}$. These are the current weights."
        )
        self.play(FadeIn(cap), run_time=0.5)
        self.wait(4.0)

        # ================= Beat 3: forward to the hidden layer (14 s) =================
        d1 = Dot(e_x1.get_start(), radius=0.08, color=YELLOW)
        d2 = Dot(e_x2.get_start(), radius=0.08, color=YELLOW)
        self.play(FadeOut(cap), FadeIn(d1), FadeIn(d2), run_time=0.5)
        self.play(
            MoveAlongPath(d1, e_x1),
            MoveAlongPath(d2, e_x2),
            run_time=1.5,
            rate_func=smooth,
        )
        cap = caption("Forward pass: each neuron weights its input, then applies ReLU.")
        self.play(FadeOut(d1), FadeOut(d2), FadeIn(cap), run_time=0.5)

        l1 = panel_line(rf"z_1 = w_1 x = {fmt(W1)} \cdot {fmt(X)} = {fmt(Z1)}", 0)
        l2 = panel_line(
            r"h_1 = \mathrm{ReLU}(z_1) = \max(0, " + fmt(Z1) + r") = " + fmt(H1), 1
        )
        l3 = panel_line(rf"z_2 = w_2 x = {fmt(W2)} \cdot {fmt(X)} = {fmt(Z2)}", 2)
        l4 = panel_line(
            r"h_2 = \mathrm{ReLU}(z_2) = \max(0, " + fmt(Z2) + r") = " + fmt(H2), 3
        )
        val_h1 = circle_value(fmt(H1), P_H1, YELLOW)
        val_h2 = circle_value(fmt(H2), P_H2, YELLOW)

        self.play(Write(l1), run_time=1.3)
        self.wait(0.6)
        self.play(Write(l2), run_time=1.5)
        self.play(FadeIn(val_h1, scale=0.6), run_time=0.5)
        self.wait(0.6)
        self.play(Write(l3), run_time=1.3)
        self.wait(0.6)
        self.play(Write(l4), run_time=1.5)
        self.play(FadeIn(val_h2, scale=0.6), run_time=0.5)
        self.wait(3.0)

        # ================= Beat 4: forward to the output (10 s) =================
        self.play(FadeOut(VGroup(l1, l2, l3, l4)), FadeOut(cap), run_time=0.6)
        d1 = Dot(e_1o.get_start(), radius=0.08, color=YELLOW)
        d2 = Dot(e_2o.get_start(), radius=0.08, color=YELLOW)
        self.play(FadeIn(d1), FadeIn(d2), run_time=0.3)
        self.play(
            MoveAlongPath(d1, e_1o),
            MoveAlongPath(d2, e_2o),
            run_time=1.5,
            rate_func=smooth,
        )
        cap = caption("The output is a weighted sum of the hidden values.")
        self.play(FadeOut(d1), FadeOut(d2), FadeIn(cap), run_time=0.5)

        m1 = panel_line(r"\hat{y} = v_1 h_1 + v_2 h_2", 0)
        m2 = panel_line(
            rf"= {fmt(V1)} \cdot {fmt(H1)} + {par(V2)} \cdot {fmt(H2)} = {fmt(YHAT)}", 1
        )
        val_out = circle_value(fmt(YHAT), P_OUT, YELLOW)
        self.play(Write(m1), run_time=1.2)
        self.wait(0.5)
        self.play(Write(m2), run_time=1.5)
        self.play(FadeIn(val_out, scale=0.6), run_time=0.5)
        self.wait(3.4)

        # ================= Beat 5: the loss (10 s) =================
        self.play(FadeOut(VGroup(m1, m2)), FadeOut(cap), run_time=0.6)
        d = Dot(arrow.get_start(), radius=0.08, color=YELLOW)
        self.play(FadeIn(d), run_time=0.3)
        self.play(
            d.animate.move_to(P_LOSS + (LOSS_W / 2 - 0.15) * LEFT),
            run_time=1.0,
            rate_func=smooth,
        )
        cap = caption(
            rf"Prediction ${fmt(YHAT)}$, target ${fmt(Y)}$: the loss is ${fmt(LOSS)}$."
        )
        self.play(FadeOut(d), FadeIn(cap), run_time=0.5)

        n1 = panel_line(r"L = \tfrac{1}{2}(\hat{y} - y)^2", 0)
        n2 = panel_line(
            r"= \tfrac{1}{2}(" + fmt(YHAT) + " - " + fmt(Y) + r")^2 = " + fmt(LOSS), 1
        )
        loss_eq = MathTex("L", "=", fmt(LOSS), font_size=28, color=RED).move_to(P_LOSS)
        self.play(Write(n1), run_time=1.2)
        self.wait(0.5)
        self.play(Write(n2), run_time=1.5)
        self.play(TransformMatchingTex(loss_txt, loss_eq), run_time=0.8)
        self.wait(3.4)

        # ================= Beat 6: the question (7 s) =================
        self.play(FadeOut(VGroup(n1, n2)), FadeOut(cap), run_time=0.6)
        cap = caption(r"How should $w_1$ change to make $L$ smaller?")
        self.play(FadeIn(cap), run_time=0.5)
        self.wait(0.4)
        for _ in range(2):
            self.play(Indicate(lab_w1, scale_factor=1.3, color=YELLOW), run_time=1.0)
        # hold the hand-off picture
        self.wait(3.5)
