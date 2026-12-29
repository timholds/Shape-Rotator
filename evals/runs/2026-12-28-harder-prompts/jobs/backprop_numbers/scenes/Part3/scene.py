from manim import *
import numpy as np

# ---------------- numbers (computed, never typed by hand) ----------------
X_IN = 2.0
W1, W2 = 0.5, 1.5
V1, V2 = 2.0, -1.0
Y_T = 1.0


def relu(z):
    return max(0.0, z)


def relu_p(z):
    return 1.0 if z > 0 else 0.0


Z1, Z2 = W1 * X_IN, W2 * X_IN
H1V, H2V = relu(Z1), relu(Z2)
YHAT = V1 * H1V + V2 * H2V
LOSS = 0.5 * (YHAT - Y_T) ** 2
G_YHAT = YHAT - Y_T          # dL/dy-hat
G_H1 = G_YHAT * V1           # dL/dh_1
RP1 = relu_p(Z1)             # ReLU'(z_1)
G_Z1 = G_H1 * RP1            # dL/dz_1
G_W1 = G_Z1 * X_IN           # dL/dw_1
assert (Z1, H1V, Z2, H2V, YHAT, LOSS) == (1.0, 1.0, 3.0, 3.0, -1.0, 2.0)
assert (G_YHAT, G_H1, RP1, G_Z1, G_W1) == (-2.0, -4.0, 1.0, -4.0, -8.0)
assert G_YHAT * V1 * RP1 * X_IN == G_W1


def fmt(v):
    v = float(v)
    if abs(v - round(v)) < 1e-9:
        return str(int(round(v)))
    return f"{v:g}"


def par(v):
    return "(" + fmt(v) + ")"


# ---------------- style-guide layout ----------------
def P(x, y):
    return np.array([x, y, 0.0])


X_C = P(-6.0, 0.4)
H1_C = P(-3.6, 1.7)
H2_C = P(-3.6, -0.9)
O_C = P(-1.2, 0.4)
LOSS_C = P(1.0, 0.4)
RAD = 0.45
BOX_W, BOX_H = 1.6, 0.8
DIM = 0.3
PANEL_X = 2.2
PANEL_W = 4.6
PANEL_Y = [2.5, 1.55, 0.6, -0.35, -1.3]
TAG = 26


def unit(v):
    return v / np.linalg.norm(v)


def edge_ends(a, b):
    u = unit(b - a)
    return a + RAD * u, b - RAD * u


def panel_tex(*parts, y):
    m = MathTex(*parts, font_size=30, color=WHITE)
    if m.width > PANEL_W:
        m.scale(max(PANEL_W / m.width, 22 / 30))
    m.move_to(P(PANEL_X + m.width / 2, y))
    return m


def caption(text):
    c = Tex(text, font_size=30, color=WHITE)
    if c.width > 13.0:
        c.scale_to_fit_width(13.0)
    c.move_to(P(0.0, -3.3))
    return c


def tag(tex, x, y):
    return MathTex(tex, font_size=TAG, color=ORANGE).move_to(P(x, y))


def in_value(tex, color, center):
    m = MathTex(tex, font_size=28, color=color)
    if m.width > 0.72:
        m.scale_to_fit_width(0.72)
    return m.move_to(center)


def rider_tex(v, center):
    m = MathTex(fmt(v), font_size=TAG, color=ORANGE)
    m.add_background_rectangle(color=BLACK, opacity=1, buff=0.04)
    m.move_to(center)
    m.set_z_index(3)
    return m


class Track:
    """Piecewise-linear path, parametrised by arc length s."""

    def __init__(self, pts):
        self.pts = [np.array(p, dtype=float) for p in pts]
        self.cum = [0.0]
        for a, b in zip(self.pts[:-1], self.pts[1:]):
            self.cum.append(self.cum[-1] + float(np.linalg.norm(b - a)))

    def point(self, s):
        s = min(max(s, 0.0), self.cum[-1])
        for i in range(len(self.pts) - 1):
            if s <= self.cum[i + 1] or i == len(self.pts) - 2:
                seg = self.cum[i + 1] - self.cum[i]
                t = 0.0 if seg == 0 else (s - self.cum[i]) / seg
                return self.pts[i] + t * (self.pts[i + 1] - self.pts[i])


def window(a, b):
    def rf(t):
        if t <= a:
            return 0.0
        if t >= b:
            return 1.0
        return smooth((t - a) / (b - a))
    return rf


def t_for(frac):
    """Time fraction at which smooth(t) reaches frac."""
    lo, hi = 0.0, 1.0
    for _ in range(50):
        mid = 0.5 * (lo + hi)
        if smooth(mid) < frac:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


