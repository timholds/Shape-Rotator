from manim import *
class A(Scene):
    def construct(self):
        self.add(Circle(), Text('11').shift(UP * 3)); self.wait(10)
