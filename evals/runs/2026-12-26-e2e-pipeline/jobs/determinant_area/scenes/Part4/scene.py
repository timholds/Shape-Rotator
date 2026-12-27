from manim import *
import numpy as np

# ---------------------------------------------------------------- layout
PLANE_ORIGIN = np.array([-4.5, -0.8, 0.0])   # scene 4 placement of the plane origin
PANEL_X = 4.3
PANEL_FS = 34
PANEL_MAX_W = 5.0                              # keeps the panel 0.3 inside the right edge
CAPTION_Y = -3.3
ARC_R = 0.6


def caption(tex):
    c = Tex(tex, font_size=30, color=WHITE)
    if c.width > 13.0:
        c.scale_to_fit_width(13.0)
    c.move_to([0, CAPTION_Y, 0])
    return c


def fit_panel(mob, y):
    if mob.width > PANEL_MAX_W:
        mob.scale_to_fit_width(PANEL_MAX_W)
    mob.move_to([PANEL_X, y, 0])
    return mob


class Part4(Scene):
    def construct(self):
        # ------------------------------------------------------------ grid
        plane = NumberPlane(
            x_range=[-2, 6, 1],
            y_range=[-2, 3, 1],
            x_length=8,
            y_length=5,
            background_line_style={
                "stroke_color": BLUE_E,
                "stroke_width": 2,
                "stroke_opacity": 0.5,
            },
            axis_config={
                "stroke_color": GREY_B,
                "stroke_width": 2,
                "include_numbers": False,
            },
        )
        plane.shift(PLANE_ORIGIN - plane.c2p(0, 0))
        O = plane.c2p(0, 0)

        def P(x, y):
            return plane.c2p(x, y)

        title = Text("Zero and negative determinants", font_size=40, color=WHITE)
        title.move_to([0, 3.4, 0])

        # ------------------------------------------------------------ arrows, labels, square
        def arrow_to(x, y, color):
            return Arrow(O, P(x, y), buff=0, stroke_width=6, color=color)

        green = arrow_to(1, 0, GREEN)
        red = arrow_to(0, 1, RED)

        i_lbl = MathTex(r"\hat{\imath}", font_size=26, color=GREEN)
        i_lbl.next_to(P(1, 0), DR, buff=0.08)
        j_lbl = MathTex(r"\hat{\jmath}", font_size=26, color=RED)
        j_lbl.next_to(P(0, 1), UL, buff=0.07)

        square = Polygon(
            P(0, 0), P(1, 0), P(1, 1), P(0, 1),
            stroke_color=YELLOW, stroke_width=3,
            fill_color=YELLOW, fill_opacity=0.5,
        )

        # image of the unit square under M = [[2, 1], [0, t]]
        def shape_at(tv):
            # thickens to stroke width 6 as the shape flattens onto the x-axis
            sw = 3 + 3 * max(0.0, 1 - abs(tv) / 0.25)
            return Polygon(
                P(0, 0), P(2, 0), P(3, tv), P(1, tv),
                stroke_color=YELLOW, stroke_width=sw,
                fill_color=YELLOW, fill_opacity=0.5,
            )

        # orientation marker: arc from angle 0 (green) to atan2(t, 1) (red)
        def arc_at(tv):
            hidden = abs(tv) < 0.05
            theta = float(np.arctan2(tv, 1.0))
            if hidden:
                theta = 0.05
            a = Arc(radius=ARC_R, start_angle=0, angle=theta, arc_center=O,
                    color=WHITE, stroke_width=4)
            tl = min(0.2, 0.45 * ARC_R * abs(theta))
            a.add_tip(tip_length=tl, tip_width=tl)
            if hidden:
                a.set_opacity(0)
            return a

        # ------------------------------------------------------------ panel
        m_lbl = MathTex(r"M =", font_size=PANEL_FS)
        mat = Matrix([["2", "1"], ["0", "t"]], h_buff=1.0)
        mat.scale(PANEL_FS / 48)
        mat.set_column_colors(GREEN, RED)
        det_lbl = MathTex(r"\det M = 2t", font_size=PANEL_FS)
        mat.next_to(m_lbl, RIGHT, buff=0.2)
        det_lbl.next_to(mat, RIGHT, buff=0.7)
        mline = VGroup(m_lbl, mat, det_lbl)
        fit_panel(mline, 1.9)

        t = ValueTracker(2.0)

        def t_shown():
            v = round(t.get_value(), 1)
            return 0.0 if v == 0 else v

        def det_shown():
            v = round(2 * t_shown(), 1)
            return 0.0 if v == 0 else v

        t_lbl = MathTex(r"t =", font_size=PANEL_FS)
        t_num = DecimalNumber(2.0, num_decimal_places=1, font_size=PANEL_FS)
        d_lbl = MathTex(r"\det M =", font_size=PANEL_FS)
        d_num = DecimalNumber(4.0, num_decimal_places=1, font_size=PANEL_FS)
        w_t = DecimalNumber(-1.0, num_decimal_places=1, font_size=PANEL_FS).width
        w_d = DecimalNumber(-2.0, num_decimal_places=1, font_size=PANEL_FS).width
        t_num.next_to(t_lbl, RIGHT, buff=0.15)
        t_num.align_to(t_lbl, DOWN)
        d_lbl.next_to(t_lbl, RIGHT, buff=0.15 + w_t + 0.7)
        d_lbl.align_to(t_lbl, DOWN)
        d_num.next_to(d_lbl, RIGHT, buff=0.15)
        d_num.align_to(d_lbl, DOWN)
        readout = VGroup(t_lbl, t_num, d_lbl, d_num)
        left = t_lbl.get_left()[0]
        right = d_num.get_left()[0] + w_d
        cy = readout.get_center()[1]
        readout.shift(np.array([PANEL_X - (left + right) / 2, 0.4 - cy, 0]))

        # ------------------------------------------------------------ beat 1
        self.play(
            FadeIn(plane), FadeIn(title), FadeIn(square),
            FadeIn(green), FadeIn(red), FadeIn(i_lbl), FadeIn(j_lbl),
            run_time=1,
        )
        self.wait(0.5)
        self.play(Write(mline), run_time=1)
        self.wait(0.5)
        self.play(
            FadeOut(i_lbl, run_time=0.5),
            FadeOut(j_lbl, run_time=0.5),
            Transform(green, arrow_to(2, 0, GREEN), run_time=1.5),
            Transform(red, arrow_to(1, 2, RED), run_time=1.5),
            ApplyMatrix([[2, 1], [0, 2]], square, about_point=O, run_time=1.5),
        )
        cap1 = caption(r"$t$ is the height. At $t = 2$ the area is 4")
        self.play(Write(readout), FadeIn(cap1), run_time=1)
        self.wait(3.5)

        # everything that depends on t follows it from here on
        t_num.add_updater(lambda m: m.set_value(t_shown()))
        d_num.add_updater(lambda m: m.set_value(det_shown()))
        red.add_updater(lambda m: m.become(arrow_to(1, t.get_value(), RED)))
        square.add_updater(lambda m: m.become(shape_at(t.get_value())))

        # ------------------------------------------------------------ beat 2
        arc = arc_at(2.0)
        cap2 = caption(r"The white arrow turns from green to red: counterclockwise")
        self.play(Create(arc), FadeOut(cap1), FadeIn(cap2), run_time=1)
        arc.add_updater(lambda m: m.become(arc_at(t.get_value())))
        self.wait(5)

        # ------------------------------------------------------------ beat 3
        cap3 = caption(r"Lower $t$ to 0: the square is squashed onto a line")
        self.play(FadeOut(cap2), FadeIn(cap3), run_time=1)
        self.play(t.animate.set_value(0.0), run_time=4, rate_func=smooth)
        self.wait(4)

        # ------------------------------------------------------------ beat 4
        cap4 = caption(r"Past zero the square flips over: $\det M = -2$")
        self.play(
            t.animate(run_time=2, rate_func=smooth).set_value(-1.0),
            FadeOut(cap3, run_time=1),
            FadeIn(cap4, run_time=1),
        )
        self.wait(6)
        for m in (t_num, d_num, red, square, arc):
            m.clear_updaters()

        # ------------------------------------------------------------ beat 5
        cap5 = caption(r"Area is still 2; the minus sign records the flip")
        self.play(FadeOut(cap4), FadeIn(cap5), run_time=1)
        self.wait(0.5)
        self.play(Indicate(arc, scale_factor=1.3), run_time=1)
        self.wait(0.5)
        self.play(Indicate(d_num), run_time=1)
        self.wait(3)

        # ------------------------------------------------------------ beat 6
        to_fade = [plane, title, square, green, red, arc, mline, readout, cap5]
        self.play(*[FadeOut(m) for m in to_fade], run_time=1)

        s1 = MathTex(r"|\det A| = \text{the factor by which } A \text{ scales area}",
                     font_size=36)
        s2 = MathTex(r"\det A < 0: \ A \text{ flips the plane over}", font_size=36)
        s3 = MathTex(r"\det A = 0: \ A \text{ squashes the plane onto a line or a point}",
                     font_size=36)
        for s, y in ((s1, 1.2), (s2, 0.0), (s3, -1.2)):
            if s.width > 13.0:
                s.scale_to_fit_width(13.0)
            s.move_to([0, y, 0])
        box = SurroundingRectangle(s1, color=YELLOW, buff=0.2)

        self.play(Write(s1), run_time=1)
        self.wait(1)
        self.play(Write(s2), run_time=1)
        self.wait(1)
        self.play(Write(s3), run_time=1)
        self.wait(1)
        self.play(Create(box), run_time=1)
        self.wait(4)
        self.play(*[FadeOut(m) for m in (s1, s2, s3, box)], run_time=0.5)