PROD = [r"\frac{\partial L}{\partial w_1}", "=", r"\frac{\partial L}{\partial \hat{y}}", r"\cdot",
        r"\frac{\partial \hat{y}}{\partial h_1}", r"\cdot", r"\frac{\partial h_1}{\partial z_1}", r"\cdot",
        r"\frac{\partial z_1}{\partial w_1}"]
EXPD = [r"\frac{\partial L}{\partial w_1}", "=", r"(\hat{y} - y)", r"\cdot", r"v_1", r"\cdot",
        r"\mathrm{ReLU}'(z_1)", r"\cdot", r"x"]


class Part3(Scene):
    def swap(self, old, new):
        self.play(FadeOut(old), run_time=0.3)
        self.play(FadeIn(new), run_time=0.5)
        return new

    def construct(self):
        # ---------- network, highlighted as scene 2 left it ----------
        u_xh1 = unit(H1_C - X_C)
        u_h1o = unit(O_C - H1_C)
        e_xh1 = Line(*edge_ends(X_C, H1_C), color=ORANGE, stroke_width=7)
        e_xh2 = Line(*edge_ends(X_C, H2_C), color=BLUE, stroke_width=4)
        e_h1o = Line(*edge_ends(H1_C, O_C), color=ORANGE, stroke_width=7)
        e_h2o = Line(*edge_ends(H2_C, O_C), color=GREEN, stroke_width=4)
        in_c = Circle(radius=RAD, color=TEAL, stroke_width=3).move_to(X_C)
        h1_c = Circle(radius=RAD, color=ORANGE, stroke_width=3).move_to(H1_C)
        h2_c = Circle(radius=RAD, color=WHITE, stroke_width=3).move_to(H2_C)
        out_c = Circle(radius=RAD, color=ORANGE, stroke_width=3).move_to(O_C)
        loss_box = RoundedRectangle(width=BOX_W, height=BOX_H, corner_radius=0.2,
                                    color=ORANGE, stroke_width=3).move_to(LOSS_C)
        arrow = Arrow(O_C + RAD * RIGHT, LOSS_C + BOX_W / 2 * LEFT, buff=0, color=ORANGE,
                      stroke_width=7, tip_length=0.2, max_tip_length_to_length_ratio=0.3,
                      max_stroke_width_to_length_ratio=10)

        lab_x = MathTex("x", font_size=26, color=TEAL).move_to(P(-6.0, 1.1))
        lab_h1 = MathTex("h_1", font_size=26, color=WHITE).move_to(P(-3.6, 2.45))
        lab_h2 = MathTex("h_2", font_size=26, color=WHITE).move_to(P(-3.6, -1.65))
        lab_yh = MathTex(r"\hat{y}", font_size=26, color=WHITE).move_to(P(-1.2, 1.1))
        w1_lab = MathTex("w_1 = " + fmt(W1), font_size=26, color=BLUE).move_to(P(-5.2, 1.55))
        w2_lab = MathTex("w_2 = " + fmt(W2), font_size=26, color=BLUE).move_to(P(-5.2, -0.8))
        v1_lab = MathTex("v_1 = " + fmt(V1), font_size=26, color=GREEN).move_to(P(-2.0, 1.55))
        v2_lab = MathTex("v_2 = " + fmt(V2), font_size=26, color=GREEN).move_to(P(-2.3, -0.8))
        y_lab = MathTex("y = " + fmt(Y_T), font_size=26, color=GREY_A).move_to(P(1.0, -0.35))
        val_in = in_value(fmt(X_IN), TEAL, X_C)
        val_h1 = in_value(fmt(H1V), YELLOW, H1_C)
        val_h2 = in_value(fmt(H2V), YELLOW, H2_C)
        val_out = in_value(fmt(YHAT), YELLOW, O_C)
        loss_txt = MathTex("L = " + fmt(LOSS), font_size=28, color=RED).move_to(LOSS_C)
        for m in (val_in, val_h1, val_h2, val_out, loss_txt):
            m.set_z_index(2)
        # h_2 branch dimmed (strokes only, so the circle stays unfilled)
        for m in (e_xh2, e_h2o, h2_c):
            m.set_stroke(opacity=DIM)
        for m in (val_h2, lab_h2, w2_lab, v2_lab):
            m.set_opacity(DIM)

        net = VGroup(e_xh1, e_xh2, e_h1o, e_h2o, arrow, in_c, h1_c, h2_c, out_c, loss_box,
                     lab_x, lab_h1, lab_h2, lab_yh, w1_lab, w2_lab, v1_lab, v2_lab, y_lab,
                     val_in, val_h1, val_h2, val_out, loss_txt)
        prod = panel_tex(*PROD, y=PANEL_Y[0])
        title = Tex("Backward pass, one link at a time", font_size=40).move_to(P(0, 3.4))

        # ---------- backward track of the dot, and where its number rides ----------
        P0 = LOSS_C + BOX_W / 2 * LEFT        # left side of the loss box
        P1 = O_C + RAD * RIGHT                # right side of the output circle
        P2 = O_C - RAD * u_h1o                # output circle, where the h_1 edge meets it
        P3 = H1_C + RAD * u_h1o               # h_1 circle, end of the h_1->output edge
        P4 = H1_C - RAD * u_xh1               # h_1 circle, end of the x->h_1 edge
        P5 = X_C + 0.68 * u_xh1               # on the x->h_1 edge, short of the input circle
        track = Track([P0, P1, P2, P3, P4, P5])
        sP = track.cum

        rtxt = rider_tex(G_YHAT, P0)
        hw, hh = rtxt.width / 2, rtxt.height / 2
        trail = 0.38                                           # rides on the line, just behind the dot

        def on_track(sv):
            return track.point(sv - trail)

        # resting places: each one clear of lines, circles and labels
        R1r = P(P0[0], LOSS_C[1] + BOX_H / 2 + 0.12 + hh)      # above the loss box corner
        R2r = P1 + P(hw + 0.22, 0.30)                          # above the arrow, right of the dot
        rest3 = P(H1_C[0] + RAD + 0.12 + hw, H1_C[1] - 0.04)   # beside h_1, off its circle
        R5r = P5 + P(0.0, 0.36)                                # under 'w_1 = 0.5', above the edge
        y_over_out = val_out.get_top()[1] + 0.06 + hh          # inside the output circle, over '-1'
        y_over1 = val_h1.get_top()[1] + 0.04 + hh              # inside h_1, over its '1'
        RK = [
            (sP[0], R1r),
            (sP[1], R2r),
            (sP[2], P(O_C[0], y_over_out)),
            (sP[2] + 0.30 + trail, on_track(sP[2] + 0.30 + trail)),
            (sP[3] - 0.40, on_track(sP[3] - 0.40)),
            (sP[3], rest3),
            (0.5 * (sP[3] + sP[4]), P(H1_C[0], y_over1)),
            (sP[4] + 0.30 + trail, on_track(sP[4] + 0.30 + trail)),
            (sP[5] - 0.50, on_track(sP[5] - 0.50)),
            (sP[5], R5r),
        ]
        ks = [k for k, _ in RK]
        rxs = [p[0] for _, p in RK]
        rys = [p[1] for _, p in RK]

        def rider_pos(sv):
            return P(np.interp(sv, ks, rxs), np.interp(sv, ks, rys))

        dot = Dot(radius=0.08, color=ORANGE).move_to(track.point(0.0))
        dot.set_z_index(1)
        rtxt.move_to(rider_pos(0.0))

        def ride(s0, s1):
            return [
                UpdateFromAlphaFunc(dot, lambda m, a: m.move_to(track.point(s0 + (s1 - s0) * a))),
                UpdateFromAlphaFunc(rtxt, lambda m, a: m.move_to(rider_pos(s0 + (s1 - s0) * a))),
            ]

        # ================= Beat 1: start at the loss =================
        self.play(FadeIn(VGroup(net, prod)), run_time=1.0)
        self.play(Write(title), run_time=1.0)
        self.play(FadeIn(dot, scale=0.5), FadeIn(rtxt), run_time=0.6)
        cap = caption(r"Start at the loss. Raising $\hat{y}$ would lower $L$: slope $"
                      + fmt(G_YHAT) + "$.")
        self.play(FadeIn(cap), run_time=0.5)
        self.play(*ride(sP[0], sP[1]), run_time=1.5)
        self.wait(0.3)
        out_tag = tag(fmt(G_YHAT), -1.2, -0.35)
        self.play(TransformFromCopy(rtxt[1], out_tag[0], path_arc=-0.5 * PI), run_time=0.9)
        L2 = panel_tex(r"\frac{\partial L}{\partial \hat{y}} = \hat{y} - y = " + fmt(YHAT)
                       + " - " + fmt(Y_T) + " = " + fmt(G_YHAT), y=PANEL_Y[1])
        self.play(Write(L2), run_time=1.5)
        self.wait(3.8)

        # ================= Beat 2: cross the v_1 edge =================
        cap = self.swap(cap, caption(r"Cross the edge back to $h_1$: multiply by its weight $v_1 = "
                                     + fmt(V1) + "$."))
        times2a = tag(r"\times " + fmt(V1), -2.6, 0.75)
        s_mid = sP[2] + float(np.linalg.norm(P2 - 0.5 * (H1_C + O_C)))
        s_past = sP[2] + float(np.linalg.norm(P2 - (H1_C + O_C) / 2)) + 0.5
        tm = t_for((s_mid - sP[1]) / (sP[3] - sP[1]))
        tp = t_for((s_past - sP[1]) / (sP[3] - sP[1]))
        self.play(*ride(sP[1], sP[3]),
                  FadeIn(times2a, rate_func=window(tm, tp)), run_time=2.0)
        self.play(Transform(rtxt, rider_tex(G_H1, rtxt.get_center())), run_time=0.5)
        self.wait(0.3)
        h1_tag = tag(fmt(G_H1), -3.6, 0.95)
        self.play(TransformFromCopy(rtxt[1], h1_tag[0], path_arc=0.4 * PI), run_time=0.8)
        self.wait(0.3)
        L3 = panel_tex(r"\frac{\partial L}{\partial h_1} = " + par(G_YHAT) + r" \cdot v_1 = "
                       + par(G_YHAT) + par(V1) + " = " + fmt(G_H1), y=PANEL_Y[2])
        self.play(Write(L3), run_time=1.5)
        self.wait(4.2)

        # ================= Beat 3: through the ReLU =================
        cap = self.swap(cap, caption(r"$z_1 = " + fmt(Z1) + r" > 0$, so ReLU's slope is " + fmt(RP1)
                                     + ": the signal passes unchanged."))
        self.play(FadeOut(times2a), run_time=0.5)
        times1 = tag(r"\times " + fmt(RP1), -2.8, 2.15)
        self.play(h1_c.animate(rate_func=there_and_back).set_fill(ORANGE, opacity=0.45).set_stroke(width=7),
                  FadeIn(times1), run_time=1.2)
        self.wait(0.4)
        self.play(rtxt.animate(rate_func=there_and_back).scale(1.2), run_time=0.8)
        self.wait(0.4)
        L4 = panel_tex(r"\frac{\partial L}{\partial z_1} = " + par(G_H1)
                       + r" \cdot \mathrm{ReLU}'(z_1) = " + par(G_H1) + par(RP1) + " = " + fmt(G_Z1),
                       y=PANEL_Y[3])
        self.play(Write(L4), run_time=1.5)
        self.wait(4.4)

        # ================= Beat 4: last link, multiply by x =================
        cap = self.swap(cap, caption(r"Last link: $z_1 = w_1 x$, so multiply by the input $x = "
                                     + fmt(X_IN) + "$."))
        self.play(FadeOut(times1), run_time=0.5)
        times2b = tag(r"\times " + fmt(X_IN), -4.6, 0.55)
        s_mid2 = sP[4] + float(np.linalg.norm(P4 - 0.5 * (X_C + H1_C)))
        tm2 = t_for((s_mid2 - sP[3]) / (sP[5] - sP[3]))
        self.play(*ride(sP[3], sP[5]),
                  FadeIn(times2b, rate_func=window(tm2 - 0.08, tm2 + 0.18)), run_time=2.0)
        self.play(Transform(rtxt, rider_tex(G_W1, rtxt.get_center())), run_time=0.5)
        self.wait(0.3)
        # the headline tag, drawn larger than the other tags so it can be read
        w1_tag = MathTex(r"\tfrac{\partial L}{\partial w_1} =", fmt(G_W1),
                         font_size=34, color=ORANGE)
        w1_tag.move_to(P(-5.2, max(2.1, w1_lab.get_top()[1] + 0.2 + w1_tag.height / 2)))
        self.remove(rtxt)
        self.add(rtxt[0], rtxt[1])
        self.play(FadeOut(dot), FadeOut(rtxt[0]), ReplacementTransform(rtxt[1], w1_tag[1]),
                  FadeIn(w1_tag[0]), run_time=1.0)
        L5 = panel_tex(r"\frac{\partial L}{\partial w_1} = " + par(G_Z1) + r" \cdot x = "
                       + par(G_Z1) + par(X_IN) + " = " + fmt(G_W1), y=PANEL_Y[4])
        self.play(Write(L5), run_time=1.5)
        self.wait(4.2)

        # ================= Beat 5: the whole product with numbers =================
        cap = self.swap(cap, caption("The first-layer gradient: the error times every slope on its path."))
        self.play(FadeOut(times2b), FadeOut(L2), FadeOut(L3), FadeOut(L4), FadeOut(L5), run_time=0.8)
        expd = panel_tex(*EXPD, y=PANEL_Y[0])
        self.play(
            AnimationGroup(*[ReplacementTransform(prod[j], expd[j]) for j in (0, 1, 3, 5, 7)]),
            LaggedStart(*[ReplacementTransform(prod[i], expd[i]) for i in (2, 4, 6, 8)], lag_ratio=0.6),
            run_time=3.0)
        num = panel_tex("= " + par(G_YHAT) + par(V1) + par(RP1) + par(X_IN) + r" = \,", fmt(G_W1),
                        y=PANEL_Y[1])
        self.play(Write(num), run_time=1.5)
        box = SurroundingRectangle(num[1], color=ORANGE, buff=0.07, stroke_width=3)
        self.play(Create(box), run_time=0.6)
        self.wait(5.3)
