from manim import *
import numpy as np

# ---------------- fixed numbers (style guide) ----------------
X_IN = 2.0
W1, W2 = 0.5, 1.5
V1, V2 = 2.0, -1.0
Y_T = 1.0
EPS = 0.01


def relu(z):
    return max(0.0, z)


def relu_p(z):
    return 1.0 if z > 0 else 0.0


def forward(w1, w2=W2, v1=V1, v2=V2, x=X_IN, y=Y_T):
    z1, z2 = w1 * x, w2 * x
    h1, h2 = relu(z1), relu(z2)
    yhat = v1 * h1 + v2 * h2
    loss = 0.5 * (yhat - y) ** 2
    return dict(z1=z1, z2=z2, h1=h1, h2=h2, yhat=yhat, L=loss)


F0 = forward(W1)            # original forward pass
F1 = forward(W1 + EPS)      # nudged forward pass
DL = F1["L"] - F0["L"]

# backward pass
G_YHAT = F0["yhat"] - Y_T                       # dL/dyhat
G_V1 = G_YHAT * F0["h1"]                        # dL/dv1
G_V2 = G_YHAT * F0["h2"]                        # dL/dv2
G_Z1 = G_YHAT * V1 * relu_p(F0["z1"])           # dL/dz1
G_W1 = G_Z1 * X_IN                              # dL/dw1
G_Z2 = G_YHAT * V2 * relu_p(F0["z2"])           # dL/dz2
G_W2 = G_Z2 * X_IN                              # dL/dw2


def fnum(v, nd=None):
    if nd is not None:
        return f"{v:.{nd}f}"
    if abs(v - round(v)) < 1e-9:
        return str(int(round(v)))
    return f"{v:g}"


# sanity checks against the plan's must_be_correct
assert fnum(F0["h1"]) == "1" and fnum(F0["h2"]) == "3"
assert fnum(F0["yhat"]) == "-1" and fnum(F0["L"]) == "2"
assert fnum(F1["h1"], 2) == "1.02" and fnum(F1["yhat"], 2) == "-0.96"
assert fnum(F1["L"], 4) == "1.9208" and fnum(DL, 4) == "-0.0792"
assert fnum(F1["h2"]) == "3"
assert [fnum(g) for g in (G_YHAT, G_V1, G_V2, G_Z1, G_W1, G_W2)] == [
    "-2", "-2", "-6", "-4", "-8", "4"]

# ---------------- layout (style guide) ----------------
R = 0.45


def pt(x, y):
    return np.array([x, y, 0.0])


P_IN = pt(-6.0, 0.4)
P_H1 = pt(-3.6, 1.7)
P_H2 = pt(-3.6, -0.9)
P_OUT = pt(-1.2, 0.4)
P_LOSS = pt(1.0, 0.4)
BOX_W, BOX_H = 1.6, 0.8

POS = dict(
    lab_x=pt(-6.0, 1.1), lab_h1=pt(-3.6, 2.45), lab_h2=pt(-3.6, -1.65),
    lab_out=pt(-1.2, 1.1),
    lab_w1=pt(-5.2, 1.55), lab_w2=pt(-5.2, -0.8),
    lab_v1=pt(-2.0, 1.55), lab_v2=pt(-2.3, -0.8),
    y=pt(1.0, -0.35),
    tag_out=pt(-1.2, -0.35),
    tag_w1=pt(-5.2, 2.05), tag_v1=pt(-2.0, 2.05),
    tag_w2=pt(-5.2, -1.3), tag_v2=pt(-2.3, -1.3),
)

PANEL_X = 2.2
PANEL_MAXW = 4.5
PANEL_YS = [2.5, 1.55, 0.6, -0.35, -1.3]


def edge_ends(a, b):
    d = (b - a) / np.linalg.norm(b - a)
    return a + R * d, b - R * d


def ang(center, p):
    v = p - center
    return float(np.arctan2(v[1], v[0]))


def fit_circle(m, rmax=0.39):
    hd = np.hypot(m.width / 2, m.height / 2)
    if hd > rmax:
        m.scale(rmax / hd)
    return m


def circle_value(s, center, color=YELLOW):
    m = MathTex(s, font_size=28, color=color)
    fit_circle(m)
    return m.move_to(center)


def loss_value(s):
    m = MathTex(s, font_size=28, color=RED)
    if m.width > 1.4:
        m.scale_to_fit_width(1.4)
    return m.move_to(P_LOSS)


def label(s, pos, color=WHITE, size=26):
    return MathTex(s, font_size=size, color=color).move_to(pos)


