from manim import *
import numpy as np

# Layout: the whole figure (C and x) is scaled uniformly by S and shifted, so the
# inflated ball fits under the statement and the orbit of x stays above the caption.
# A uniform scale keeps every angle (and so every on-screen number) unchanged.
S = 0.7
SHIFT = np.array([-0.83, -0.99])
VERTS = [S * np.array(v) + SHIFT for v in [(-1.5, -1.5), (1.0, -2.0), (2.2, -0.2), (0.8, 1.6), (-1.8, 0.6)]]
X0 = S * np.array([3.8, 1.8]) + SHIFT

# Path of x in the "move x" beat: an ellipse around C that starts and ends at X0
# (no jump) and stays between the statement and the caption.
ORBIT_C = np.array([-0.5, -0.85])
ORBIT_B = 2.15
ORBIT_A = (X0[0] - ORBIT_C[0]) / np.sqrt(1 - ((X0[1] - ORBIT_C[1]) / ORBIT_B) ** 2)
ORBIT_PHASE = np.arctan2((X0[1] - ORBIT_C[1]) / ORBIT_B, (X0[0] - ORBIT_C[0]) / ORBIT_A)


def project_onto_polygon(x, verts):
    """Closest point of a convex polygon to a point outside it."""
    best, best_d = None, np.inf
    for a, b in zip(verts, verts[1:] + verts[:1]):
        d = b - a
        t = np.clip(np.dot(x - a, d) / np.dot(d, d), 0.0, 1.0)
        p = a + t * d
        if np.linalg.norm(x - p) < best_d:
            best, best_d = p, np.linalg.norm(x - p)
    return best


def p3(v):
    return np.array([v[0], v[1], 0.0])


def _foot_and_normal(x):
    p = project_onto_polygon(x, VERTS)
    return p, (x - p) / np.linalg.norm(x - p)


def x_label_pos(x):
    """Beside x, perpendicular to the segment x-p: never on the segment, C or the caption."""
    p, u = _foot_and_normal(x)
    return p3(x + 0.33 * np.array([-u[1], u[0]]))


def p_label_pos(x):
    """Outside C, between the segment p-x and the edge through p (x-p turned by -45 degrees)."""
    p, u = _foot_and_normal(x)
    return p3(p + 0.38 * np.array([u[0] + u[1], u[1] - u[0]]) / np.sqrt(2))


