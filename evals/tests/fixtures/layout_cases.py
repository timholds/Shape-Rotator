"""Scenes with known layout properties, used to test evals/render_check.py."""

from manim import (
    DOWN, LEFT, ORIGIN, RIGHT, UP, Axes, Create, FadeIn, Matrix, MathTex, MovingCameraScene,
    Scene, Text, ThreeDScene, Write,
)


class Clean(Scene):
    """Text, maths, a matrix and numbered axes, all separated: no defects expected."""

    def construct(self):
        title = Text("A clean layout", font_size=40).to_edge(UP)
        axes = Axes(x_range=[0, 4, 1], y_range=[0, 3, 1], x_length=5, y_length=3).add_coordinates()
        axes.to_edge(LEFT).shift(DOWN * 0.5)
        m = Matrix([[1, 2], [3, 4]]).to_edge(RIGHT).shift(UP * 0.5)
        eq = MathTex(r"A x = b").next_to(m, DOWN, buff=0.6)
        self.play(Write(title))
        self.play(Create(axes), FadeIn(m), Write(eq))
        self.wait(0.5)


class Overlap(Scene):
    def construct(self):
        self.play(FadeIn(Text("first label")), FadeIn(Text("second label").shift(0.1 * DOWN)))


class OffFrame(Scene):
    def construct(self):
        self.play(FadeIn(Text("falls off the right edge").move_to(6.5 * RIGHT)))


class Tiny(Scene):
    def construct(self):
        self.play(FadeIn(Text("too small to read", font_size=10)))


class ZoomedOut(MovingCameraScene):
    """Text beyond the default frame, but inside the camera frame after zooming out."""

    def construct(self):
        label = Text("inside the zoomed-out frame").move_to(9 * RIGHT)
        self.play(self.camera.frame.animate.scale(2.5).move_to(5 * RIGHT))
        self.play(FadeIn(label))


class ThreeD(ThreeDScene):
    """One fixed-in-frame title past the top edge (a defect) and one label in 3D space (unchecked)."""

    def construct(self):
        title = Text("fixed title").move_to(ORIGIN + 4.05 * UP)
        self.add_fixed_in_frame_mobjects(title)
        self.play(FadeIn(title), FadeIn(Text("in 3D space")))


class ThreeDMovedCentre(ThreeDScene):
    """The camera's frame centre moved 1.5 to the right before the first frame. Text fixed in the
    frame is drawn 1.5 to the left of where it sits, so a caption set against the left edge of the
    default frame is clipped on screen (a defect)."""

    def construct(self):
        self.set_camera_orientation(frame_center=[1.5, 0, 0])
        caption = Text("shifted caption", font_size=36).to_edge(LEFT)
        self.add_fixed_in_frame_mobjects(caption)
        self.play(FadeIn(caption))
