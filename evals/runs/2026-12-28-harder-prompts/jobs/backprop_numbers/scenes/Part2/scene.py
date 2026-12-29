from manim import *
import numpy as np

# ---------------- style-guide constants ----------------
P_IN = np.array([-6.0, 0.4, 0.0])
P_H1 = np.array([-3.6, 1.7, 0.0])
P_H2 = np.array([-3.6, -0.9, 0.0])
P_OUT = np.array([-1.2, 0.4, 0.0])
P_LOSS = np.array([1.0, 0.4, 0.0])
R = 0.45

PANEL_X = 2.2
PANEL_MAXW = 4.55          # keeps the right edge inside x = 6.75
PANEL_FS = 30
PANEL_MIN_SCALE = 22 / 30  # never smaller than size 22
CAP_Y = -3.3

# fixed numbers (style guide)
X_VAL, W1, W2, V1, V2, Y_T = 2, 0.5, 1.5, 2, -1, 1
Z1, Z2 = W1 * X_VAL, W2 * X_VAL
H1, H2 = max(0.0, Z1), max(0.0, Z2)
Y_HAT = V1 * H1 + V2 * H2
LOSS = 0.5 * (Y_HAT - Y_T) ** 2


def fmt(v):
    v = float(v)
    return str(int(round(v))) if abs(v - round(v)) < 1e-9 else f"{v:g}"


def edge_between(a, b, color):
    d = b - a
    u = d / np.linalg.norm(d)
    return Line(a + u * R, b - u * R, color=color, stroke_width=4)


def panel_line(parts, y):
    m = MathTex(*parts, font_size=PANEL_FS, color=WHITE)
    if m.width > PANEL_MAXW:
        m.scale(max(PANEL_MAXW / m.width, PANEL_MIN_SCALE))
    m.move_to(np.array([PANEL_X, y, 0.0]), aligned_edge=LEFT)
    return m


def caption(text):
    c = Tex(text, font_size=30, color=WHITE)
    if c.width > 13.0:
        c.scale_to_fit_width(13.0)
    c.move_to(np.array([0.0, CAP_Y, 0.0]))
    return c


def circle_value(tex, center, color):
    m = MathTex(tex, font_size=28, color=color)
    if m.width > 0.62:
        m.scale_to_fit_width(0.62)
    # make sure every glyph (minus sign included) carries the colour
    m.set_color(color)
    for sm in m.family_members_with_points():
        sm.set_fill(color, opacity=1)
        sm.set_stroke(color, width=0)
    m.move_to(center)
    return m