class HilbertProjection(Scene):
    def construct(self):
        title = Text("The Hilbert projection theorem", font_size=40).to_edge(UP, buff=0.3)
        statement = Tex(r"For a closed convex set $C$ and any point $x$,\\"
                        r"there is exactly one closest point $p \in C$.", font_size=32)
        statement.next_to(title, DOWN, buff=0.2)
        self.play(Write(title), FadeIn(statement))

        C = Polygon(*[p3(v) for v in VERTS], color=BLUE, fill_opacity=0.35)
        c_label = MathTex("C", font_size=44, color=BLUE).move_to(C.get_center()).set_z_index(1)
        x_dot = Dot(p3(X0), color=YELLOW).set_z_index(1)
        x_label = MathTex("x", font_size=40, color=YELLOW).move_to(x_label_pos(X0))
        self.play(DrawBorderThenFill(C), Write(c_label))
        self.play(FadeIn(x_dot), Write(x_label))

        # Inflate a ball around x until it first touches C.
        p = project_onto_polygon(X0, VERTS)
        dist = np.linalg.norm(X0 - p)
        r = ValueTracker(0.01)
        ball = always_redraw(lambda: Circle(radius=r.get_value(), color=YELLOW, stroke_width=2).move_to(p3(X0)))
        inflate = Tex("Inflate a ball around $x$ until it touches $C$", font_size=32).to_edge(DOWN, buff=0.3)
        self.add(ball)
        self.play(FadeIn(inflate))
        self.play(r.animate.set_value(dist), run_time=3, rate_func=linear)
        p_dot = Dot(p3(p), color=RED).set_z_index(1)
        p_label = MathTex("p", font_size=40, color=RED).move_to(p_label_pos(X0))
        seg = DashedLine(p3(X0), p3(p), color=YELLOW)
        once = Tex(r"Convexity: the first contact is a single point $p$", font_size=32).move_to(inflate)
        self.play(FadeIn(p_dot), Write(p_label), Create(seg), FadeOut(inflate), FadeIn(once))
        self.wait(1.5)
        self.play(FadeOut(ball), FadeOut(once))

        # The obtuse-angle characterisation.
        support_dir = np.array([-(X0 - p)[1], (X0 - p)[0]]) / dist
        support = DashedLine(p3(p - 3 * S * support_dir), p3(p + 3 * S * support_dir), color=GREY_B)
        cond = MathTex(r"\langle x - p,\; c - p \rangle \le 0 \quad \text{for every } c \in C", font_size=36)
        cond.to_edge(DOWN, buff=0.3)
        self.play(Create(support), Write(cond))

        alpha = ValueTracker(0.0)
        boundary = C.copy()

        def c_point():
            return boundary.point_from_proportion(alpha.get_value() % 1)

        c_dot = always_redraw(lambda: Dot(c_point(), color=GREEN).set_z_index(1))
        to_c = always_redraw(lambda: Line(p3(p), c_point(), color=GREEN))
        angle_value = always_redraw(lambda: MathTex(
            rf"\angle(x-p,\ c-p) = {np.degrees(np.arccos(np.clip(np.dot(X0 - p, (c_point()[:2] - p)) / (dist * max(np.linalg.norm(c_point()[:2] - p), 1e-6)), -1, 1))):.0f}^\circ",
            font_size=32).move_to(np.array([2.4, -1.2, 0.0]), aligned_edge=LEFT))
        self.play(FadeIn(c_dot), Create(to_c), FadeIn(angle_value))
        self.play(alpha.animate.set_value(1.0), run_time=6, rate_func=linear)
        never = Tex(r"never less than $90^\circ$: all of $C$ sits behind the line", font_size=30)
        never.next_to(cond, UP, buff=0.15)
        self.play(FadeIn(never))
        self.wait(1.5)
        self.play(*[FadeOut(m) for m in (c_dot, to_c, angle_value, never, support, cond)])

        # Move x around: p slides along edges and parks on corners.
        x_t = ValueTracker(0.0)

        def x_now():
            t = x_t.get_value() + ORBIT_PHASE
            return ORBIT_C + np.array([ORBIT_A * np.cos(t), ORBIT_B * np.sin(t)])

        x_dot.add_updater(lambda m: m.move_to(p3(x_now())))
        x_label.add_updater(lambda m: m.move_to(x_label_pos(x_now())))
        p_dot.add_updater(lambda m: m.move_to(p3(project_onto_polygon(x_now(), VERTS))))
        p_label.add_updater(lambda m: m.move_to(p_label_pos(x_now())))
        seg.add_updater(lambda m: m.become(DashedLine(x_dot.get_center(), p_dot.get_center(), color=YELLOW)))
        slide = Tex("Move $x$: $p$ slides along edges and waits at corners", font_size=32).to_edge(DOWN, buff=0.3)
        self.play(FadeIn(slide))
        self.play(x_t.animate.set_value(TAU), run_time=8, rate_func=linear)
        for m in (x_dot, x_label, p_dot, p_label, seg):
            m.clear_updaters()
        self.wait(1)
        self.play(*[FadeOut(m) for m in (C, c_label, x_dot, x_label, p_dot, p_label, seg, slide, statement)])

        # Why convexity matters.
        ring = Annulus(inner_radius=1.2, outer_radius=2.0, color=BLUE, fill_opacity=0.35).shift(LEFT * 3)
        center = Dot(ring.get_center(), color=YELLOW)
        center_label = MathTex("x", font_size=40, color=YELLOW).next_to(center, UR, buff=0.1)
        rr = ValueTracker(0.01)
        ring_ball = always_redraw(lambda: Circle(radius=rr.get_value(), color=YELLOW, stroke_width=2).move_to(center))
        not_convex = Tex(r"Not convex: every point of the inner circle\\is equally close. No unique $p$.", font_size=30)
        not_convex.next_to(ring, DOWN, buff=0.3)
        self.play(FadeIn(ring), FadeIn(center), Write(center_label))
        self.add(ring_ball)
        self.play(rr.animate.set_value(1.2), run_time=2, rate_func=linear)
        self.play(FadeIn(not_convex))

        # Subspace case and the ML connection.
        line = Line(LEFT * 2.5, RIGHT * 2.5, color=BLUE).rotate(20 * DEGREES).shift(RIGHT * 3 + DOWN * 0.95)
        xs = line.get_center() + 1.6 * np.array([-np.sin(20 * DEGREES), np.cos(20 * DEGREES), 0]) + 0.8 * line.get_unit_vector()
        ps = line.get_center() + 0.8 * line.get_unit_vector()
        xs_dot, ps_dot = Dot(xs, color=YELLOW), Dot(ps, color=RED)
        perp = Line(xs, ps, color=YELLOW)
        mark = RightAngle(Line(ps, line.get_end()), Line(ps, xs), length=0.25, quadrant=(1, 1))
        sub = Tex(r"$C$ a subspace: $x - p \perp C$\\least squares projects $y$\\onto the column space", font_size=30)
        sub.next_to(line, DOWN, buff=0.4).align_to(not_convex, UP)
        self.play(Create(line), FadeIn(xs_dot), FadeIn(ps_dot), Create(perp), Create(mark))
        self.play(FadeIn(sub))
        self.wait(3)
