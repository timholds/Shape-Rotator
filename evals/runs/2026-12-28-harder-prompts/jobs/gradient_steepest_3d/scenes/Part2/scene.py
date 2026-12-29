from manim import *
import numpy as np

# ---------------------------------------------------------------- constants
PHI = 65 * DEGREES
THETA = -70 * DEGREES

PX, PY = -1.8, -1.2


def f(x, y):
    return 3 - x ** 2 / 4 - y ** 2 / 2


FX = -PX / 2          # f_x at P = 0.9
FY = -PY              # f_y at P = 1.2
PZ = f(PX, PY)        # 1.47


def plane_z(x, y):
    """Tangent plane at P: z = 1.47 + 0.9 dx + 1.2 dy."""
    return PZ + FX * (x - PX) + FY * (y - PY)


UX, UY = 0.8, 0.6     # unit direction u

PLAB_OFF = np.array([-0.2, 0.22, 0.0])   # screen offset of the 'P' label


def unit(v):
    v = np.array(v, dtype=float)
    return v / np.linalg.norm(v)


class Part2(ThreeDScene):
    # ------------------------------------------------------------ helpers
    def fix(self, *mobs):
        """Register mobjects as fixed in frame without adding them."""
        self.camera.add_fixed_in_frame_mobjects(*mobs)
        return mobs[0]

    def scr(self, p):
        """Screen position of a 3D point with the current camera."""
        q = self.camera.project_point(np.array(p, dtype=float))
        return np.array([q[0], q[1], 0.0])

    def ftrans(self, src, tgt):
        """ReplacementTransform between fixed-in-frame mobjects.
        Pre-align so that no unregistered pieces appear mid-animation."""
        src.align_data(tgt.copy())
        self.camera.add_fixed_in_frame_mobjects(src, tgt)
        return ReplacementTransform(src, tgt)

    def slot(self, m, line):
        y = 3.3 if line == 1 else 2.6
        m.move_to(np.array([-6.6, y, 0]), aligned_edge=LEFT)
        return m

    def caption(self, s):
        c = Tex(s, font_size=30)
        if c.width > 12:
            c.scale_to_fit_width(12)
        c.move_to(np.array([0, -3.3, 0]))
        c.add_background_rectangle(opacity=0.85, buff=0.08)
        self.fix(c)
        return c

    def swap_caption(self, old, new):
        self.play(FadeOut(old), run_time=0.4)
        self.play(FadeIn(new), run_time=0.4)

    def label(self, tex, color, at, direction, buff):
        lab = MathTex(tex, font_size=26, color=color)
        lab.next_to(at, direction, buff=buff)
        lab.add_background_rectangle(opacity=0.9, buff=0.04)
        self.fix(lab)
        return lab

    def face_camera(self, arrow, start, end, view):
        """Spin a 3D arrow about its own axis so its head faces the camera."""
        d = unit(end - start)
        try:
            v = arrow.tip.get_vertices()
        except Exception:
            v = arrow.tip.get_anchors()
        n0 = np.cross(v[1] - v[0], v[2] - v[0])
        n0 = unit(n0 - np.dot(n0, d) * d)
        n1 = unit(view - np.dot(view, d) * d)
        ang = np.arctan2(np.dot(d, np.cross(n0, n1)), np.dot(n0, n1))
        if ang > PI / 2:          # a triangle looks the same from either side
            ang -= PI
        elif ang < -PI / 2:
            ang += PI
        arrow.rotate(ang, axis=d, about_point=start)
        return arrow

    def screen_flash(self, center, color=WHITE, r0=0.12, length=0.18, n=10):
        lines = VGroup(*[
            Line(center + r0 * d, center + (r0 + length) * d,
                 stroke_width=3, color=color)
            for d in [np.array([np.cos(a), np.sin(a), 0.0])
                      for a in np.linspace(0, TAU, n, endpoint=False)]
        ])
        self.fix(lines)
        return AnimationGroup(*[ShowPassingFlash(l, time_width=1.0) for l in lines])

    # ------------------------------------------------------------ scene
    def construct(self):
        # camera: phi 65, theta -70. The frame centre stays at ORIGIN until
        # the first frame is drawn (Cairo caches the frame offset then), so
        # the 3D world is shifted instead, to put the axes origin at (-1, -1.3).
        self.set_camera_orientation(phi=PHI, theta=THETA)
        R = self.camera.generate_rotation_matrix()
        view = R[2]                              # direction towards the camera
        W = -1.0 * R[0] - 1.3 * R[1]             # projects to (-1, -1.3), depth 0

        # ---------- the picture scene 1 ends on (redrawn) ----------
        axes = ThreeDAxes(
            x_range=[-4, 4, 1], y_range=[-3, 3, 1], z_range=[0, 3.5, 1],
            x_length=8, y_length=6, z_length=3.5,
        )
        axes.set_color(GREY_B)
        axes.shift(W - axes.c2p(0, 0, 0))

        s3, s6 = 2 * np.sqrt(3), np.sqrt(6)
        dome = Surface(
            lambda r, t: axes.c2p(s3 * r * np.cos(t), s6 * r * np.sin(t), 3 * (1 - r ** 2)),
            u_range=[0, 1], v_range=[0, TAU], resolution=(24, 48),
            checkerboard_colors=[BLUE_D, BLUE_E], fill_opacity=0.75,
            stroke_color=BLUE_B, stroke_width=0.4,
        )

        P3 = axes.c2p(PX, PY, PZ)
        G3 = axes.c2p(PX + FX, PY + FY, PZ)          # (-0.9, 0, 1.47)
        red = Arrow(P3, G3, buff=0, stroke_width=6, color=RED)

        dot = Dot(P3, radius=0.07, color=YELLOW)
        plab = MathTex("P", font_size=26, color=YELLOW)
        plab.add_background_rectangle(opacity=0.9, buff=0.04)
        plab.move_to(P3 + PLAB_OFF)

        f_tex = self.slot(MathTex(
            r"f(x, y) = 3 - \frac{x^2}{4} - \frac{y^2}{2}", font_size=34), 1)
        self.fix(f_tex)

        self.add(axes, dome, red, f_tex)
        self.add_fixed_orientation_mobjects(dot)
        # the label keeps a fixed screen offset from P while the camera moves
        self.add_fixed_orientation_mobjects(plab, center_func=lambda: P3)
        self.add_foreground_mobjects(dot, plab)

        # ---------- beat 1: zoom in, tangent plane ----------
        cap = self.caption(r"Zoom in on $P$.")
        self.play(FadeIn(cap), run_time=0.4)
        self.wait(0.8)

        fc1 = axes.c2p(-1.5, -0.9, 2.1)
        self.move_camera(zoom=1.6, frame_center=fc1, run_time=3)

        # camera is still from here on: swap the label for an identical
        # frame-fixed copy at the same screen spot
        plab2 = MathTex("P", font_size=26, color=YELLOW)
        plab2.add_background_rectangle(opacity=0.9, buff=0.04)
        plab2.move_to(self.scr(P3) + PLAB_OFF)
        self.fix(plab2)
        self.remove(plab)
        self.add_foreground_mobjects(plab2)

        corners = [(-2.2, -1.6), (-0.8, -1.6), (-0.8, -0.2), (-2.2, -0.2)]
        patch = Polygon(
            *[axes.c2p(x, y, plane_z(x, y)) for x, y in corners],
            fill_color=GREY_B, fill_opacity=0.55,
            stroke_color=GREY_B, stroke_width=1.5,
        )
        self.play(FadeIn(patch), run_time=1.5)

        cap2 = self.caption(r"Up close, the hill is nearly flat: its tangent plane.")
        self.swap_caption(cap, cap2)
        self.wait(2.6)

        # ---------- beat 2: unit steps in x and y ----------
        self.play(dome.animate.set_fill(opacity=0.15), FadeOut(red), run_time=1.2)

        plane_tex = self.slot(MathTex(
            r"z \approx 1.47 + ", r"0.9", r"\,\Delta x + ", r"1.2", r"\,\Delta y",
            font_size=34), 1)
        plane_tex[1].set_color(TEAL)
        plane_tex[3].set_color(PINK)
        self.play(self.ftrans(f_tex, plane_tex), run_time=1.5)
        self.wait(0.5)

        cap3 = self.caption(r"One unit in $x$ climbs $0.9$; one unit in $y$ climbs $1.2$.")
        self.swap_caption(cap2, cap3)

        X3 = axes.c2p(PX + 1, PY, plane_z(PX + 1, PY))      # (-0.8, -1.2, 2.37)
        Y3 = axes.c2p(PX, PY + 1, plane_z(PX, PY + 1))      # (-1.8, -0.2, 2.67)
        xarr = Arrow(P3, X3, buff=0, stroke_width=6, color=TEAL)
        yarr = Arrow(P3, Y3, buff=0, stroke_width=6, color=PINK)
        self.face_camera(xarr, P3, X3, view)
        self.face_camera(yarr, P3, Y3, view)
        fx_lab = self.label(r"f_x = 0.9", TEAL, self.scr(X3), RIGHT, 0.42)
        fy_lab = self.label(r"f_y = 1.2", PINK, self.scr(Y3), UL, 0.1)

        self.play(GrowArrow(xarr), run_time=1.2)
        self.play(FadeIn(fx_lab), run_time=0.5)
        self.wait(0.8)
        self.play(GrowArrow(yarr), run_time=1.2)
        self.play(FadeIn(fy_lab), run_time=0.5)
        self.wait(2.5)

        # ---------- beat 3: direction u and the staircase ----------
        self.play(
            xarr.animate.set_opacity(0.25), yarr.animate.set_opacity(0.25),
            FadeOut(fx_lab), FadeOut(fy_lab), run_time=1.0,
        )

        U3 = axes.c2p(PX + UX, PY + UY, plane_z(PX + UX, PY + UY))   # (-1.0, -0.6, 2.91)
        C3 = axes.c2p(PX + UX, PY, plane_z(PX + UX, PY))             # (-1.0, -1.2, 2.19)
        uarr = Arrow(P3, U3, buff=0, stroke_width=6, color=GREEN)
        self.face_camera(uarr, P3, U3, view)
        u_lab = self.label(r"\mathbf u = (0.8,\ 0.6)", GREEN, self.scr(U3), RIGHT, 0.45)

        self.play(GrowArrow(uarr), run_time=1.2)
        self.play(FadeIn(u_lab), run_time=0.5)

        cap4 = self.caption(
            r"Go $0.8$ in $x$, then $0.6$ in $y$: the same rise as along $\mathbf u$.")
        self.swap_caption(cap3, cap4)
        self.wait(1.0)

        tseg = Line(P3, C3, stroke_width=6, color=TEAL)
        pseg = Line(C3, U3, stroke_width=6, color=PINK)

        rise = MathTex(
            r"\text{rise}", r"=", r"0.9", r"(", r"0.8", r")", r"+",
            r"1.2", r"(", r"0.6", r")", r"=", r"0.72", r"+", r"0.72",
            r"=", r"1.44", font_size=34)
        rise[2].set_color(TEAL)
        rise[4].set_color(GREEN)
        rise[7].set_color(PINK)
        rise[9].set_color(GREEN)
        rise[16].set_color(ORANGE)
        if rise.width > 7.6:
            rise.scale_to_fit_width(7.6)
        self.slot(rise, 2)
        self.fix(rise)

        self.play(Create(tseg), Write(VGroup(*rise[0:6])), run_time=1.5)
        self.play(Create(pseg), Write(VGroup(*rise[6:11])), run_time=1.5)
        self.play(Write(VGroup(*rise[11:])), self.screen_flash(self.scr(U3)), run_time=1.2)
        self.wait(2.5)

        # ---------- beat 4: the general rule ----------
        D = MathTex(
            r"D_{\mathbf u} f", r"=", r"f_x", r"\,u_1", r"+", r"f_y", r"\,u_2",
            r"=", r"\nabla f", r"\cdot", r"\mathbf u", font_size=34)
        D[2].set_color(TEAL)
        D[3].set_color(GREEN)
        D[5].set_color(PINK)
        D[6].set_color(GREEN)
        D[8].set_color(RED)
        D[10].set_color(GREEN)
        self.slot(D, 2)
        self.fix(D)

        pairs = [(0, 0), (1, 1), (2, 2), (4, 3), (6, 4), (7, 5), (9, 6), (11, 7)]
        moves = [self.ftrans(rise[i], D[j]) for i, j in pairs]
        gone = [rise[k] for k in (3, 5, 8, 10, 12, 13, 14, 15, 16)]
        self.play(*moves, *[FadeOut(m) for m in gone], run_time=2.0)
        self.play(Write(VGroup(D[8], D[9], D[10])), run_time=1.0)

        box = SurroundingRectangle(D, color=YELLOW, buff=0.1)
        self.fix(box)
        self.play(Create(box), run_time=0.6)
        self.play(FadeOut(box), run_time=0.6)

        cap5 = self.caption(
            r"The slope along $\mathbf u$ is the dot product $\nabla f \cdot \mathbf u$.")
        self.swap_caption(cap4, cap5)
        self.wait(4.0)
