"""Scenes with known geometry defects (and clean twins), used to test render_check's geometry checks.

Each defect scene plants exactly one defect; its twin differs only in what the check is about.
"""

from manim import (
    BLUE, DOWN, GREEN, LEFT, ORIGIN, PI, RIGHT, UP, UR, ApplyMatrix, Axes, Circle, Create, Dot, FadeIn, FadeOut, Line,
    MathTex, NumberPlane, Scene, Square, Tex, Text, ValueTracker, VMobject, Write, always_redraw, np,
)


class PlaneOverCaption(Scene):
    """A grid created after a captioned title is drawn over it, backing or not."""

    def construct(self):
        title = Tex("A title with a backing").to_edge(UP)
        title.add_background_rectangle(opacity=0.85)
        self.play(Write(title))
        self.play(Create(NumberPlane()))  # Create adds the plane last: on top of the title


class PlaneUnderCaption(Scene):
    """The same grid drawn first: the backing covers it, and a bare label on the grid is fine."""

    def construct(self):
        self.play(Create(NumberPlane()))
        title = Tex("A title with a backing").to_edge(UP)
        title.add_background_rectangle(opacity=0.85)
        label = MathTex(r"v_1").move_to(2 * RIGHT + 1.5 * UP)
        self.play(Write(title), FadeIn(label))


class CircleThroughLabel(Scene):
    def construct(self):
        circle = Circle(radius=2)
        on_edge = MathTex("r").move_to(circle.point_at_angle(0))  # sits on the outline
        beside = MathTex("C").next_to(circle, UP)
        box = Square(1).set_fill("#3060A0", 0.6).move_to(4.5 * LEFT)
        inside = MathTex("S").move_to(box)  # a label inside a filled region is not a collision
        self.play(Create(circle), Create(box))
        self.play(FadeIn(on_edge), FadeIn(beside), FadeIn(inside))


class CircleBesideLabel(Scene):
    def construct(self):
        circle = Circle(radius=2)
        label = MathTex("r").next_to(circle.point_at_angle(0), RIGHT, buff=0.15)
        self.play(Create(circle))
        self.play(FadeIn(label))


class CaptionHidesAxis(Scene):
    """A caption's background box placed on top of the x-axis hides part of the plot."""

    def construct(self):
        axes = Axes(x_range=[0, 4, 1], y_range=[0, 3, 1], x_length=8, y_length=4)
        caption = Tex("a caption over the axis").move_to(axes.c2p(2, 0))
        caption.add_background_rectangle(opacity=0.85)
        self.play(Create(axes))
        self.play(Write(caption))


class ShapeOffFrame(Scene):
    def construct(self):
        low = Circle(radius=1).move_to(3.6 * DOWN)  # 0.6 past the bottom edge
        across = Line(10 * LEFT, 10 * RIGHT)  # a line meant to run off-screen: exempt
        self.play(Create(low), Create(across), FadeIn(Dot(ORIGIN)))


class OffFrameMidPlay(Scene):
    """An updater takes a dot below the frame and back during a play; both keyframes are clean.

    The caption slides in from off-screen in the same play: it is animated, so it is not flagged.
    """

    def construct(self):
        tracker = ValueTracker(0)
        dot = Dot(ORIGIN)
        dot.add_updater(lambda m: m.move_to(5 * np.sin(tracker.get_value()) * DOWN))
        self.add(dot)
        self.wait(0.2)
        caption = Text("sliding in").to_edge(UP)
        self.play(tracker.animate.set_value(np.pi), FadeIn(caption, shift=9 * LEFT), run_time=2)


class ArcExcursion(Scene):
    """An animated move whose arc leaves the top of the frame and comes back; its label follows it.

    The caption sliding out in the same play ends removed, so it is not flagged.
    """

    def construct(self):
        dot = Dot(3 * LEFT + 3 * UP)
        label = MathTex("q").add_updater(lambda m: m.next_to(dot, DOWN, buff=0.1))
        caption = Text("sliding out").to_edge(DOWN)
        self.play(FadeIn(dot), FadeIn(label), FadeIn(caption))
        # clockwise half-turn about (0, 3): the dot peaks at y = 6, 2 units above the frame
        self.play(dot.animate(path_arc=-PI).move_to(3 * RIGHT + 3 * UP), FadeOut(caption, shift=3 * DOWN),
                  run_time=2)


class BallThroughLabel(Scene):
    """The twin: a ball inflating from its centre passes through the centre's label mid-play.

    That crossing is the motion itself. At the end the ball is well clear of the label.
    """

    def construct(self):
        r = ValueTracker(0.1)
        centre = Dot(ORIGIN)
        label = MathTex("x").next_to(centre, UR, buff=0.1)
        ball = always_redraw(lambda: Circle(radius=r.get_value()).move_to(centre))
        self.play(FadeIn(centre), FadeIn(label))
        self.add(ball)
        self.play(r.animate.set_value(2), run_time=2)


