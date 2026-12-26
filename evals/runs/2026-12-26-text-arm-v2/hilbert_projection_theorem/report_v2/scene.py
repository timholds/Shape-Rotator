from manim import *
import numpy as np

# The whole convex-set figure is scaled down and placed so that the ball around x fits between the
# statement and the bottom caption, and the moving x stays clear of the caption.
FIG_SCALE = 0.68
SHIFT = np.array([-1.2, -0.84])
VERTS = [FIG_SCALE * np.array(v) + SHIFT for v in [(-1.5, -1.5), (1.0, -2.0), (2.2, -0.2), (0.8, 1.6), (-1.8, 0.6)]]
X0 = FIG_SCALE * np.array([3.8, 1.8]) + SHIFT
C_LABEL_AT = FIG_SCALE * np.array([-0.17, 0.24]) + SHIFT  # inside C, clear of the segment p-c drawn later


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


def place_beyond(label, anchor, direction, buff):
    """Put label just past the 2D point anchor along direction, its near edge buff away."""
    d = np.asarray(direction, dtype=float)
    d = d / np.linalg.norm(d)
    reach = abs(d[0]) * label.width / 2 + abs(d[1]) * label.height / 2
    return label.move_to(p3(anchor + (buff + reach) * d))


def place_x_label(label, x, p):
    """x's label sits on the far side of x from C, on the line from p through x."""
    return place_beyond(label, x, x - p, 0.2)


def place_p_label(label, x, p):
    """p's label sits outside C, between the segment p-x and the supporting line at p."""
    n = (x - p) / np.linalg.norm(x - p)
    u = np.array([n[0] + n[1], n[1] - n[0]]) / np.sqrt(2)  # n turned 45 degrees clockwise
    return place_beyond(label, p, u, 0.34)


