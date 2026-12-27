from manim import *
import numpy as np

# ---- style constants (shared storyboard style guide) ----
PLANE_ORIGIN = np.array([-4.5, -1.8, 0.0])
PANEL_X = 4.3
CAPTION_Y = -3.3
TITLE_Y = 3.4
PANEL_FS = 34
CAPTION_FS = 30
LABEL_FS = 26

A_MAT = np.array([[3.0, 0.0], [0.0, 2.0]])


def make_plane():
    plane = NumberPlane(
        x_range=[-2, 6, 1],
        y_range=[-1, 4, 1],
        x_length=8,
        y_length=5,
        background_line_style={
            "stroke_color": BLUE_E,
            "stroke_width": 2,
            "stroke_opacity": 0.5,
        },
        axis_config={"stroke_color": GREY_B, "include_numbers": False},
    )
    plane.shift(PLANE_ORIGIN - plane.c2p(0, 0))
    return plane


def make_vec(plane, x, y, color):
    arr = Arrow(
        plane.c2p(0, 0),
        plane.c2p(x, y),
        buff=0,
        color=color,
        stroke_width=6,
        max_stroke_width_to_length_ratio=10,
    )
    arr.set_z_index(2)
    return arr


def make_caption(s):
    return Tex(s, font_size=CAPTION_FS, color=WHITE).move_to((0, CAPTION_Y, 0))


def place_panel(m, y):
    if m.width > 5.0:
        m.scale_to_fit_width(5.0)
    m.move_to((PANEL_X, y, 0))
    return m


class Part1(Scene):
    def construct(self):
        plane = make_plane()
        O = plane.c2p(0, 0)

        title = Text("Where does the unit square go?", font_size=40, color=WHITE)
        title.move_to((0, TITLE_Y, 0))

        # ---------- Beat 1: grid, basis arrows, unit square ----------
        self.play(FadeIn(plane), FadeIn(title), run_time=1)

        green = make_vec(plane, 1, 0, GREEN)
        red = make_vec(plane, 0, 1, RED)
        i_lab = MathTex(r"\hat{\imath}", font_size=LABEL_FS, color=GREEN)
        i_lab.next_to(plane.c2p(1, 0), DR, buff=0.1)
        j_lab = MathTex(r"\hat{\jmath}", font_size=LABEL_FS, color=RED)
        # just left of the tip, lifted clear of the y = 1 grid line
        j_lab.next_to(plane.c2p(0, 1), UL, buff=0.1)
        labels = VGroup(i_lab, j_lab).set_z_index(3)

        self.play(GrowArrow(green), GrowArrow(red), FadeIn(labels), run_time=1)

        square = Polygon(
            plane.c2p(0, 0), plane.c2p(1, 0), plane.c2p(1, 1), plane.c2p(0, 1),
            color=YELLOW,
        )
        square.set_fill(YELLOW, opacity=0.5).set_stroke(YELLOW, width=3)
        square.set_z_index(1)
        self.play(FadeIn(square), run_time=1)

        cap = make_caption("Start with the unit square: area 1")
        self.play(FadeIn(cap), run_time=1)
        self.wait(3)

        # ---------- Beat 2: the matrix and its columns ----------
        mat = Matrix([[3, 0], [0, 2]], h_buff=0.85, v_buff=0.75)
        mat.set_column_colors(GREEN, RED)
        a_eq = MathTex("A", "=")
        A_line = VGroup(a_eq, mat).arrange(RIGHT, buff=0.2)
        A_line.scale(PANEL_FS / 48)
        place_panel(A_line, 1.9)

        self.play(Write(A_line), run_time=1)

        cap2 = make_caption(
            r"First column: where $\hat{\imath}$ lands. "
            r"Second: where $\hat{\jmath}$ lands."
        )
        self.play(FadeOut(cap), FadeIn(cap2), run_time=1)
        self.wait(1)
        cols = mat.get_columns()
        self.play(
            Indicate(cols[0], color=GREEN),
            Indicate(i_lab, color=GREEN),
            run_time=1,
        )
        self.wait(0.5)
        self.play(
            Indicate(cols[1], color=RED),
            Indicate(j_lab, color=RED),
            run_time=1,
        )
        self.wait(2.5)

        # ---------- Beat 3: apply A ----------
        i_img = A_MAT @ np.array([1.0, 0.0])
        j_img = A_MAT @ np.array([0.0, 1.0])
        green_t = make_vec(plane, i_img[0], i_img[1], GREEN)
        red_t = make_vec(plane, j_img[0], j_img[1], RED)

        cap3 = make_caption("The square stretches into a 3 by 2 rectangle")
        self.play(
            FadeOut(labels, run_time=0.5),
            Transform(green, green_t, run_time=2),
            Transform(red, red_t, run_time=2),
            ApplyMatrix(A_MAT, square, about_point=O, run_time=2),
            FadeOut(cap2, run_time=1),
            FadeIn(cap3, run_time=1),
        )

        # the six unit cells inside the 3 by 2 rectangle
        cells = VGroup()
        for j in range(2):          # bottom row first
            for i in range(3):      # left to right
                c = Square(side_length=1)
                c.set_stroke(WHITE, width=4).set_fill(opacity=0)
                c.move_to(plane.c2p(i + 0.5, j + 0.5))
                cells.add(c)
        cells.set_z_index(3)
        self.play(
            Succession(*[Create(c, run_time=0.25) for c in cells]),
        )
        self.wait(0.5)
        self.play(FadeOut(cells), run_time=0.5)
        self.wait(2.5)

        # ---------- Beat 4: area and determinant ----------
        w = i_img[0]
        h = j_img[1]
        area_val = w * h
        a, b = A_MAT[0, 0], A_MAT[0, 1]
        c_, d = A_MAT[1, 0], A_MAT[1, 1]
        det_val = a * d - b * c_

        def fmt(v):
            return str(int(round(v)))

        area_line = MathTex(
            r"\text{Area}", "=", fmt(w), r"\times", fmt(h), "=", fmt(area_val),
            font_size=PANEL_FS,
        )
        area_line[2].set_color(GREEN)
        area_line[4].set_color(RED)
        place_panel(area_line, 0.4)

        det_line = MathTex(
            r"\det A", "=", fmt(a), r"\cdot", fmt(d), "-", fmt(b), r"\cdot",
            fmt(c_), "=", fmt(det_val),
            font_size=PANEL_FS,
        )
        det_line[2].set_color(GREEN)   # a
        det_line[4].set_color(RED)     # d
        det_line[6].set_color(RED)     # b
        det_line[8].set_color(GREEN)   # c
        place_panel(det_line, -0.6)

        self.play(Write(area_line), run_time=1)
        self.play(Write(det_line), run_time=1)

        cap4 = make_caption(r"Area went from 1 to 6, and $\det A = 6$")
        self.play(FadeOut(cap3), FadeIn(cap4), run_time=1)
        self.play(
            Indicate(area_line[-1], color=YELLOW),
            Indicate(det_line[-1], color=YELLOW),
            run_time=1,
        )
        self.wait(4.5)

        # scene 2 starts from an empty frame
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.5)
