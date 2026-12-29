from manim import *

# ---------------------------------------------------------------- constants
PHI_A, THETA_A = 65 * DEGREES, -70 * DEGREES   # opening 3D view
PHI_B, THETA_B = 0.0, -90 * DEGREES            # straight-down view
FOCAL = 20.0                                   # ThreeDCamera default focal distance
P_XY = np.array([-1.8, -1.2])
LEVELS = [0.5, 1.0, 1.47, 2.0, 2.5]


def f(x, y):
    return 3 - x ** 2 / 4 - y ** 2 / 2


def grad(x, y):
    return np.array([-x / 2, -y])


def ell(c, t):
    """Level curve f = c: x^2/4 + y^2/2 = 3 - c, at height c."""
    a, b = 2 * np.sqrt(3 - c), np.sqrt(2 * (3 - c))
    t = np.asarray(t, dtype=float)
    return np.stack([a * np.cos(t), b * np.sin(t), np.full_like(t, c)], axis=-1)


def rot(phi, theta):
    a = -theta - PI / 2
    rz = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1.0]])
    b = -phi
    rx = np.array([[1.0, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]])
    return rx @ rz


def project(pts, phi, theta, zoom=1.0):
    """Screen position of world points, as the ThreeDCamera draws them."""
    pts = np.atleast_2d(np.asarray(pts, dtype=float))
    q = pts @ rot(phi, theta).T
    k = FOCAL / (FOCAL - q[:, 2]) * zoom
    return q[:, :2] * k[:, None]


def offset_point(p, dxy, phi, theta, zoom=1.0):
    """World point at the same camera depth as p that appears dxy away from p on screen."""
    R = rot(phi, theta)
    q = R @ np.asarray(p, dtype=float)
    k = FOCAL / (FOCAL - q[2]) * zoom
    return R.T @ (q + np.array([dxy[0] / k, dxy[1] / k, 0.0]))


def box_clear(c, w, h, obs):
    """Gap between a label box and stroked obstacles (columns: x, y, stroke half-width)."""
    dx = np.maximum(np.abs(obs[:, 0] - c[0]) - w / 2, 0)
    dy = np.maximum(np.abs(obs[:, 1] - c[1]) - h / 2, 0)
    return float((np.sqrt(dx * dx + dy * dy) - obs[:, 2]).min())


def place(anchor, w, h, obs, rmin, rmax):
    """Label centre near anchor that keeps the label box clear of the obstacles."""
    best, best_score = anchor + np.array([0, -rmax]), -1e9
    for r in np.arange(rmin, rmax + 1e-9, 0.01):
        for ang in np.arange(0, TAU, TAU / 144):
            c = anchor + r * np.array([np.cos(ang), np.sin(ang)])
            if abs(c[0]) + w / 2 > 6.7 or c[1] - h / 2 < -2.85 or c[1] + h / 2 > 2.95:
                continue
            score = min(box_clear(c, w, h, obs), 0.15) - 0.15 * (r - rmin)
            if score > best_score:
                best, best_score = c, score
    return best


def caption(s):
    t = Tex(s, font_size=30, color=WHITE)
    if t.width > 12:
        t.scale_to_fit_width(12)
    return t.move_to([0, -3.3, 0])


