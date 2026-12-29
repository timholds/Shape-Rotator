from manim import *
import numpy as np

# ---------------- style-guide constants ----------------
TITLE_Y = 3.4
CAPTION_Y = -3.3
PIVOT = np.array([-3.6, 2.7, 0.0])
ROD_LEN = 2.7
FORCE_SCALE = 3.0  # screen units per mg
BOB_R = 0.18


def agm(a, b):
    for _ in range(200):
        if abs(a - b) <= 1e-12:
            break
        a, b = (a + b) / 2.0, np.sqrt(a * b)
    return a


def period_ratio(theta0_deg):
    """Exact T/T_0 = 1 / AGM(1, cos(theta0/2)), theta0 in degrees."""
    return 1.0 / agm(1.0, np.cos(np.radians(theta0_deg) / 2.0))


def make_caption(s, color=WHITE):
    if "$" in s:
        m = Tex(s, font_size=30, color=color)
    else:
        m = Text(s, font_size=30, color=color)
    if m.width > 13.2:
        m.scale_to_fit_width(13.2)
    m.move_to([0, CAPTION_Y, 0])
    return m


def bob_point(theta_deg):
    th = np.radians(theta_deg)
    return PIVOT + ROD_LEN * np.array([np.sin(th), -np.cos(th), 0.0])


def make_force_graph():
    axes = Axes(
        x_range=[0, 90, 15],
        y_range=[0, 1.6, 0.5],
        x_length=5.0,
        y_length=4.0,
        tips=False,
        axis_config={"color": GREY_B},
    )
    axes.shift(np.array([0.9, -2.0, 0.0]) - axes.c2p(0, 0))
    xlabels = VGroup(
        *[
            MathTex(rf"{d}^\circ", font_size=24).next_to(axes.c2p(d, 0), DOWN, buff=0.2)
            for d in (30, 60, 90)
        ]
    )
    ylabels = VGroup(
        *[
            MathTex(s, font_size=24).next_to(axes.c2p(0, v), LEFT, buff=0.2)
            for s, v in (("0.5", 0.5), ("1.0", 1.0), ("1.5", 1.5))
        ]
    )
    xlab = MathTex(r"\theta", font_size=26).next_to(xlabels[-1], RIGHT, buff=0.25)
    line = axes.plot(lambda x: x * np.pi / 180.0, x_range=[0, 90, 1], color=GREEN)
    curve = axes.plot(lambda x: np.sin(np.radians(x)), x_range=[0, 90, 0.5], color=YELLOW)
    line_lab = MathTex(r"\theta", font_size=26, color=GREEN).next_to(
        axes.c2p(90, np.pi / 2), RIGHT, buff=0.15
    )
    curve_lab = MathTex(r"\sin\theta", font_size=26, color=YELLOW).next_to(
        axes.c2p(90, 1.0), RIGHT, buff=0.15
    )
    return axes, xlabels, ylabels, xlab, line, curve, line_lab, curve_lab


