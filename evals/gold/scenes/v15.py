from manim import *
class A(Scene):
    def construct(self):

        plane = NumberPlane(x_range=[-1, 8], y_range=[-1, 6], x_length=7.2, y_length=5.6).shift(LEFT * 2.5)
        def quad(m):
            pts = [(0, 0), (1, 0), (1, 1), (0, 1)]
            return Polygon(*[plane.c2p(m[0][0]*x + m[0][1]*y, m[1][0]*x + m[1][1]*y) for x, y in pts],
                           color=YELLOW, fill_opacity=0.5)
        square, area = quad([[1, 0], [0, 1]]), Text("area 1").to_edge(RIGHT).shift(UP * 2)
        self.play(Create(plane)); self.play(Create(square), Write(area)); self.wait(1.5)
        self.play(Transform(square, quad([[3, 1], [1, 4]])), run_time=3)
        self.play(FadeOut(area)); self.play(Write(Text("3 · 4 − 1 · 1 = 11").scale(0.8).to_edge(RIGHT))); self.wait(3)