class Part4(ThreeDScene):
    def construct(self):
        self.set_camera_orientation(phi=PHI_A, theta=THETA_A)
        RA = rot(PHI_A, THETA_A)

        # ------------------------------------------------ axes and dome
        axes = ThreeDAxes(
            x_range=[-4, 4, 1], y_range=[-3, 3, 1], z_range=[0, 3.5, 1],
            x_length=8, y_length=6, z_length=3.5,
        )
        axes.set_color(GREY_B)
        wA = RA.T @ np.array([0.0, -1.3, 0.0])      # axes origin appears at (0, -1.3)
        axes.shift(wA - axes.c2p(0, 0, 0))
        O = axes.c2p(0, 0, 0)

        # top-down view: zoom so the y-axis fits, and slide the hill to centre it
        k0 = FOCAL / (FOCAL - wA[2])
        ZOOM_B = 0.90 / k0
        SHIFT = np.array([0.0, -0.1 / 0.90, wA[2]]) - wA

        def W(p):                                    # axes coords -> world (opening placement)
            return O + np.asarray(p, dtype=float)

        def scrA(p_ax):
            return project(W(p_ax), PHI_A, THETA_A)

        def scrB(p_ax):
            return project(W(p_ax) + SHIFT, PHI_B, THETA_B, ZOOM_B)

        dome = Surface(
            lambda u, v: axes.c2p(2 * np.sqrt(3) * u * np.cos(v), np.sqrt(6) * u * np.sin(v), 3 * (1 - u ** 2)),
            u_range=[0, 1], v_range=[0, TAU], resolution=(24, 48),
            checkerboard_colors=[BLUE_D, BLUE_E], fill_opacity=0.75,
            stroke_color=BLUE_B, stroke_width=0.4,
        )

        # ------------------------------------------------ level curves (front / hidden back arcs)
        cam = FOCAL * (RA.T @ np.array([0, 0, 1.0])) - O   # camera position in axes coords

        def front_range(c, n=1440):
            ts = np.linspace(0, TAU, n, endpoint=False)
            p = ell(c, ts)
            nrm = np.stack([p[:, 0] / 2, p[:, 1], np.ones(n)], axis=1)
            vis = np.einsum("ij,ij->i", nrm, cam - p) > 0
            if vis.all():
                return 0.0, TAU
            i0 = np.where(vis & ~np.roll(vis, 1))[0][0]
            j = i0
            while vis[j % n]:
                j += 1
            return i0 * TAU / n, j * TAU / n

        fronts, backs, ranges = [], [], []
        for c in LEVELS:
            t0, t1 = front_range(c)
            ranges.append((c, t0, t1))
            sw = 4 if abs(c - 1.47) < 1e-9 else 2
            fronts.append(ParametricFunction(
                lambda t, c=c: axes.c2p(*ell(c, t)), t_range=[t0, t1, 0.02],
                color=WHITE, stroke_width=sw))
            backs.append(ParametricFunction(
                lambda t, c=c: axes.c2p(*ell(c, t)), t_range=[t1, t0 + TAU, 0.02],
                color=WHITE, stroke_width=sw))

        # ------------------------------------------------ P, gradient arrows, steepest path
        Pz = f(*P_XY)                                       # 1.47
        P3 = axes.c2p(P_XY[0], P_XY[1], Pz)
        pdot = Dot(P3, radius=0.07, color=YELLOW)

        def grad_arrow(x, y):
            h = f(x, y)
            g = 0.4 * grad(x, y)
            return Arrow(
                axes.c2p(x, y, h), axes.c2p(x + g[0], y + g[1], h), buff=0,
                color=RED, stroke_width=6, tip_length=0.18,
                max_tip_length_to_length_ratio=0.35, max_stroke_width_to_length_ratio=40,
            )

        def arrow_samples(x, y):
            h = f(x, y)
            g = 0.4 * grad(x, y)
            L = np.linalg.norm(g)
            d = np.array([g[0], g[1], 0.0]) / L
            tl = min(0.18, 0.35 * L)
            s = np.linspace(0, 1, 40)[:, None]
            start = np.array([x, y, h])
            end = start + np.array([g[0], g[1], 0.0])
            perp = np.array([-d[1], d[0], 0.0])
            base = end - tl * d
            c1, c2 = base + perp * tl / 2, base - perp * tl / 2
            return np.concatenate([start + s * (end - start), c1 + s * (end - c1),
                                   c2 + s * (end - c2), c1 + s * (c2 - c1)])

        parrow = grad_arrow(*P_XY)

        def path_ax(x):
            y = -(10 / 27) * x ** 2
            return np.array([x, y, f(x, y)])

        path = ParametricFunction(lambda x: axes.c2p(*path_ax(x)), t_range=[-1.8, 0, 0.01],
                                  color=RED, stroke_width=5)

        a147, b147 = 2 * np.sqrt(3 - 1.47), np.sqrt(2 * (3 - 1.47))
        bases = [(1.8, 1.2), (-1.8, 1.2), (1.8, -1.2), (a147, 0), (-a147, 0), (0, b147), (0, -b147),
                 (np.sqrt(2), 0), (-np.sqrt(2), 0), (0, 1), (0, -1)]

        # ------------------------------------------------ obstacles for label placement
        xs = np.linspace(-1.8, 0, 300)
        path_pts = np.array([path_ax(x) for x in xs])
        lin = np.linspace(0, 1, 200)[:, None]
        axis_pts = np.concatenate([
            np.array([-4, 0, 0]) + lin * np.array([8, 0, 0]),
            np.array([0, -3, 0]) + lin * np.array([0, 6, 0]),
        ])
        z_axis_pts = lin * np.array([0, 0, 3.5])
        rim_pts = ell(0.0, np.linspace(0, TAU, 900, endpoint=False))
        parrow_pts = arrow_samples(*P_XY)
        all_arrow_pts = np.concatenate([arrow_samples(x, y) for x, y in bases])
        circ = 0.075 * np.stack([np.cos(np.linspace(0, TAU, 24)), np.sin(np.linspace(0, TAU, 24))], 1)

        def tag(scr, hw):
            return np.column_stack([scr, np.full(len(scr), hw)])

        def level_hw(c):
            return 0.02 if abs(c - 1.47) < 1e-9 else 0.01

        obsA = np.concatenate(
            [tag(scrA(ell(c, np.linspace(t0, t1, 600))), level_hw(c)) for c, t0, t1 in ranges]
            + [tag(scrA(rim_pts), 0.01), tag(scrA(path_pts), 0.025), tag(scrA(parrow_pts), 0.03),
               tag(scrA(np.concatenate([axis_pts, z_axis_pts])), 0.015),
               tag(scrA(np.array([[*P_XY, Pz]])) + circ, 0.0)]
        )
        obsB = np.concatenate(
            [tag(scrB(ell(c, np.linspace(0, TAU, 900))), level_hw(c)) for c in LEVELS]
            + [tag(scrB(rim_pts), 0.01), tag(scrB(path_pts), 0.025),
               tag(scrB(np.concatenate([parrow_pts, all_arrow_pts])), 0.03),
               tag(scrB(axis_pts), 0.015),
               tag(scrB(np.array([[*P_XY, Pz]])) + circ, 0.0)]
        )

        # ------------------------------------------------ labels (face the camera)
        plab = MathTex("P", font_size=26, color=YELLOW)
        xlab = MathTex("x", font_size=24, color=GREY_A)
        ylab = MathTex("y", font_size=24, color=GREY_A)
        zlab = MathTex("z", font_size=24, color=GREY_A)

        def label_pos(lab, anchor_ax, rmin, rmax, view):
            anchor_ax = np.asarray(anchor_ax, dtype=float)
            if view == "A":
                a_scr = scrA(anchor_ax)[0]
                c = place(a_scr, lab.width, lab.height, obsA, rmin, rmax)
                return offset_point(W(anchor_ax), c - a_scr, PHI_A, THETA_A)
            a_scr = scrB(anchor_ax)[0]
            c = place(a_scr, lab.width, lab.height, obsB, rmin, rmax)
            return offset_point(W(anchor_ax) + SHIFT, c - a_scr, PHI_B, THETA_B, ZOOM_B)

        P_ax = [P_XY[0], P_XY[1], Pz]
        plab.move_to(label_pos(plab, P_ax, 0.12, 0.5, "A"))
        xlab.move_to(label_pos(xlab, [4, 0, 0], 0.15, 0.5, "A"))
        ylab.move_to(label_pos(ylab, [0, 3, 0], 0.15, 0.5, "A"))
        zlab.move_to(label_pos(zlab, [0, 0, 3.5], 0.15, 0.5, "A"))
        plab_B = label_pos(plab, P_ax, 0.12, 0.6, "B")
        xlab_B = label_pos(xlab, [4, 0, 0], 0.15, 0.5, "B")
        ylab_B = label_pos(ylab, [0, 3, 0], 0.15, 0.5, "B")

        # ================================================ beat 1: hill, P, level curves
        self.add_fixed_orientation_mobjects(xlab, ylab, zlab)
        self.play(FadeIn(axes), FadeIn(dome), FadeIn(xlab), FadeIn(ylab), FadeIn(zlab), run_time=1.5)
        self.add_fixed_orientation_mobjects(pdot, plab)
        self.play(GrowFromCenter(pdot), FadeIn(plab), GrowArrow(parrow), run_time=1.0)
        self.play(*[Create(m) for m in fronts], run_time=3)
        self.bring_to_front(parrow, pdot)

        cap1 = caption("Level curves: walk along one and your height never changes.")
        self.add_fixed_in_frame_mobjects(cap1)
        self.play(FadeIn(cap1), run_time=0.4)
        self.wait(3.1)

        # ================================================ beat 2: steepest route to the summit
        self.play(FadeOut(cap1), run_time=0.4)
        cap2 = caption(r"Keep stepping along $\nabla f$: the steepest route to the top.")
        self.add_fixed_in_frame_mobjects(cap2)
        self.play(FadeIn(cap2), run_time=0.4)

        rider = Dot(P3, radius=0.055, color=YELLOW)
        self.add_fixed_orientation_mobjects(rider)
        self.play(
            Create(path, rate_func=smooth),
            UpdateFromAlphaFunc(rider, lambda m, a: m.move_to(axes.c2p(*path_ax(-1.8 + 1.8 * a))),
                                rate_func=smooth),
            run_time=4,
        )
        self.play(FadeOut(rider), run_time=0.4)
        self.bring_to_front(parrow, pdot)
        self.wait(2.8)

        # ================================================ beat 3: look straight down
        for b in backs:
            b.set_stroke(opacity=0)
        self.add(*backs)
        self.bring_to_front(parrow, pdot)
        axes.generate_target()
        axes.target.shift(SHIFT)
        axes.target.z_axis.set_opacity(0)
        self.move_camera(
            phi=PHI_B, theta=THETA_B, zoom=ZOOM_B, run_time=3,
            added_anims=[
                MoveToTarget(axes),
                dome.animate.shift(SHIFT).set_fill(opacity=0.3),
                *[m.animate.shift(SHIFT) for m in fronts],
                *[b.animate.shift(SHIFT).set_stroke(opacity=1) for b in backs],
                path.animate.shift(SHIFT),
                parrow.animate.shift(SHIFT),
                pdot.animate.shift(SHIFT),
                plab.animate.move_to(plab_B),
                xlab.animate.move_to(xlab_B),
                ylab.animate.move_to(ylab_B),
                FadeOut(zlab),
            ],
        )
        self.wait(0.3)
        arrows = [grad_arrow(x, y) for x, y in bases]
        self.play(*[GrowArrow(a) for a in arrows], run_time=1.5)
        self.bring_to_front(pdot)
        self.wait(0.5)
        self.play(FadeOut(cap2), run_time=0.4)
        cap3 = caption(r"From above, $\nabla f$ crosses every level curve at a right angle.")
        self.add_fixed_in_frame_mobjects(cap3)
        self.play(FadeIn(cap3), run_time=0.4)
        self.wait(3.6)

        # ================================================ beat 4: the takeaway
        summary = MathTex(r"D_{\mathbf u} f", r"=", r"|\nabla f|", r"\cos\theta", r"\le", r"|\nabla f|",
                          font_size=34)
        summary[0][1].set_color(GREEN)
        summary[2][1:3].set_color(RED)
        summary[5][1:3].set_color(RED)
        summary.move_to([0, 3.4, 0])
        self.add_fixed_in_frame_mobjects(summary)
        self.play(Write(summary), run_time=1.5)
        self.play(FadeOut(cap3), run_time=0.4)
        cap4 = caption(r"So $\nabla f$ points steepest uphill, with slope $|\nabla f|$.")
        self.add_fixed_in_frame_mobjects(cap4)
        self.play(FadeIn(cap4), run_time=0.4)
        self.wait(4.4)
