"""A scene that fails inside a play, after manim has started writing frames."""

from manim import RIGHT, Dot, FadeIn, Scene


class BrokenMidPlay(Scene):
    def construct(self):
        dot = Dot()
        self.play(FadeIn(dot))
        dot.add_updater(lambda m, dt: m.shift(RIGHT * (1 / 0)))  # raises on the first frame of the next play
        self.play(dot.animate.shift(RIGHT))
