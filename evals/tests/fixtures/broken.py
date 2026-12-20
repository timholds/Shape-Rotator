"""A scene that fails partway through, used to test evals/render_check.py."""

from manim import FadeIn, Scene, Text


class Broken(Scene):
    def construct(self):
        self.play(FadeIn(Text("rendered before the error")))
        self.play(FadeIn(undefined_mobject))  # noqa: F821 - the NameError is the point
