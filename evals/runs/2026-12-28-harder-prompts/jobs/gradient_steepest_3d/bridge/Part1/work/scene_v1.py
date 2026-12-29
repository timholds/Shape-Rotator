from manim import *
import numpy as np

# ---------------- the shared hill ----------------
def f(x, y):
    return 3 - x**2 / 4 - y**2 / 2


PX, PY = -1.8, -1.2
PZ = f(PX, PY)                    # 1.47
GX, GY = -PX / 2, -PY             # grad f(P) = (0.9, 1.2)
GRAD_ANGLE = np.arctan2(GY, GX)   # 53.13 degrees
RUN = 0.7                         # horizontal run of the walking path

INSET_C = np.array([5.3, 1.9, 0.0])
INSET_S = 0.9                     # screen units per unit in the inset map

AKW = dict(buff=0, stroke_width=6, max_stroke_width_to_length_ratio=20,
           max_tip_length_to_length_ratio=0.3)


def slope_at(phi):
    v = GX * np.cos(phi) + GY * np.sin(phi)
    return 0.0 if abs(v) < 0.005 else v


class Part1(ThreeDScene):
    def construct(self):
        self.set_camera_orientation(phi=65 * DEGREES, theta=-70 * DEGREES)
        cam = self.camera
        R = cam.generate_rotation_matrix()
        fd = cam.get_focal_distance()

        def world_for_screen(sx, sy, depth=0.0):
            k = (fd - depth) / fd
            return R.T @ np.array([sx * k, sy * k, depth])

        def project(p):
            q = R @ np.asarray(p, dtype=float)
            k = fd / (fd - q[2])
            return np.array([q[0] * k, q[1] * k]), q[2]

        def ff(*mobs):
            cam.add_fixed_in_frame_mobjects(*mobs)

        def fo(*mobs):
            cam.add_fixed_orientation_mobjects(*mobs)

        def caption(s):
            c = Tex(s, font_size=30)
            if c.width > 12:
                c.scale_to_fit_width(12)
            c.move_to([0, -3.3, 0])
            ff(c)
            return c

        # ---------------- axes and dome ----------------
        axes = ThreeDAxes(
            x_range=[-4, 4, 1], y_range=[-3, 3, 1], z_range=[0, 3.5, 1],
            x_length=8, y_length=6, z_length=3.5,
            axis_config={"color": GREY_B},
        )
        # put the axes origin at screen (-1, -1.3)
        axes.shift(world_for_screen(-1.0, -1.3, 0.0) - axes.c2p(0, 0, 0))
        c2p = axes.c2p

        ra, rb = 2 * np.sqrt(3), np.sqrt(6)
        dome = Surface(
            lambda r, t: c2p(ra * r * np.cos(t), rb * r * np.sin(t), 3 * (1 - r**2)),
            u_range=[0, 1], v_range=[0, TAU], resolution=(24, 48),
            checkerboard_colors=[BLUE_D, BLUE_E], fill_opacity=0.75,
            stroke_color=BLUE_B, stroke_width=0.4,
        )

        def axis_label(s, p):
            lab = MathTex(s, font_size=24, color=GREY_A).move_to(p)
            fo(lab)
            return lab

        xl = axis_label("x", c2p(4.35, 0, 0))
        yl = axis_label("y", c2p(0, 3.35, 0))
        zl = axis_label("z", c2p(0, 0, 3.85))

        # ---------------- the point P ----------------
        P3 = c2p(PX, PY, PZ)
        dotP = Dot(P3, radius=0.07, color=YELLOW).set_z_index(4)
        pS, pD = project(P3)
        labP = MathTex("P", font_size=26, color=YELLOW).set_z_index(4)
        labP.move_to(world_for_screen(pS[0] - 0.35, pS[1] + 0.62, pD))
        fo(dotP, labP)

        # ================= Beat 1 =================
        title = Tex("Why does the gradient point the steepest way uphill?", font_size=40)
        if title.width > 12.6:
            title.scale_to_fit_width(12.6)
        title.move_to([0, 3.4, 0])
        ff(title)

        self.play(Write(title), run_time=1.5)
        self.play(
            Create(axes), Create(dome, lag_ratio=0.004),
            FadeIn(xl), FadeIn(yl), FadeIn(zl),
            run_time=2.5,
        )
        self.play(GrowFromCenter(dotP), run_time=0.5)
        self.play(FadeIn(labP), run_time=0.4)
        cap = caption(r"You stand at $P$ on a hill whose height is $z = f(x, y)$.")
        self.play(FadeIn(cap), run_time=0.4)
        self.wait(4.7)

        # ================= Beat 2 =================
        line1 = MathTex(r"f(x, y) = 3 - \frac{x^2}{4} - \frac{y^2}{2}", font_size=34)
        y1 = min(3.3, 3.68 - line1.height / 2)
        line1.move_to([-6.6 + line1.width / 2, y1, 0])

        line2 = MathTex(r"P = (-1.8,\ -1.2)", font_size=34)
        grad_line = MathTex(
            r"\nabla f", r"= \big(", r"-\tfrac{x}{2}", r",\ ", r"-y", r"\big) = (",
            r"0.9", r",\ ", r"1.2", r")", r"\text{ at } P",
            font_size=34,
        )
        grad_line[0].set_color(RED)
        for i in (2, 6):
            grad_line[i].set_color(TEAL)
        for i in (4, 8):
            grad_line[i].set_color(PINK)
        if grad_line.width > 5.0:
            grad_line.scale_to_fit_width(5.0)
        h2 = max(line2.height, grad_line.height)
        y2 = min(2.6, line1.get_bottom()[1] - 0.2 - h2 / 2)
        line2.move_to([-6.6 + line2.width / 2, y2, 0])
        grad_line.move_to([-6.6 + grad_line.width / 2, y2, 0])
        ff(line1, line2, grad_line)

        # inset map (view from straight above)
        circ = DashedVMobject(Circle(radius=INSET_S), num_dashes=36).set_stroke(GREY_B, width=2)
        circ.move_to(INSET_C)
        hline = Line([4.2, 1.9, 0], [6.4, 1.9, 0], color=GREY_B, stroke_width=1.5)
        vline = Line([5.3, 0.9, 0], [5.3, 3.0, 0], color=GREY_B, stroke_width=1.5)
        ixl = MathTex("x", font_size=24, color=GREY_A).next_to(hline.get_end(), RIGHT, buff=0.12)
        iyl = MathTex("y", font_size=24, color=GREY_A).next_to(vline.get_end(), UP, buff=0.1)
        inset = VGroup(circ, hline, vline, ixl, iyl)
        ff(inset)

        u_ar = Arrow(INSET_C, INSET_C + INSET_S * RIGHT, color=GREEN, tip_length=0.2, **AKW)
        u_ar.set_z_index(2)

        def ulab_pos(phi):
            d = np.array([np.cos(phi), np.sin(phi), 0.0])
            n = np.array([d[1], -d[0], 0.0])  # clockwise side of the arrow
            return INSET_C + 0.55 * d + 0.28 * n

        u_lab = MathTex(r"\mathbf u", font_size=26, color=GREEN)
        u_lab.add_background_rectangle(opacity=1, buff=0.04)
        u_lab.move_to(ulab_pos(0)).set_z_index(3)
        ff(u_ar, u_lab)

        # 3D: horizontal arrow from P, walking path on the surface
        def flat_arrow(phi, L, color, z):
            end = c2p(PX + L * np.cos(phi), PY + L * np.sin(phi), PZ)
            return Arrow(P3, end, color=color, tip_length=0.25, **AKW).set_z_index(z)

        def path_pt(phi, s):
            x, y = PX + s * np.cos(phi), PY + s * np.sin(phi)
            return c2p(x, y, f(x, y))

        def walk_path(phi):
            return ParametricFunction(
                lambda s: path_pt(phi, s), t_range=[0, RUN, 0.02],
                color=GREEN, stroke_width=7,
            ).set_z_index(2)

        g_ar = flat_arrow(0.0, 1.0, GREEN, 2)
        g_path = walk_path(0.0)
        g_dot = Dot(path_pt(0.0, RUN), radius=0.06, color=GREEN).set_z_index(3)
        fo(g_dot)

        # readout
        ref = MathTex(r"\text{slope} =", r"0.90", font_size=32)
        ro_lab = ref[0]
        ro_num = DecimalNumber(0.9, num_decimal_places=2, font_size=32, color=ORANGE)
        ro_num.move_to([ro_lab.get_right()[0] + 0.15 + ro_num.width / 2, ref[1].get_center()[1], 0])
        readout = VGroup(ro_lab, ro_num)
        readout.move_to([5.3, 0.45, 0])
        ff(readout)

        self.play(FadeOut(title), FadeOut(cap), run_time=0.5)
        self.play(Write(line1), run_time=1.0)
        self.play(Write(line2), run_time=0.7)
        cap = caption(r"Walk away from $P$ in direction $\mathbf u$. How steep is it?")
        self.play(FadeIn(inset), FadeIn(cap), run_time=0.6)
        self.play(
            GrowArrow(u_ar), FadeIn(u_lab), GrowArrow(g_ar), Create(g_path),
            run_time=1.2,
        )
        self.play(FadeIn(g_dot), FadeIn(readout), run_time=0.5)
        self.wait(2.5)

        # ================= Beat 3 =================
        phi = ValueTracker(0.0)
        state = {"a": 0.0}

        def upd_uar(m):
            v = phi.get_value()
            m.rotate(v - state["a"], about_point=INSET_C)
            state["a"] = v

        u_ar.add_updater(upd_uar)
        u_lab.add_updater(lambda m: m.move_to(ulab_pos(phi.get_value())))

        g_ar_live = always_redraw(lambda: flat_arrow(phi.get_value(), 1.0, GREEN, 2))
        g_path_live = always_redraw(lambda: walk_path(phi.get_value()))
        self.remove(g_ar, g_path)
        self.add(g_path_live, g_ar_live)
        g_dot.add_updater(lambda m: m.move_to(path_pt(phi.get_value(), RUN)))

        def upd_num(m):
            m.set_value(slope_at(phi.get_value()))
            m.set_color(ORANGE)
            cam.add_fixed_in_frame_mobjects(m)

        ro_num.add_updater(upd_num)

        self.play(FadeOut(cap), run_time=0.4)
        cap = caption("Every direction has its own slope: up, down, or level.")
        self.play(FadeIn(cap), run_time=0.4)
        self.play(phi.animate.set_value(TAU), run_time=8, rate_func=linear)
        self.wait(1.2)

        # ================= Beat 4 =================
        self.play(phi.animate.set_value(TAU + GRAD_ANGLE), run_time=2, rate_func=smooth)
        self.play(FadeOut(cap), run_time=0.4)
        cap = caption(r"Steepest climb: slope $1.50$, at $53.13^\circ$ from the $x$-axis.")
        self.play(FadeIn(cap), run_time=0.4)
        self.wait(3.2)

        # ================= Beat 5 =================
        r_ar = Arrow(P3, c2p(PX + GX, PY + GY, PZ), color=RED, tip_length=0.25, **AKW)
        r_ar.set_z_index(1)
        r_in = Arrow(INSET_C, INSET_C + INSET_S * np.array([GX, GY, 0.0]),
                     color=RED, tip_length=0.2, **AKW).set_z_index(1)
        grad_lab = MathTex(r"\nabla f", font_size=26, color=RED)
        grad_lab.next_to(r_in.get_end(), UR, buff=0.06).set_z_index(3)
        ff(r_in, grad_lab)

        self.play(GrowArrow(r_ar), GrowArrow(r_in), run_time=1.5)
        self.play(FadeIn(grad_lab), FadeOut(line2), FadeOut(cap), run_time=0.5)
        cap = caption("The gradient points exactly that way. Why?")
        self.play(Write(grad_line), FadeIn(cap), run_time=1.2)
        self.wait(4.8)