class Part2(Scene):
    def construct(self):
        # ---------------- network (end picture of scene 1) ----------------
        c_in = Circle(radius=R, color=TEAL, stroke_width=3).move_to(P_IN)
        c_h1 = Circle(radius=R, color=WHITE, stroke_width=3).move_to(P_H1)
        c_h2 = Circle(radius=R, color=WHITE, stroke_width=3).move_to(P_H2)
        c_out = Circle(radius=R, color=WHITE, stroke_width=3).move_to(P_OUT)

        e_xh1 = edge_between(P_IN, P_H1, BLUE)
        e_xh2 = edge_between(P_IN, P_H2, BLUE)
        e_h1o = edge_between(P_H1, P_OUT, GREEN)
        e_h2o = edge_between(P_H2, P_OUT, GREEN)

        loss_box = RoundedRectangle(
            width=1.6, height=0.8, corner_radius=0.15, color=RED, stroke_width=3
        ).move_to(P_LOSS)
        arrow = Arrow(
            P_OUT + RIGHT * R, loss_box.get_left(), buff=0, color=WHITE, stroke_width=4
        )
        loss_txt = MathTex(f"L = {fmt(LOSS)}", font_size=28, color=RED).move_to(P_LOSS)

        lab_x = MathTex("x", font_size=26, color=TEAL).move_to([-6.0, 1.1, 0])
        lab_h1 = MathTex("h_1", font_size=26, color=WHITE).move_to([-3.6, 2.45, 0])
        lab_h2 = MathTex("h_2", font_size=26, color=WHITE).move_to([-3.6, -1.65, 0])
        lab_yh = MathTex(r"\hat{y}", font_size=26, color=WHITE).move_to([-1.2, 1.1, 0])

        lab_w1 = MathTex(f"w_1 = {fmt(W1)}", font_size=26, color=BLUE).move_to([-5.2, 1.55, 0])
        lab_w2 = MathTex(f"w_2 = {fmt(W2)}", font_size=26, color=BLUE).move_to([-5.2, -0.8, 0])
        lab_v1 = MathTex(f"v_1 = {fmt(V1)}", font_size=26, color=GREEN).move_to([-2.0, 1.55, 0])
        lab_v2 = MathTex(f"v_2 = {fmt(V2)}", font_size=26, color=GREEN).move_to([-2.3, -0.8, 0])
        lab_y = MathTex(f"y = {fmt(Y_T)}", font_size=26, color=GREY_A).move_to([1.0, -0.35, 0])

        val_in = circle_value(fmt(X_VAL), P_IN, TEAL)
        val_h1 = circle_value(fmt(H1), P_H1, YELLOW)
        val_h2 = circle_value(fmt(H2), P_H2, YELLOW)
        val_out = circle_value(fmt(Y_HAT), P_OUT, YELLOW)

        network = VGroup(
            e_xh1, e_xh2, e_h1o, e_h2o, arrow,
            c_in, c_h1, c_h2, c_out, loss_box, loss_txt,
            lab_x, lab_h1, lab_h2, lab_yh,
            lab_w1, lab_w2, lab_v1, lab_v2, lab_y,
            val_in, val_h1, val_h2, val_out,
        )

        # ---------------- beat 1 (8 s) ----------------
        self.play(FadeIn(network), run_time=1.0)
        title = Tex(r"Which path does $w_1$ take to the loss?", font_size=40, color=WHITE)
        title.move_to([0, 3.4, 0])
        self.play(Write(title), run_time=1.5)

        line1 = panel_line([r"\frac{\partial L}{\partial w_1}", r"=", r"\; ?"], 2.5)
        self.play(Write(line1), run_time=1.2)

        cap1 = caption(r"We want the slope of $L$ with respect to $w_1$.")
        self.play(FadeIn(cap1), run_time=0.5)
        self.wait(3.8)

        # ---------------- beat 2 (10 s): light the path, dim h_2 branch ----------------
        cap2 = caption(r"$w_1$ reaches the loss along a single path.")
        self.play(FadeOut(cap1), FadeIn(cap2), run_time=0.5)

        dep = panel_line(
            [r"w_1", r"\to", r"z_1", r"\to", r"h_1", r"\to", r"\hat{y}", r"\to", r"L"], 1.55
        )
        dg = [
            VGroup(dep[0], dep[1], dep[2]),  # w_1 -> z_1   (x->h_1 edge)
            VGroup(dep[3], dep[4]),          # -> h_1       (h_1 neuron)
            VGroup(dep[5], dep[6]),          # -> y-hat     (h_1->out edge, output)
            VGroup(dep[7], dep[8]),          # -> L         (arrow, loss box)
        ]

        light = Succession(
            AnimationGroup(
                e_xh1.animate.set_stroke(ORANGE, width=7), Write(dg[0]), run_time=0.8
            ),
            AnimationGroup(
                c_h1.animate.set_stroke(ORANGE), Write(dg[1]), run_time=0.6
            ),
            AnimationGroup(
                Succession(
                    e_h1o.animate(run_time=0.5).set_stroke(ORANGE, width=7),
                    c_out.animate(run_time=0.4).set_stroke(ORANGE),
                ),
                Write(dg[2], run_time=0.9),
            ),
            AnimationGroup(
                arrow.animate.set_color(ORANGE),
                loss_box.animate.set_stroke(ORANGE),
                Write(dg[3]),
                run_time=0.7,
            ),
        )
        dim = AnimationGroup(
            e_xh2.animate.set_stroke(opacity=0.3),
            e_h2o.animate.set_stroke(opacity=0.3),
            c_h2.animate.set_stroke(opacity=0.3),
            val_h2.animate.set_opacity(0.3),
            lab_h2.animate.set_opacity(0.3),
            lab_w2.animate.set_opacity(0.3),
            lab_v2.animate.set_opacity(0.3),
            run_time=3.0,
        )
        self.play(light, dim)
        # keep the dependency line as one object on screen
        self.remove(*dg)
        self.add(dep)
        self.wait(5.5)

        # ---------------- beat 3 (9 s): chain-rule product ----------------
        cap3 = caption(r"Chain rule: multiply the slopes of the links along the path.")
        self.play(FadeOut(dep), FadeOut(cap2), FadeIn(cap3), run_time=0.6)

        prod = panel_line(
            [
                r"\frac{\partial L}{\partial w_1}", r"=",
                r"\frac{\partial L}{\partial \hat{y}}", r"\cdot",
                r"\frac{\partial \hat{y}}{\partial h_1}", r"\cdot",
                r"\frac{\partial h_1}{\partial z_1}", r"\cdot",
                r"\frac{\partial z_1}{\partial w_1}",
            ],
            2.5,
        )
        self.play(TransformMatchingTex(line1, prod), run_time=2.0)
        self.wait(6.0)

        # ---------------- beat 4 (16 s): the four local slopes ----------------
        slopes = [
            panel_line([r"\frac{\partial L}{\partial \hat{y}}", r"=", r"\hat{y} - y"], 1.55),
            panel_line([r"\frac{\partial \hat{y}}{\partial h_1}", r"=", r"v_1"], 0.6),
            panel_line([r"\frac{\partial h_1}{\partial z_1}", r"=", r"\mathrm{ReLU}'(z_1)"], -0.35),
            panel_line([r"\frac{\partial z_1}{\partial w_1}", r"=", r"x"], -1.3),
        ]
        factor_idx = [2, 4, 6, 8]
        # the link on the network that each factor lives on (ORANGE highlight box)
        link_groups = [
            (VGroup(arrow, loss_box, loss_txt), 0.12),                 # dL/dy-hat
            (VGroup(e_h1o, lab_v1), 0.15),                             # dy-hat/dh_1
            (VGroup(c_h1, val_h1, lab_h1), 0.15),                      # dh_1/dz_1
            (VGroup(e_xh1, c_in, val_in, lab_x, lab_w1), 0.15),        # dz_1/dw_1
        ]
        flash_targets = [
            [VGroup(loss_box, loss_txt)],
            [lab_v1],
            [val_h1],
            [VGroup(c_in, val_in)],
        ]
        cap4 = caption(r"Each slope needs only the numbers right at that link.")

        for i in range(4):
            ul = Underline(prod[factor_idx[i]], buff=0.08, color=ORANGE, stroke_width=4)
            grp, b = link_groups[i]
            box = SurroundingRectangle(grp, buff=b, color=ORANGE, stroke_width=4)
            self.play(
                Write(slopes[i]),
                Create(ul),
                Create(box),
                *[Indicate(m, color=ORANGE, scale_factor=1.15) for m in flash_targets[i]],
                run_time=1.3,
            )
            if i == 0:
                self.play(FadeOut(cap3), FadeIn(cap4), run_time=0.5)
                self.wait(2.2)
            else:
                self.wait(1.8)
            self.play(FadeOut(ul), FadeOut(box), run_time=0.4)
        self.wait(1.0)

        # ---------------- beat 5 (6 s): backward arrow ----------------
        cap5 = caption(r"Backprop multiplies them starting at the loss, moving backward.")
        self.play(FadeOut(cap4), FadeIn(cap5), run_time=0.5)
        back = Arrow(
            np.array([1.6, -2.4, 0.0]), np.array([-6.4, -2.4, 0.0]),
            buff=0, color=ORANGE, stroke_width=6,
        )
        self.play(GrowArrow(back), run_time=1.5)
        self.wait(4.0)
