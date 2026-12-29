from manim import *

# Diagnostic build: computes the label placements and stops with a report.
PHI_A, THETA_A = 65 * DEGREES, -70 * DEGREES
PHI_B, THETA_B = 0.0, -90 * DEGREES
FOCAL = 20.0
P_XY = np.array([-1.8, -1.2])
LEVELS = [0.5, 1.0, 1.47, 2.0, 2.5]


def f(x, y):
    return 3 - x ** 2 / 4 - y ** 2 / 2


def grad(x, y):
    return np.array([-x / 2, -y])


def ell(c, t):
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
    pts = np.atleast_2d(np.asarray(pts, dtype=float))
    q = pts @ rot(phi, theta).T
    k = FOCAL / (FOCAL - q[:, 2]) * zoom
    return q[:, :2] * k[:, None]


def offset_point(p, dxy, phi, theta, zoom=1.0):
    R = rot(phi, theta)
    q = R @ np.asarray(p, dtype=float)
    k = FOCAL / (FOCAL - q[2]) * zoom
    return R.T @ (q + np.array([dxy[0] / k, dxy[1] / k, 0.0]))


def box_clear(c, w, h, obs):
    dx = np.maximum(np.abs(obs[:, 0] - c[0]) - w / 2, 0)
    dy = np.maximum(np.abs(obs[:, 1] - c[1]) - h / 2, 0)
    return float(np.sqrt(dx * dx + dy * dy).min())


def place(anchor, w, h, obs, rmin, rmax):
    best, best_score = anchor + np.array([0, -rmax]), -1e9
    for r in np.arange(rmin, rmax + 1e-9, 0.02):
        for ang in np.arange(0, TAU, TAU / 72):
            c = anchor + r * np.array([np.cos(ang), np.sin(ang)])
            if abs(c[0]) + w / 2 > 6.7 or c[1] - h / 2 < -2.85 or c[1] + h / 2 > 2.95:
                continue
            score = min(box_clear(c, w, h, obs), 0.15) - 0.15 * (r - rmin)
            if score > best_score:
                best, best_score = c, score
    return best