def panel_lines(strs, ys, size=30):
    ms = [MathTex(s, font_size=size) for s in strs]
    f = min([1.0] + [PANEL_MAXW / m.width for m in ms])
    for m, y in zip(ms, ys):
        m.scale(f)
        m.move_to(pt(PANEL_X + m.width / 2, y))
    return ms


def caption(s):
    c = Tex(s, font_size=30)
    if c.width > 12.8:
        c.scale_to_fit_width(12.8)
    return c.move_to(pt(0, -3.3))


def polyline(points):
    p = VMobject()
    p.set_points_as_corners([np.array(q) for q in points])
    return p


def arc_points(center, a0, a1, n=14):
    return [center + R * np.array([np.cos(t), np.sin(t), 0.0])
            for t in np.linspace(a0, a1, n)]


def delayed(d):
    return lambda t: smooth(min(1.0, max(0.0, (t - d) / (1.0 - d))))


def build_network():
    n = {}
    n["c_in"] = Circle(radius=R, color=TEAL, stroke_width=3).move_to(P_IN)
    n["c_h1"] = Circle(radius=R, color=WHITE, stroke_width=3).move_to(P_H1)
    n["c_h2"] = Circle(radius=R, color=WHITE, stroke_width=3).move_to(P_H2)
    n["c_out"] = Circle(radius=R, color=WHITE, stroke_width=3).move_to(P_OUT)
    for key, a, b, col in [("e_xh1", P_IN, P_H1, BLUE), ("e_xh2", P_IN, P_H2, BLUE),
                           ("e_h1o", P_H1, P_OUT, GREEN), ("e_h2o", P_H2, P_OUT, GREEN)]:
        s, e = edge_ends(a, b)
        n[key] = Line(s, e, color=col, stroke_width=4)
    n["arrow"] = Arrow(P_OUT + R * RIGHT, P_LOSS + (BOX_W / 2) * LEFT, buff=0,
                       color=WHITE, stroke_width=4)
    n["box"] = RoundedRectangle(width=BOX_W, height=BOX_H, corner_radius=0.15,
                                color=RED, stroke_width=3).move_to(P_LOSS)
    n["loss"] = loss_value("L = " + fnum(F0["L"]))
    n["lab_x"] = label("x", POS["lab_x"], TEAL)
    n["lab_h1"] = label("h_1", POS["lab_h1"])
    n["lab_h2"] = label("h_2", POS["lab_h2"])
    n["lab_out"] = label(r"\hat{y}", POS["lab_out"])
    n["lab_w1"] = label("w_1 = " + fnum(W1), POS["lab_w1"], BLUE)
    n["lab_w2"] = label("w_2 = " + fnum(W2), POS["lab_w2"], BLUE)
    n["lab_v1"] = label("v_1 = " + fnum(V1), POS["lab_v1"], GREEN)
    n["lab_v2"] = label("v_2 = " + fnum(V2), POS["lab_v2"], GREEN)
    n["val_in"] = circle_value(fnum(X_IN), P_IN, TEAL)
    n["val_h1"] = circle_value(fnum(F0["h1"]), P_H1)
    n["val_h2"] = circle_value(fnum(F0["h2"]), P_H2)
    n["val_out"] = circle_value(fnum(F0["yhat"]), P_OUT)
    n["y"] = label("y = " + fnum(Y_T), POS["y"], GREY_A)
    return n


def build_key():
    parts = [r"\frac{\partial L}{\partial w_1}", "=",
             r"(\hat{y} - y)\, v_1\, \mathrm{ReLU}'(z_1)", r"\cdot", "x",
             "=", fnum(G_W1)]
    maxw = 4.2
    full = MathTex(*parts, font_size=30)
    if 30 * min(1.0, maxw / full.width) >= 22:
        row1 = full.scale(min(1.0, maxw / full.width))
        row2 = None
    else:
        # too wide for one line at a readable size: put the final "= -8" on a
        # second line, aligned under the first "="
        row1 = MathTex(*parts[:5], font_size=30)
        f = min(1.0, maxw / row1.width)
        row1.scale(f)
        row2 = MathTex(*parts[5:], font_size=30).scale(f)
    yb = row1.get_bottom()[1]
    c = row1[2]
    span1 = Line(pt(c.get_left()[0], yb), pt(c.get_right()[0], yb))
    xm = row1[4]
    hw = max(xm.width / 2 + 0.1, 0.25)
    span2 = Line(pt(xm.get_x() - hw, yb), pt(xm.get_x() + hw, yb))
    b1 = Brace(span1, DOWN, buff=0.08)
    b2 = Brace(span2, DOWN, buff=0.08)
    l1 = MathTex(r"\partial L / \partial z_1 \,=\, " + fnum(G_Z1),
                 font_size=24).next_to(b1, DOWN, buff=0.1)
    l2 = MathTex(r"=\, " + fnum(X_IN), font_size=24).next_to(b2, DOWN, buff=0.1)
    l2.set_y(l1.get_y())
    members = [row1, b1, b2, l1, l2]
    if row2 is not None:
        row2.next_to(VGroup(l1, l2), DOWN, buff=0.25)
        row2.align_to(row1[1], LEFT)
        members.append(row2)
    grp = VGroup(*members).move_to(pt(4.5, 1.0))
    return row1, row2, b1, b2, l1, l2, grp


