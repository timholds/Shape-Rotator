from manim import *
import numpy as np

# ---------------- layout constants (style guide) ----------------
PLANE_ORIGIN = np.array([-4.5, -1.8, 0.0])   # frame point of plane (0, 0)
PANEL_X = 4.3                                 # right panel centre line
PANEL_MAX_W = 4.9                             # keeps panel lines >= 0.3 inside frame
MAT_Y, ROW1_Y, ROW2_Y, ROW3_Y = 1.9, 0.4, -0.6, -1.6
CAPTION_Y = -3.3
TITLE_Y = 3.4

A_MAT = np.array([[3.0, 1.0], [1.0, 2.0]])    # a=3, b=1, c=1, d=2
a, b = A_MAT[0]
c, d = A_MAT[1]
DET = a * d - b * c                           # 5

PIECE_OPACITY = 0.6


def fit_factor(mob, max_w=PANEL_MAX_W):
    return min(1.0, max_w / mob.width)


def fmt(x):
    x = float(x)
    return str(int(round(x))) if abs(x - round(x)) < 1e-9 else f"{x:g}"


def color_letters(tex, idx_green, idx_red):
    for i in idx_green:
        tex[i].set_color(GREEN)
    for i in idx_red:
        tex[i].set_color(RED)
    return tex


