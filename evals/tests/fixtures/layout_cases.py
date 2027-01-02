"""Scenes with known layout properties, used to test evals/render_check.py."""

from manim import (
    DOWN, LEFT, ORIGIN, RIGHT, UP, Axes, Create, DecimalNumber, Dot, FadeIn, FadeOut, Matrix, MathTex,
    MovingCameraScene, Scene, Succession, Tex, Text, ThreeDAxes, ThreeDScene, Transform, TransformMatchingTex,
    VGroup, Wait, Write, linear,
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


class TinyTex(Scene):
    """MathTex at 24 draws like Text at about 16, and its superscript like Text at about 11 (too small); at 30 like
    Text at about 20 (fine)."""

    def construct(self):
        self.play(FadeIn(MathTex("x^2", font_size=24).shift(2 * LEFT)), FadeIn(MathTex("y = 1", font_size=30).shift(2 * RIGHT)))


class TinyNumbers(Scene):
    """A row of four numbers at font size 20, drawn like Text at about 14: one warning, not four."""

    def construct(self):
        row = VGroup(*[DecimalNumber(v, num_decimal_places=1, font_size=20) for v in (0.5, 1.5, 2.5, 3.5)])
        self.play(FadeIn(row.arrange(RIGHT, buff=1.0)))


class TinyBehindBackground(Scene):
    """Labels on background rectangles: MathTex at 24 is too small (like Text at 16.3), Text at 26 is not. The
    rectangle makes both taller, and ManimCE's font_size grows with the height."""

    def construct(self):
        small = MathTex("v", font_size=24).shift(2 * LEFT)
        small.add_background_rectangle(opacity=0.8, buff=0.04)
        fine = Text("fine", font_size=26).shift(2 * RIGHT)
        fine.add_background_rectangle(opacity=0.8, buff=0.04)
        self.play(FadeIn(small), FadeIn(fine))


class TinyScripts(Scene):
    """TeX measured glyph by glyph, each kind against its limit. A superscript, which TeX sets at 7 pt of 10, draws
    like Text at 17.1 in a formula at 36: fine for a script (>= 14). At 28 it draws like 13.3: too small, here in a
    formula split into parts. A \\tfrac at 36 also draws like 17.1, and a script on a script (5 pt) like 12.2: both
    too small (< 18), as is a \\small word (9 pt) in Tex at 28. A degree sign and a prime are small by design; a
    \\tfrac at 40 draws like Text at 19.0: fine."""

    def construct(self):
        left = VGroup(MathTex("e^{x}", font_size=36), MathTex("a^{2}", "+", "b^{2}", font_size=28),
                      MathTex(r"\tfrac{1}{2}x", font_size=36), MathTex("e^{z_i}", font_size=36))
        right = VGroup(Tex(r"{\small small} print", font_size=28), MathTex(r"36^\circ", font_size=30),
                       MathTex("f'(x)", font_size=30), MathTex(r"\tfrac{1}{2}", font_size=40))
        columns = VGroup(left.arrange(DOWN, buff=0.4), right.arrange(DOWN, buff=0.4))
        self.play(FadeIn(columns.arrange(RIGHT, buff=2.0)))


class TinyAfterTransform(Scene):
    """A plain Transform leaves the source mobject showing the target's glyphs: after x becomes x_{i} at 28, the
    subscript draws like Text at 13.3, too small."""

    def construct(self):
        x = MathTex("x", font_size=28)
        self.play(FadeIn(x))
        self.play(Transform(x, MathTex("x_{i}", font_size=28)))


class LoneNumbers(Scene):
    """A number on its own reads at a smaller size: at 26 a DecimalNumber or a MathTex number draws like Text at 17.7,
    which is fine for a number (>= 17) but not for a letter (< 18); a Text number at 16 is too small."""

    def construct(self):
        row = VGroup(DecimalNumber(2.5, num_decimal_places=1, font_size=26), MathTex("0.5", font_size=26),
                     MathTex(r"-90^\circ", font_size=26), MathTex("x", font_size=26), Text("12", font_size=16))
        self.play(FadeIn(row.arrange(RIGHT, buff=1.0)))


class Captions(Scene):
    """A caption that comes and goes, one that stays, and one drawn below the frame, which is never on screen."""

    def construct(self):
        first = Text("first caption", font_size=30).to_edge(DOWN)
        self.play(FadeIn(first))
        self.wait(1)
        self.play(FadeOut(first))
        second = Text("second caption", font_size=30).to_edge(DOWN)
        self.play(FadeIn(second), FadeIn(Text("below the frame", font_size=30).move_to(4.5 * DOWN)))
        self.wait(1)


class CaptionTimes(Scene):
    """Text that comes or goes inside a play, or with no play at all. The plays end at t = 4, 8, 10, 13 and 15."""

    def construct(self):
        dot = Dot(3 * LEFT)
        early = Text("in as a long play starts", font_size=30).to_edge(DOWN)
        self.play(dot.animate(run_time=4).shift(6 * RIGHT), FadeIn(early, run_time=0.5))
        passing = Text("in and out inside one play", font_size=30).to_edge(UP)
        self.play(dot.animate(run_time=4).shift(6 * LEFT), FadeOut(early, run_time=0.5),
                  Succession(FadeIn(passing, run_time=0.5), Wait(1.5), FadeOut(passing, run_time=0.5)))
        added, before = Text("added before a still wait", font_size=30), MathTex("x", "=", "1").shift(2 * DOWN)
        self.add(added, before)
        self.wait(2)
        self.remove(added)
        readout = DecimalNumber(0, num_decimal_places=2, font_size=36).to_edge(UP)
        readout.add_updater(lambda m: m.set_value(dot.get_x()))
        self.add(readout)
        self.play(dot.animate.shift(6 * RIGHT), run_time=3, rate_func=linear)
        self.remove(readout)
        self.play(TransformMatchingTex(before, MathTex("x", "=", "2").shift(2 * DOWN)), run_time=2)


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


class ThreeDCentreMovedLater(ThreeDScene):
    """The frame centre moves 1.5 to the right after the first frame. ManimCE draws text fixed in the frame with the
    transform it made at the first frame, so the caption stays where it was (no defect); the axes do move."""

    def construct(self):
        self.add(ThreeDAxes())
        caption = Text("still on screen", font_size=36).to_edge(LEFT)
        self.add_fixed_in_frame_mobjects(caption)
        self.play(FadeIn(caption))
        self.move_camera(frame_center=[1.5, 0, 0], run_time=0.5)
