from manim import *
class A(Scene):
    def construct(self):

        for s in ["Take the unit square.", "Apply the matrix.", "Its area grows.", "The determinant is 11"]:
            t = Text(s); self.play(Write(t)); self.wait(1.5); self.remove(t)