class Part2(Scene):
    def construct(self):
        # ---------------- the fixed grid ----------------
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
            axis_config={"stroke_color": GREY_B, "stroke_width": 2},
        )
        plane.shift(PLANE_ORIGIN - plane.c2p(0, 0))

        def P(x, y):
            return plane.c2p(x, y)

        O = P(0, 0)

        def vec(x, y, color):
            arr = Arrow(
                O, P(x, y), buff=0, color=color, stroke_width=6,
                max_stroke_width_to_length_ratio=20,
            )
            arr.set_z_index(3)
            return arr

        # ---------------- caption handling ----------------
        state = {"cap": None}

        def caption(tex):
            cap = Tex(tex, font_size=30, color=WHITE)
            if cap.width > 13.0:
                cap.scale_to_fit_width(13.0)
            cap.move_to([0, CAPTION_Y, 0])
            return cap

        def swap(new):
            anims = [FadeIn(new)]
            if state["cap"] is not None:
                anims.append(FadeOut(state["cap"]))
            state["cap"] = new
            return anims

        # ---------------- Beat 1: start picture + matrix ----------------
        title = Text("A tilted square", font_size=40, color=WHITE).move_to([0, TITLE_Y, 0])

        i_arrow = vec(1, 0, GREEN)
        j_arrow = vec(0, 1, RED)
        i_label = MathTex(r"\hat{\imath}", font_size=26, color=GREEN)
        i_label.next_to(P(1, 0), DR, buff=0.1)
        j_label = MathTex(r"\hat{\jmath}", font_size=26, color=RED)
        j_label.next_to(P(0, 1), UL, buff=0.1)
        i_label.set_z_index(3)
        j_label.set_z_index(3)

        square = Polygon(
            P(0, 0), P(1, 0), P(1, 1), P(0, 1),
            stroke_color=YELLOW, stroke_width=3,
            fill_color=YELLOW, fill_opacity=0.5,
        )
        square.set_z_index(2)

        def colored_matrix(entries):
            m = Matrix(entries, h_buff=0.8, v_buff=0.65)
            m.set_column_colors(GREEN, RED)
            return m

        m_letters = colored_matrix([["a", "b"], ["c", "d"]])
        m_nums = colored_matrix([[fmt(a), fmt(b)], [fmt(c), fmt(d)]])
        mat_line = VGroup(
            MathTex("A", "="), m_letters, MathTex("="), m_nums
        ).arrange(RIGHT, buff=0.15)
        mat_line.scale(34 / 48)
        mat_line.scale(fit_factor(mat_line))
        mat_line.move_to([PANEL_X, MAT_Y, 0])

        self.play(
            FadeIn(plane, square, i_arrow, j_arrow, i_label, j_label, title),
            run_time=1,
        )
        self.play(Write(mat_line), run_time=1.5)
        cap1 = caption(
            r"Now $\hat{\imath}$ lands on $(3, 1)$ and $\hat{\jmath}$ on $(1, 2)$"
        )
        self.play(*swap(cap1), run_time=1)
        self.wait(3.5)

        # ---------------- Beat 2: apply A ----------------
        self.play(FadeOut(i_label, j_label), run_time=0.5)
        i_end = A_MAT @ np.array([1.0, 0.0])
        j_end = A_MAT @ np.array([0.0, 1.0])
        self.play(
            ApplyMatrix(A_MAT, square, about_point=O),
            Transform(i_arrow, vec(*i_end, GREEN)),
            Transform(j_arrow, vec(*j_end, RED)),
            run_time=2,
        )
        para = square  # now the parallelogram (0,0), (3,1), (4,3), (1,2)
        cap2 = caption("The square becomes a parallelogram. What is its area?")
        self.play(*swap(cap2), run_time=1)
        self.wait(3.5)

        # ---------------- Beat 3: bounding box ----------------
        box_w = a + b   # 4
        box_h = c + d   # 3
        box_outline = Polygon(
            P(0, 0), P(box_w, 0), P(box_w, box_h), P(0, box_h), color=WHITE
        )
        box = DashedVMobject(box_outline, num_dashes=56, dashed_ratio=0.55, color=WHITE)
        box.set_stroke(WHITE, width=3)
        box.set_z_index(2)
        self.play(Create(box), run_time=1)

        box_line = MathTex(
            rf"{fmt(box_w)} \times {fmt(box_h)} = {fmt(box_w * box_h)}", font_size=34
        )
        box_line.scale(fit_factor(box_line))
        box_line.move_to([PANEL_X, ROW1_Y, 0])
        self.play(Write(box_line), run_time=1)
        cap3 = caption("Fit it in a 4 by 3 box")
        self.play(*swap(cap3), run_time=1)
        self.wait(3)

        # ---------------- Beat 4: cut away six pieces ----------------
        def piece(pts, color):
            p = Polygon(
                *[P(*q) for q in pts],
                stroke_width=0, fill_color=color, fill_opacity=PIECE_OPACITY,
            )
            p.set_z_index(1)
            return p

        blue = VGroup(
            piece([(0, 0), (3, 0), (3, 1)], BLUE),
            piece([(1, 2), (1, 3), (4, 3)], BLUE),
        )
        purple = VGroup(
            piece([(3, 1), (4, 1), (4, 3)], PURPLE),
            piece([(0, 0), (0, 2), (1, 2)], PURPLE),
        )
        grey = VGroup(
            piece([(3, 0), (4, 0), (4, 1), (3, 1)], GREY_B),
            piece([(0, 2), (1, 2), (1, 3), (0, 3)], GREY_B),
        )
        blue_area = 0.5 * a * c       # 1.5 each
        purple_area = 0.5 * b * d     # 1 each
        grey_area = b * c             # 1 each
        rest = box_w * box_h - 2 * (blue_area + purple_area + grey_area)  # 5

        sub = MathTex(
            fmt(box_w * box_h),
            "-", fmt(blue_area), "-", fmt(blue_area),
            "-", fmt(purple_area), "-", fmt(purple_area),
            "-", fmt(grey_area), "-", fmt(grey_area),
            "=", fmt(rest),
            font_size=34,
        )
        for i in (2, 4):
            sub[i].set_color(BLUE)
        for i in (6, 8):
            sub[i].set_color(PURPLE)
        for i in (10, 12):
            sub[i].set_color(GREY_B)
        sub.scale(fit_factor(sub))
        sub.move_to([PANEL_X, ROW2_Y, 0])

        cap4 = caption("Cut away the six pieces outside it")
        self.play(*swap(cap4), Write(sub[0]), run_time=1)
        self.play(FadeIn(blue), Write(sub[1:5]), run_time=1.5)
        self.wait(0.5)
        self.play(FadeIn(purple), Write(sub[5:9]), run_time=1.5)
        self.wait(0.5)
        self.play(FadeIn(grey), Write(sub[9:13]), run_time=1.5)
        self.wait(0.5)
        self.play(Write(sub[13:15]), run_time=1)
        self.play(Indicate(para, scale_factor=1.1), run_time=1.5)
        self.wait(1.5)

        # ---------------- Beat 5: det formula ----------------
        self.play(FadeOut(blue, purple, grey, box, box_line, sub), run_time=1)

        L1 = MathTex(r"\det A", "=", "a", "d", "-", "b", "c", font_size=34)
        color_letters(L1, idx_green=(2, 6), idx_red=(3, 5))
        L2 = MathTex(
            "=", fmt(a), r"\cdot", fmt(d), "-", fmt(b), r"\cdot", fmt(c),
            "=", fmt(DET), font_size=34,
        )
        color_letters(L2, idx_green=(1, 7), idx_red=(3, 5))
        L1.move_to([PANEL_X, ROW1_Y, 0])
        L2.move_to([PANEL_X, ROW2_Y, 0])
        L2.shift(RIGHT * (L1[1].get_x() - L2[0].get_x()))
        g12 = VGroup(L1, L2)
        s12 = fit_factor(g12)
        if s12 < 1.0:
            L1.scale(s12)
            L2.scale(s12)
            L1.move_to([PANEL_X, ROW1_Y, 0])
            L2.move_to([PANEL_X, ROW2_Y, 0])
            L2.shift(RIGHT * (L1[1].get_x() - L2[0].get_x()))
        g12.shift(RIGHT * (PANEL_X - g12.get_center()[0]))

        self.play(Write(L1), run_time=1)
        self.play(Write(L2), run_time=1.2)
        cap5 = caption(r"The area left over is exactly $\det A$")
        self.play(*swap(cap5), run_time=1)
        self.wait(3.8)

        # ---------------- Beat 6: the same cuts in letters ----------------
        self.play(FadeOut(L2), run_time=0.7)
        L3 = MathTex("(a+b)(c+d)", "-", "ac", "-", "bd", "-", "2bc", font_size=34)
        L3[2].set_color(BLUE)
        L3[4].set_color(PURPLE)
        L3[6].set_color(GREY_B)
        L4 = MathTex("=", "a", "d", "-", "b", "c", font_size=34)
        color_letters(L4, idx_green=(1, 5), idx_red=(2, 4))
        s34 = fit_factor(L3)
        L3.scale(s34)
        L4.scale(s34)
        L3.move_to([PANEL_X, ROW2_Y, 0])
        L4.move_to([PANEL_X, ROW3_Y, 0])
        L4.align_to(L3, LEFT)

        self.play(Write(L3), run_time=1.5)
        self.play(Write(L4), run_time=1)
        cap6 = caption(r"In letters, the same cuts leave $ad - bc$")
        self.play(*swap(cap6), run_time=1)
        self.wait(4.8)

        # ---------------- end: fade out (scene 3 starts from empty) ----------------
        self.play(FadeOut(*self.mobjects), run_time=0.5)