class Part4(Scene):
    def construct(self):
        n = build_network()
        tag_w1 = label(r"\tfrac{\partial L}{\partial w_1} = " + fnum(G_W1),
                       POS["tag_w1"], ORANGE)
        order = ["e_xh1", "e_xh2", "e_h1o", "e_h2o", "c_in", "c_h1", "c_h2", "c_out",
                 "arrow", "box", "loss", "lab_x", "lab_h1", "lab_h2", "lab_out",
                 "lab_w1", "lab_w2", "lab_v1", "lab_v2",
                 "val_in", "val_h1", "val_h2", "val_out", "y"]
        self.play(*[FadeIn(n[k]) for k in order], FadeIn(tag_w1), run_time=1.0)
        title = Tex("Check it, then get every gradient", font_size=40).move_to(pt(0, 3.4))
        self.play(Write(title), run_time=1.2)
        self.wait(0.3)

        # ---------- Beat 1: nudge w1 by 0.01 and redo the forward pass ----------
        w1_new = label("w_1 = " + fnum(W1 + EPS), POS["lab_w1"], BLUE)
        self.play(ReplacementTransform(n["lab_w1"], w1_new), run_time=0.8)
        self.play(Indicate(w1_new, color=YELLOW, scale_factor=1.1), run_time=0.8)
        p1 = panel_lines([
            r"w_1: " + fnum(W1) + r" \to " + fnum(W1 + EPS),
            r"L: " + fnum(F0["L"]) + r" \to " + fnum(F1["L"], 4),
            r"\Delta L = " + fnum(DL, 4) + r" \approx " + fnum(G_W1)
            + r" \times " + fnum(EPS),
        ], PANEL_YS[:3])
        self.play(Write(p1[0]), run_time=1.0)

        h1_new = circle_value(fnum(F1["h1"], 2), P_H1)
        out_new = circle_value(fnum(F1["yhat"], 2), P_OUT)
        loss_new = loss_value("L = " + fnum(F1["L"], 4))
        hops = [
            (edge_ends(P_IN, P_H1), n["val_h1"], h1_new),
            (edge_ends(P_H1, P_OUT), n["val_out"], out_new),
            ((P_OUT + R * RIGHT, P_LOSS + (BOX_W / 2) * LEFT), n["loss"], loss_new),
        ]
        for (a, b), old, new in hops:
            d = Dot(a, radius=0.08, color=YELLOW)
            self.add(d)
            self.play(d.animate.move_to(b), run_time=0.8, rate_func=linear)
            self.play(FadeOut(d), ReplacementTransform(old, new), run_time=0.5)
        self.play(Write(p1[1]), run_time=1.0)
        self.play(Write(p1[2]), run_time=1.0)
        cap1 = caption(r"Nudge $w_1$ up by 0.01: $L$ drops by about $8 \times 0.01$.")
        self.play(FadeIn(cap1), run_time=0.5)
        self.wait(3.5)

        # ---------- Beat 2: one backward pass gives every gradient ----------
        w1_orig = label("w_1 = " + fnum(W1), POS["lab_w1"], BLUE)
        h1_orig = circle_value(fnum(F0["h1"]), P_H1)
        out_orig = circle_value(fnum(F0["yhat"]), P_OUT)
        loss_orig = loss_value("L = " + fnum(F0["L"]))
        self.play(
            ReplacementTransform(w1_new, w1_orig),
            ReplacementTransform(h1_new, h1_orig),
            ReplacementTransform(out_new, out_orig),
            ReplacementTransform(loss_new, loss_orig),
            *[FadeOut(m) for m in p1], FadeOut(cap1),
            run_time=1.2,
        )
        tag_out = label(fnum(G_YHAT), POS["tag_out"], ORANGE)
        s1, e1 = edge_ends(P_H1, P_OUT)     # e1: output end of h1->output edge
        s2, e2 = edge_ends(P_H2, P_OUT)
        xs1, xe1 = edge_ends(P_IN, P_H1)    # xe1: h1 end of x->h1 edge
        xs2, xe2 = edge_ends(P_IN, P_H2)
        d1 = Dot(e1, radius=0.08, color=ORANGE)
        d2 = Dot(e2, radius=0.08, color=ORANGE)
        self.play(FadeIn(tag_out), FadeIn(d1), FadeIn(d2), run_time=0.6)
        cap2 = caption(r"One backward pass reuses the same $-2$ for every weight.")
        self.play(FadeIn(cap2), run_time=0.5)
        self.wait(0.6)

        # back along the green edges, round the hidden circle (not across its value)
        path1a = polyline([e1] + arc_points(P_H1, ang(P_H1, s1), ang(P_H1, xe1)))
        path2a = polyline([e2] + arc_points(P_H2, ang(P_H2, s2), ang(P_H2, xe2)))
        path1b = polyline([xe1, xs1])
        path2b = polyline([xe2, xs2])
        tag_v1 = label(r"\tfrac{\partial L}{\partial v_1} = " + fnum(G_V1),
                       POS["tag_v1"], ORANGE)
        tag_v2 = label(r"\tfrac{\partial L}{\partial v_2} = " + fnum(G_V2),
                       POS["tag_v2"], ORANGE)
        tag_w2 = label(r"\tfrac{\partial L}{\partial w_2} = " + fnum(G_W2),
                       POS["tag_w2"], ORANGE)
        self.play(
            MoveAlongPath(d1, path1a, rate_func=linear),
            MoveAlongPath(d2, path2a, rate_func=linear),
            FadeIn(tag_v1, rate_func=delayed(0.35)),
            FadeIn(tag_v2, rate_func=delayed(0.35)),
            run_time=1.7,
        )
        self.play(
            MoveAlongPath(d1, path1b, rate_func=linear),
            MoveAlongPath(d2, path2b, rate_func=linear),
            FadeIn(tag_w2, rate_func=delayed(0.4)),
            run_time=1.1,
        )
        self.play(FadeOut(d1), FadeOut(d2),
                  Indicate(tag_w1, color=ORANGE, scale_factor=1.15), run_time=0.9)

        p2 = panel_lines([
            r"\frac{\partial L}{\partial v_1} = (" + fnum(G_YHAT) + r")\, h_1 = ("
            + fnum(G_YHAT) + ")(" + fnum(F0["h1"]) + ") = " + fnum(G_V1),
            r"\frac{\partial L}{\partial v_2} = (" + fnum(G_YHAT) + r")\, h_2 = ("
            + fnum(G_YHAT) + ")(" + fnum(F0["h2"]) + ") = " + fnum(G_V2),
            r"\frac{\partial L}{\partial w_2} = (" + fnum(G_YHAT) + ")(" + fnum(V2)
            + ")(" + fnum(relu_p(F0["z2"])) + ")(" + fnum(X_IN) + ") = " + fnum(G_W2),
        ], PANEL_YS[:3])
        for m in p2:
            self.play(Write(m), run_time=1.3)
            self.wait(0.3)
        self.wait(3.8)

        # ---------- Beat 3: the rule ----------
        row1, row2, b1, b2, l1, l2, key_grp = build_key()
        self.play(*[FadeOut(m) for m in p2], FadeOut(cap2), run_time=0.6)
        if row2 is None:
            self.play(Write(row1), run_time=2.2)
        else:
            self.play(Write(row1), run_time=1.6)
            self.play(Write(row2), run_time=0.6)
        self.play(LaggedStart(GrowFromCenter(b1), FadeIn(l1),
                              GrowFromCenter(b2), FadeIn(l2), lag_ratio=0.3),
                  run_time=1.4)
        cap3 = caption(r"A weight's gradient: error arriving at its neuron $\times$ its input.")
        self.play(FadeIn(cap3), run_time=0.5)
        self.wait(1.0)
        rect = SurroundingRectangle(key_grp, color=ORANGE, buff=0.15)
        self.play(Create(rect), run_time=0.8)
        self.play(LaggedStart(
            Indicate(n["e_xh1"], color=ORANGE, scale_factor=1.1),
            Indicate(n["c_h1"], color=ORANGE, scale_factor=1.1),
            Indicate(tag_w1, color=ORANGE, scale_factor=1.15),
            lag_ratio=0.35), run_time=1.8)
        self.wait(4.0)