class Part4(ThreeDScene):
    def construct(self):
        self.set_camera_orientation(phi=PHI_A, theta=THETA_A)
        RA = rot(PHI_A, THETA_A)
        axes = ThreeDAxes(
            x_range=[-4, 4, 1], y_range=[-3, 3, 1], z_range=[0, 3.5, 1],
            x_length=8, y_length=6, z_length=3.5,
        )
        axes.set_color(GREY_B)
        wA = RA.T @ np.array([0.0, -1.3, 0.0])
        axes.shift(wA - axes.c2p(0, 0, 0))
        O = axes.c2p(0, 0, 0)
        k0 = FOCAL / (FOCAL - wA[2])
        ZOOM_B = 0.90 / k0
        SHIFT = np.array([0.0, -0.1 / 0.90, wA[2]]) - wA

        def W(p):
            return O + np.asarray(p, dtype=float)

        def scrA(p_ax):
            return project(W(p_ax), PHI_A, THETA_A)

        def scrB(p_ax):
            return project(W(p_ax) + SHIFT, PHI_B, THETA_B, ZOOM_B)

        cam = FOCAL * (RA.T @ np.array([0, 0, 1.0])) - O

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

        ranges = [(c, *front_range(c)) for c in LEVELS]
        Pz = f(*P_XY)
        P3 = axes.c2p(P_XY[0], P_XY[1], Pz)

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

        def path_ax(x):
            y = -(10 / 27) * x ** 2
            return np.array([x, y, f(x, y)])

        a147, b147 = 2 * np.sqrt(3 - 1.47), np.sqrt(2 * (3 - 1.47))
        bases = [(1.8, 1.2), (-1.8, 1.2), (1.8, -1.2), (a147, 0), (-a147, 0), (0, b147), (0, -b147),
                 (np.sqrt(2), 0), (-np.sqrt(2), 0), (0, 1), (0, -1)]
        xs = np.linspace(-1.8, 0, 300)
        path_pts = np.array([path_ax(x) for x in xs])
        lin = np.linspace(0, 1, 200)[:, None]
        x_axis_pts = np.array([-4, 0, 0]) + lin * np.array([8, 0, 0])
        y_axis_pts = np.array([0, -3, 0]) + lin * np.array([0, 6, 0])
        z_axis_pts = lin * np.array([0, 0, 3.5])
        rim_pts = ell(0.0, np.linspace(0, TAU, 900, endpoint=False))
        front_pts = np.concatenate([ell(c, np.linspace(t0, t1, 600)) for c, t0, t1 in ranges])
        full_pts = np.concatenate([ell(c, np.linspace(0, TAU, 900)) for c in LEVELS])
        parrow_pts = arrow_samples(*P_XY)
        all_arrow_pts = np.concatenate([arrow_samples(x, y) for x, y in bases])
        circ = 0.075 * np.stack([np.cos(np.linspace(0, TAU, 24)), np.sin(np.linspace(0, TAU, 24))], 1)
        obsA = np.concatenate([
            scrA(np.concatenate([front_pts, rim_pts, path_pts, parrow_pts,
                                 x_axis_pts, y_axis_pts, z_axis_pts])),
            scrA(np.array([[*P_XY, Pz]])) + circ,
        ])
        obsB = np.concatenate([
            scrB(np.concatenate([full_pts, rim_pts, path_pts, parrow_pts, all_arrow_pts,
                                 x_axis_pts, y_axis_pts])),
            scrB(np.array([[*P_XY, Pz]])) + circ,
        ])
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
        res = [
            ("P_A", plab, label_pos(plab, P_ax, 0.12, 0.5, "A"), "A", P_ax),
            ("x_A", xlab, label_pos(xlab, [4, 0, 0], 0.15, 0.5, "A"), "A", [4, 0, 0]),
            ("y_A", ylab, label_pos(ylab, [0, 3, 0], 0.15, 0.5, "A"), "A", [0, 3, 0]),
            ("z_A", zlab, label_pos(zlab, [0, 0, 3.5], 0.15, 0.5, "A"), "A", [0, 0, 3.5]),
            ("P_B", plab, label_pos(plab, P_ax, 0.12, 0.5, "B"), "B", P_ax),
            ("x_B", xlab, label_pos(xlab, [4, 0, 0], 0.15, 0.5, "B"), "B", [4, 0, 0]),
            ("y_B", ylab, label_pos(ylab, [0, 3, 0], 0.15, 0.5, "B"), "B", [0, 3, 0]),
        ]
        msg = []
        for name, lab, pos, view, anc in res:
            if view == "A":
                c = project(pos, PHI_A, THETA_A)[0]
                a = scrA(np.array(anc))[0]
                obs = obsA
            else:
                c = project(pos, PHI_B, THETA_B, ZOOM_B)[0]
                a = scrB(np.array(anc))[0]
                obs = obsB
            msg.append(f"{name}: anchor=({a[0]:.2f},{a[1]:.2f}) c=({c[0]:.2f},{c[1]:.2f}) "
                       f"w={lab.width:.2f} h={lab.height:.2f} clear={box_clear(c, lab.width, lab.height, obs):.3f}")
        msg.append("ranges " + str([(c, round(t0 * 180 / PI, 1), round(t1 * 180 / PI, 1)) for c, t0, t1 in ranges]))
        msg.append(f"ZOOM_B {ZOOM_B:.3f} SHIFT {np.round(SHIFT, 3)}")
        msg.append(f"c2p(1,2,3)-O {np.round(axes.c2p(1, 2, 3) - O, 4)}")
        camo = self.renderer.camera
        Rm = camo.generate_rotation_matrix()
        msg.append(f"rot diff {np.abs(Rm - RA).max():.2e}")
        camo.reset_rotation_matrix()
        pp = camo.project_point(P3)
        msg.append(f"manim P proj {np.round(pp, 3)} mine {np.round(scrA(np.array(P_ax))[0], 3)}")
        msg.append(f"summit A {np.round(scrA(np.array([0, 0, 3]))[0], 2)} rim-near A min y "
                   f"{scrA(rim_pts)[:, 1].min():.2f}; B y-axis ends {np.round(scrB(np.array([[0, -3, 0], [0, 3, 0]])), 2).tolist()}")
        raise ValueError(" || ".join(msg))