class HilbertProjection(Scene):
    def construct(self):
        title = Text("The Hilbert projection theorem", font_size=40).to_edge(UP, buff=0.3)
        statement = Tex(r"For a closed convex set $C$ and any point $x$,\\"
                        r"there is exactly one closest point $p \in C$.", font_size=32)
        statement.next_to(title, DOWN, buff=0.2)
        self.play(Write(title), FadeIn(statement))

        p = project_onto_polygon(X0, VERTS)
        dist = np.linalg.norm(X0 - p)
        C = Polygon(*[p3(v) for v in VERTS], color=BLUE, fill_opacity=0.35)
        c_label = MathTex("C", font_size=44, color=BLUE).move_to(p3(C_LABEL_AT))
        x_dot = Dot(p3(X0), color=YELLOW).set_z_index(1)
        x_label = place_x_label(MathTex("x", font_size=40, color=YELLOW), X0, p)
        self.play(DrawBorderThenFill(C), Write(c_label))
        self.play(FadeIn(x_dot), Write(x_label))

        # Inflate a ball around x until it first touches C.
        r = ValueTracker(0.01)
        ball = always_redraw(lambda: Circle(radius=r.get_value(), color=YELLOW, stroke_width=2).move_to(p3(X0)))
        inflate = Tex("Inflate a ball around $x$ until it touches $C$", font_size=32).to_edge(DOWN, buff=0.4)
        self.add(ball)
        self.play(FadeIn(inflate))
        self.play(r.animate.set_value(dist), run_time=3, rate_func=linear)
        p_dot = Dot(p3(p), color=RED).set_z_index(1)
        p_label = place_p_label(MathTex("p", font_size=40, color=RED), X0, p)
        seg = DashedLine(p3(X0), p3(p), color=YELLOW)
        once = Tex(r"Convexity: the first contact is a single point $p$", font_size=32).move_to(inflate)
        self.play(FadeIn(p_dot), Write(p_label), Create(seg), FadeOut(inflate), FadeIn(once))
        self.wait(1.5)
        self.play(FadeOut(ball), FadeOut(once))

        # The obtuse-angle characterisation.
        support_dir = np.array([-(X0 - p)[1], (X0 - p)[0]]) / dist
        support = DashedLine(p3(p - 3 * FIG_SCALE * support_dir), p3(p + 3 * FIG_SCALE * support_dir), color=GREY_B)
        cond = MathTex(r"\langle x - p,\; c - p \rangle \le 0 \quad \text{for every } c \in C", font_size=36)
        cond.to_edge(DOWN, buff=0.4)
        self.play(Create(support), Write(cond))

        alpha = ValueTracker(0.0)
        boundary = C.copy()

        def c_point():
            return boundary.point_from_proportion(alpha.get_value() % 1)

        c_dot = always_redraw(lambda: Dot(c_point(), color=GREEN))
        to_c = always_redraw(lambda: Line(p3(p), c_point(), color=GREEN))
        angle_value = always_redraw(lambda: MathTex(
            rf"\angle(x-p,\ c-p) = {np.degrees(np.arccos(np.clip(np.dot(X0 - p, (c_point()[:2] - p)) / (dist * max(np.linalg.norm(c_point()[:2] - p), 1e-6)), -1, 1))):.0f}^\circ",
            font_size=32).move_to(np.array([2.4, -1.0, 0.0]), aligned_edge=LEFT))
        self.play(FadeIn(c_dot), Create(to_c), FadeIn(angle_value))
        self.play(alpha.animate.set_value(1.0), run_time=6, rate_func=linear)
        never = Tex(r"never less than $90^\circ$: all of $C$ sits behind the line", font_size=30)
        never.next_to(cond, UP, buff=0.2)
        self.play(FadeIn(never))
        self.wait(1.5)
        self.play(*[FadeOut(m) for m in (c_dot, to_c, angle_value, never, support, cond)])

        # Move x around: p slides along edges and parks on corners.
        x_t = ValueTracker(0.0)
        phase = 48 * DEGREES

        def x_now():
            # An ellipse around C that starts and ends at X0 and stays inside the frame, above the caption.
            t = x_t.get_value()
            return X0 + np.array([3.2 * (np.cos(phase + t) - np.cos(phase)), 1.8 * (np.sin(phase + t) - np.sin(phase))])

        x_dot.add_updater(lambda m: m.move_to(p3(x_now())))
        x_label.add_updater(lambda m: place_x_label(m, x_now(), project_onto_polygon(x_now(), VERTS)))
        p_dot.add_updater(lambda m: m.move_to(p3(project_onto_polygon(x_now(), VERTS))))
        p_label.add_updater(lambda m: place_p_label(m, x_now(), project_onto_polygon(x_now(), VERTS)))
        seg.add_updater(lambda m: m.become(DashedLine(x_dot.get_center(), p_dot.get_center(), color=YELLOW)))
        slide = Tex("Move $x$: $p$ slides along edges and waits at corners", font_size=32).to_edge(DOWN, buff=0.4)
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
        line = Line(LEFT * 2.5, RIGHT * 2.5, color=BLUE).rotate(20 * DEGREES).shift(RIGHT * 3.5 + DOWN * 0.5)
        xs = line.get_center() + 1.6 * np.array([-np.sin(20 * DEGREES), np.cos(20 * DEGREES), 0]) + 0.8 * line.get_unit_vector()
        ps = line.get_center() + 0.8 * line.get_unit_vector()
        xs_dot, ps_dot = Dot(xs, color=YELLOW).set_z_index(1), Dot(ps, color=RED).set_z_index(1)
        perp = Line(xs, ps, color=YELLOW)
        mark = RightAngle(Line(ps, line.get_end()), Line(ps, xs), length=0.25, quadrant=(1, 1))
        sub = Tex(r"$C$ a subspace: $x - p \perp C$\\least squares projects $y$\\onto the column space", font_size=30)
        sub.next_to(line, DOWN, buff=0.4)
        self.play(Create(line), FadeIn(xs_dot), FadeIn(ps_dot), Create(perp), Create(mark))
        self.play(FadeIn(sub))
        self.wait(3)