class TeleportOnUpdater(Scene):
    def construct(self):
        dot = Dot(3 * LEFT)
        self.play(FadeIn(dot))
        tracker = ValueTracker(0)
        dot.add_updater(lambda m: m.move_to(3 * RIGHT + tracker.get_value() * UP))  # (-3, 0) -> (3, 0)
        self.play(tracker.animate.set_value(1))


class SmoothMoves(Scene):
    """The twin: the same motion animated, and an updater that starts where the dot already is."""

    def construct(self):
        dot = Dot(3 * LEFT)
        self.play(FadeIn(dot))
        self.play(dot.animate.move_to(3 * RIGHT))
        tracker = ValueTracker(0)
        dot.add_updater(lambda m: m.move_to(3 * RIGHT + tracker.get_value() * UP))
        self.play(tracker.animate.set_value(1))


class MovedBetweenPlays(Scene):
    def construct(self):
        square = Square(1).move_to(2 * LEFT)
        self.play(Create(square))
        square.move_to(2 * RIGHT)  # no animation: the square jumps
        self.wait(0.2)


class FlushText(Scene):
    def construct(self):
        upper = Text("upper line").shift(UP)
        lower = Text("lower line").next_to(upper, DOWN, buff=0)
        spaced = Text("spaced line").next_to(lower, DOWN, buff=0.3)
        self.play(FadeIn(upper), FadeIn(lower), FadeIn(spaced))


class SideBySideLabels(Scene):
    """Two small labels in a row that run into each other (e2e run, momentum Part4), and a row that does not."""

    def construct(self):
        plain = Text("plain GD", font_size=26).move_to([-2.2, 1, 0])
        tuned = Text("tuned momentum", font_size=26).move_to([0.0, 1, 0])  # starts 0.2 left of where plain ends
        left = Text("plain GD", font_size=26).move_to([-2.2, -1, 0])
        right = Text("tuned momentum", font_size=26).next_to(left, RIGHT, buff=0.25)
        self.play(FadeIn(plain), FadeIn(tuned), FadeIn(left), FadeIn(right))


class FormulaInParts(Scene):
    """One formula written out in steps (e2e run, softmax Part4). Each step adds its parts to the scene as texts of their
    own, which LaTeX's layout sets 0.03 apart: not a gap."""

    def construct(self):
        f = MathTex(r"e^{(", r"2.0", r"-", r"1.0", r")/", r"T}", r"=\,", r"e^{1/", r"T}", font_size=36)
        f[1].set_color(BLUE)
        f[3].set_color(GREEN)
        self.play(Write(f[0:6]))
        self.play(Write(f[6:9]))


class PlaneSheared(Scene):
    def construct(self):
        plane = NumberPlane()
        self.play(Create(plane))
        self.play(ApplyMatrix([[1, 0.5], [0, 1]], plane))


class PlaneShearedBig(Scene):
    """The twins: a plane larger than the frame survives the shear, and a small local plane never filled it."""

    def construct(self):
        big = NumberPlane(x_range=(-20, 20, 1), y_range=(-12, 12, 1))
        small = NumberPlane(x_range=(-2, 2, 1), y_range=(-2, 2, 1), x_length=3, y_length=3).to_corner(DOWN + RIGHT)
        self.play(Create(big), Create(small))
        self.play(ApplyMatrix([[1, 0.5], [0, 1]], big), ApplyMatrix([[1, 0.5], [0, 1]], small))


class BackedStack(Scene):
    """Two lines whose background boxes touch while their glyphs are 0.2 apart: not one block."""

    def construct(self):
        title = Text("A backed title").shift(UP).add_background_rectangle(buff=0.1)
        statement = Text("a backed statement", font_size=32).add_background_rectangle(buff=0.1)
        statement.next_to(title, DOWN, buff=0)
        self.play(FadeIn(title), FadeIn(statement))


class LongLineThroughLabel(Scene):
    """A line across the whole frame under a bare label, and under a backed caption.

    Through the bare label it is a crossing. Under the caption's background box it is the usual layering.
    """

    def construct(self):
        line = Line(8 * LEFT, 8 * RIGHT)
        label = MathTex("L").move_to(2.6 * LEFT)  # off the middle of the line's sampled pieces
        caption = Tex("a caption on the line").move_to(2.5 * RIGHT).add_background_rectangle(opacity=0.85)
        self.play(Create(line))
        self.play(FadeIn(label), FadeIn(caption))


class UThroughLabel(Scene):
    """One path crosses a wide label at both ends: the finding points at a crossing, not between them."""

    def construct(self):
        u = VMobject().set_points_as_corners([[-3, 1.5, 0], [-3, -1, 0], [3, -1, 0], [3, 1.5, 0]])
        label = Text("a label as wide as the u").set(width=6.6).move_to(0.75 * UP)
        self.play(Create(u))
        self.play(FadeIn(label))