class Part3(Scene):
    def construct(self):
        # ============ Beat 1: pendulum at 90 deg, assumed vs real pull (13 s) ============
        title = Text("Why big swings run slow", font_size=40).move_to([0, TITLE_Y, 0])

        # Force graph picked up from scene 2 (without shading), present from the first frame
        fax, fxl, fyl, fxlab, fline, fcurve, fline_lab, fcurve_lab = make_force_graph()
        self.add(fax, fxl, fyl, fxlab, fline, fcurve, fline_lab, fcurve_lab)

        # Shared pendulum held at 90 degrees
        theta0 = 90
        bob_pos = bob_point(theta0)
        ceiling = Line(PIVOT + np.array([-0.6, 0.05, 0]), PIVOT + np.array([0.6, 0.05, 0]),
                       color=GREY, stroke_width=3)
        pivot_dot = Dot(PIVOT, radius=0.05, color=GREY)
        vert = DashedLine(PIVOT, PIVOT + DOWN * ROD_LEN, color=GREY, stroke_width=2)
        rod = Line(PIVOT, bob_pos, color=WHITE, stroke_width=3)
        bob = Dot(bob_pos, radius=BOB_R, color=ORANGE)
        arc = Arc(radius=0.6, start_angle=-PI / 2, angle=np.radians(theta0),
                  arc_center=PIVOT, color=GREY_B)
        mid_ang = -PI / 2 + np.radians(theta0) / 2
        arc_lab = MathTex(r"90^\circ", font_size=26).move_to(
            PIVOT + 1.0 * np.array([np.cos(mid_ang), np.sin(mid_ang), 0])
        )

        self.play(
            FadeIn(title),
            Create(ceiling), FadeIn(pivot_dot), Create(vert), Create(rod), FadeIn(bob),
            run_time=1.0,
        )
        self.play(Create(arc), FadeIn(arc_lab), run_time=0.8)
        self.wait(0.4)

        # Assumed pull mg*theta (theta = pi/2 rad) -> GREEN arrow, straight down
        th_rad = np.radians(theta0)
        g_len = FORCE_SCALE * th_rad  # 4.71
        g_x = -0.65
        g_arrow = Arrow([g_x, PIVOT[1], 0], [g_x, PIVOT[1] - g_len, 0], buff=0, color=GREEN)
        g_lab = MathTex(rf"mg\,\theta = {th_rad:.2f}\,mg", font_size=26, color=GREEN)
        g_lab.move_to([-2.6, PIVOT[1] - g_len, 0])
        if g_lab.get_right()[0] > g_x - 0.45:
            g_lab.shift(LEFT * (g_lab.get_right()[0] - (g_x - 0.45)))

        cap1 = make_caption(r"The textbook formula assumes the pull is $mg\,\theta$ at every angle.")
        self.play(GrowArrow(g_arrow), FadeIn(cap1), run_time=1.5)
        self.play(FadeIn(g_lab), run_time=0.6)
        self.wait(3.2)

        # Real pull mg sin(theta) -> RED arrow, straight down
        r_len = FORCE_SCALE * np.sin(th_rad)  # 3.00
        r_x = -1.15
        r_arrow = Arrow([r_x, PIVOT[1], 0], [r_x, PIVOT[1] - r_len, 0], buff=0, color=RED)
        r_lab = MathTex(r"mg\sin 90^\circ = mg", font_size=26, color=RED)
        r_lab.move_to([-2.6, PIVOT[1] - r_len, 0])
        if r_lab.get_right()[0] > r_x - 0.45:
            r_lab.shift(LEFT * (r_lab.get_right()[0] - (r_x - 0.45)))

        cap2 = make_caption(r"At $90^\circ$ that would be $1.57\,mg$, but the real pull is only $mg$.")
        self.play(FadeOut(cap1), run_time=0.3)
        self.play(GrowArrow(r_arrow), FadeIn(cap2), run_time=1.5)
        self.play(FadeIn(r_lab), run_time=0.6)
        self.wait(3.1)

        # ============ Beat 2: the gap on the force graph (8 s) ============
        top_g = fax.c2p(90, np.pi / 2)
        top_y = fax.c2p(90, 1.0)
        vline = DashedLine(fax.c2p(90, 0), top_g, color=GREY, stroke_width=2)
        gdot = Dot(top_g, radius=0.08, color=GREEN)
        ydot = Dot(top_y, radius=0.08, color=YELLOW)
        gval = MathTex(f"{np.pi / 2:.2f}", font_size=26, color=GREEN)
        gval.next_to(gdot, LEFT, buff=0.15).shift(UP * 0.12)
        yval = MathTex(f"{np.sin(np.pi / 2):.2f}", font_size=26, color=YELLOW)
        yval.next_to(ydot, LEFT, buff=0.15).shift(UP * 0.28)

        pct = 100.0 * np.sin(th_rad) / th_rad  # 63.7 -> 64%
        cap3 = make_caption(f"At 90° it's only {pct:.0f}% of the assumed pull, so the swing is slower.")
        self.play(FadeOut(cap2), run_time=0.3)
        self.play(Create(vline), FadeIn(cap3), run_time=1.0)
        self.play(FadeIn(gdot), FadeIn(ydot), FadeIn(gval), FadeIn(yval), run_time=0.8)
        self.wait(5.9)

        # ============ Beat 3: the exact period curve (11 s) ============
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=1.0)

        pax = Axes(
            x_range=[0, 180, 30],
            y_range=[0, 3, 0.5],
            x_length=10.0,
            y_length=4.6,
            tips=False,
            axis_config={"color": GREY_B},
        )
        pax.shift(np.array([-5.2, -2.0, 0.0]) - pax.c2p(0, 0))
        pxl = VGroup(
            *[
                MathTex(rf"{d}^\circ", font_size=24).next_to(pax.c2p(d, 0), DOWN, buff=0.2)
                for d in range(0, 181, 30)
            ]
        )
        pyl = VGroup(
            *[
                MathTex(str(v), font_size=24).next_to(pax.c2p(0, v), LEFT, buff=0.2)
                for v in (1, 2, 3)
            ]
        )
        x_axis_lab = MathTex(r"\theta_0", font_size=26).next_to(pax.c2p(180, 0), RIGHT, buff=0.35)
        y_axis_lab = MathTex(r"T / T_0", font_size=26).next_to(pax.c2p(0, 3), UP, buff=0.3)

        tb_line = DashedLine(pax.c2p(0, 1), pax.c2p(180, 1), color=GREEN)
        tb_lab = MathTex(r"\text{textbook}", font_size=26, color=GREEN)
        tb_lab.next_to(np.array([-2.8, pax.c2p(0, 1)[1], 0]), DOWN, buff=0.18)

        pcurve = pax.plot(period_ratio, x_range=[0, 175, 0.25], color=YELLOW)
        asym = DashedLine(pax.c2p(180, 0), pax.c2p(180, 3), color=GREY)
        asym_lab = MathTex(r"T \to \infty", font_size=26).next_to(pax.c2p(180, 3), RIGHT, buff=0.15)

        self.play(Create(pax), FadeIn(pxl), FadeIn(pyl), FadeIn(x_axis_lab), FadeIn(y_axis_lab),
                  run_time=1.5)
        self.play(Create(tb_line), FadeIn(tb_lab), run_time=1.0)
        cap4 = make_caption("Yellow: the exact period, as a multiple of the textbook value.")
        self.play(FadeIn(cap4), run_time=0.3)
        self.play(Create(pcurve), run_time=3.0)
        self.play(Create(asym), FadeIn(asym_lab), run_time=1.0)
        self.wait(3.2)

        # ============ Beat 4: small release angles (9 s) ============
        th = ValueTracker(0.0)

        dot = Dot(radius=0.1, color=YELLOW)
        dot.add_updater(lambda m: m.move_to(pax.c2p(th.get_value(), period_ratio(th.get_value()))))
        dot.update()

        RO = 30
        ro_l1 = MathTex(r"\theta_0 =", font_size=RO, color=YELLOW)
        ro_l2 = MathTex(r"T/T_0 =", font_size=RO, color=YELLOW)
        # placeholders with the widest content fix the layout
        ph_ang = DecimalNumber(175, num_decimal_places=0, unit=r"^\circ", font_size=RO)
        ph_rat = DecimalNumber(2.878, num_decimal_places=3, font_size=RO)
        ph_ang.next_to(ro_l1, RIGHT, buff=0.12).align_to(ro_l1[0][0], DOWN)
        ro_l2.next_to(ph_ang, RIGHT, buff=0.62)
        ro_l2.shift(UP * (ro_l1[0][0].get_bottom()[1] - ro_l2[0][0].get_bottom()[1]))
        ph_rat.next_to(ro_l2, RIGHT, buff=0.12).align_to(ro_l2[0][0], DOWN)
        layout = VGroup(ro_l1, ph_ang, ro_l2, ph_rat)
        layout.move_to([-2.0, 2.3, 0])
        if layout.get_left()[0] < -3.95:
            layout.shift(RIGHT * (-3.95 - layout.get_left()[0]))

        ro_ang = DecimalNumber(0, num_decimal_places=0, unit=r"^\circ", font_size=RO, color=YELLOW)
        ro_rat = DecimalNumber(1.0, num_decimal_places=3, font_size=RO, color=YELLOW)

        def upd_ang(m):
            m.set_value(th.get_value())
            m.next_to(ro_l1, RIGHT, buff=0.12)
            m.align_to(ro_l1[0][0], DOWN)

        def upd_rat(m):
            m.set_value(period_ratio(th.get_value()))
            m.next_to(ro_l2, RIGHT, buff=0.12)
            m.align_to(ro_l2[0][0], DOWN)

        ro_ang.add_updater(upd_ang)
        ro_rat.add_updater(upd_rat)
        ro_ang.update()
        ro_rat.update()
        readout = VGroup(ro_l1, ro_ang, ro_l2, ro_rat)

        self.play(FadeIn(dot), FadeIn(readout), run_time=0.8)
        self.wait(0.4)
        self.play(th.animate.set_value(10), run_time=1.5)
        self.wait(1.0)
        self.play(th.animate.set_value(30), run_time=1.5)
        self.wait(1.0)

        x0 = pax.c2p(0, 0)
        x20 = pax.c2p(20, 0)
        ytop = pax.c2p(0, 3)
        shade = Rectangle(width=x20[0] - x0[0], height=ytop[1] - x0[1],
                          fill_color=GREEN, fill_opacity=0.2, stroke_width=0)
        shade.move_to([(x0[0] + x20[0]) / 2, (x0[1] + ytop[1]) / 2, 0])
        shade.set_z_index(-1)
        cap5 = make_caption("Up to 20°: within 1% of the textbook value.")
        self.play(FadeOut(cap4), run_time=0.3)
        self.play(FadeIn(shade), FadeIn(cap5), run_time=1.0)
        self.wait(1.5)

        # ============ Beat 5: 90 and 150 degrees (9 s) ============
        self.play(th.animate.set_value(90), run_time=2.5)
        cap6 = make_caption("At 90°: 18% longer. At 150°: 76% longer.")
        self.play(FadeOut(cap5), run_time=0.3)
        self.play(FadeIn(cap6), run_time=0.3)
        self.wait(1.7)
        self.play(th.animate.set_value(150), run_time=2.0)
        self.wait(2.2)

        # ============ Beat 6: toward 180 degrees (8 s) ============
        self.play(th.animate.set_value(175), run_time=2.0)
        cap7 = make_caption(
            r"Released straight up at $180^\circ$, it would balance forever: $T \to \infty$."
        )
        self.play(FadeOut(cap6), run_time=0.3)
        self.play(
            Indicate(asym, scale_factor=1.0),
            Indicate(asym_lab),
            FadeIn(cap7),
            run_time=1.2,
        )
        self.wait(4.5)
