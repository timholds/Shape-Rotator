from manim import *
import numpy as np

# ---------------------------------------------------------------- constants
ETA = 1.9
BETA = 0.5
SCALE = 0.9                      # point (x, y) is drawn at screen (0.9x, 0.9y)
START = np.array([-5.0, 1.0])
F_LEVELS = [1.0, 0.6, 0.3, 0.12, 0.03]
CONTOUR_COLORS = [BLUE_E, BLUE_D, BLUE_C, BLUE_B, BLUE_A]
N_GD = 51
N_MOM = 20

TITLE_Y = 3.4
FORMULA_Y = 2.4
READOUT_Y = -2.2
CAPTION_Y = -3.3


def grad(p):
    return np.array([p[0] / 25.0, p[1]])


def plain_gd(n):
    pts = [START.copy()]
    for _ in range(n):
        p = pts[-1]
        pts.append(p - ETA * grad(p))
    return np.array(pts)


def momentum_run(n):
    pts = [START.copy()]
    v = np.zeros(2)
    for _ in range(n):
        p = pts[-1]
        v = BETA * v - ETA * grad(p)
        pts.append(p + v)
    return np.array(pts)


def to_screen(p):
    return np.array([SCALE * p[0], SCALE * p[1], 0.0])


GD = plain_gd(N_GD)
MOM = momentum_run(N_MOM)
GD_DIST = np.linalg.norm(GD, axis=1)
MOM_DIST = np.linalg.norm(MOM, axis=1)
GD_S = np.array([to_screen(p) for p in GD])
MOM_S = np.array([to_screen(p) for p in MOM])

# --- checks against the storyboard's must_be_correct
assert np.allclose(GD[1], [-4.62, -0.9], atol=1e-9)
assert np.allclose(MOM[1], [-4.62, -0.9], atol=1e-9)
assert np.allclose(GD[10], [-2.268, 0.349], atol=1e-3)
assert np.allclose(GD[20], [-1.029, 0.122], atol=1e-3)
assert np.allclose(MOM[2], [-4.079, -0.140], atol=1e-3)
assert np.allclose(MOM[5], [-2.440, -0.200], atol=1e-3)
assert np.allclose(MOM[10], [-0.860, 0.039], atol=1e-3)
assert f"{GD_DIST[0]:.2f}" == "5.10"
assert f"{GD_DIST[10]:.2f}" == "2.29"
assert f"{GD_DIST[20]:.2f}" == "1.04"
assert f"{GD_DIST[30]:.2f}" == "0.47"
assert f"{GD_DIST[40]:.2f}" == "0.21"
assert f"{GD_DIST[50]:.2f}" == "0.10"
assert f"{GD_DIST[51]:.2f}" == "0.09"
assert f"{MOM_DIST[10]:.2f}" == "0.86"
assert f"{MOM_DIST[20]:.2f}" == "0.09"
assert int(np.argmax(GD_DIST <= MOM_DIST[20])) == 51


# ---------------------------------------------------------------- helpers
def reached(t, n_points):
    """Index of the last iterate reached at step parameter t."""
    return int(min(np.floor(t + 1e-6), n_points - 1))


def pos_at(P, t):
    t = min(max(t, 0.0), len(P) - 1.0)
    i = reached(t, len(P))
    if i >= len(P) - 1:
        return P[-1].copy()
    a = t - i
    return P[i] + a * (P[i + 1] - P[i])


def live_text(get_str, get_color, pos, font_size=26):
    state = {"key": (get_str(), get_color())}
    mob = Text(state["key"][0], font_size=font_size, color=state["key"][1]).move_to(pos)

    def upd(m):
        key = (get_str(), get_color())
        if key != state["key"]:
            state["key"] = key
            m.become(Text(key[0], font_size=font_size, color=key[1]).move_to(pos))

    mob.add_updater(upd)
    return mob


def caption(s):
    if "$" in s:
        # Tex glyphs come out smaller than Text glyphs at the same font_size:
        # match the x-height of a size-30 Text caption.
        factor = Text("x", font_size=30).height / Tex("x", font_size=30).height
        mob = Tex(s, font_size=30 * factor)
    else:
        mob = Text(s, font_size=30)
    if mob.width > 13.0:
        mob.scale_to_fit_width(13.0)
    return mob.move_to([0, CAPTION_Y, 0])


def make_path(P_S, tracker, color, z):
    path = VMobject(stroke_color=color, stroke_width=3, fill_opacity=0)
    path.joint_type = LineJointType.ROUND
    path.set_z_index(z)

    def upd(m):
        t = tracker.get_value()
        i = reached(t, len(P_S))
        pts = list(P_S[: i + 1]) + [pos_at(P_S, t)]
        m.set_points_as_corners(np.array(pts))

    upd(path)
    path.add_updater(upd)
    return path


def make_trail(P_S, tracker, color, z):
    dots = VGroup(*[Dot(p, radius=0.04, color=color) for p in P_S])
    dots.set_z_index(z)

    def upd(m):
        i = reached(tracker.get_value(), len(P_S))
        for k, d in enumerate(m):
            d.set_opacity(1.0 if k <= i else 0.0)

    upd(dots)
    dots.add_updater(upd)
    return dots


def make_runner_dot(P_S, tracker, color, radius, z):
    dot = Dot(P_S[0], radius=radius, color=color)
    dot.set_z_index(z)
    dot.add_updater(lambda m: m.move_to(pos_at(P_S, tracker.get_value())))
    return dot


# ---------------------------------------------------------------- scene
class Part3(Scene):
    def construct(self):
        t = ValueTracker(0.0)   # step parameter shared by both runs

        # ---------------- Beat 1: valley, start, readouts
        title = Text("The race", font_size=40).move_to([0, TITLE_Y, 0])
        self.play(FadeIn(title), run_time=0.8)

        contours = VGroup()
        for f, c in zip(F_LEVELS, CONTOUR_COLORS):
            w = 2 * SCALE * np.sqrt(50 * f)
            h = 2 * SCALE * np.sqrt(2 * f)
            contours.add(Ellipse(width=w, height=h, color=c, stroke_width=2))
        contours.set_z_index(0)
        self.play(
            LaggedStart(*[Create(c) for c in contours], lag_ratio=0.25),
            run_time=1.5,
        )
        min_dot = Dot(ORIGIN, radius=0.07, color=WHITE).set_z_index(2.5)
        self.play(FadeIn(min_dot), run_time=0.4)

        gd_dot = make_runner_dot(GD_S, t, ORANGE, 0.12, 3)
        mom_dot = make_runner_dot(MOM_S, t, GREEN, 0.09, 4)
        self.play(FadeIn(gd_dot), FadeIn(mom_dot), run_time=0.6)

        gd_path = make_path(GD_S, t, ORANGE, 1)
        gd_trail = make_trail(GD_S, t, ORANGE, 1)
        mom_path = make_path(MOM_S, t, GREEN, 2)
        mom_trail = make_trail(MOM_S, t, GREEN, 2)
        self.add(gd_path, gd_trail, mom_path, mom_trail)

        counter_color = [WHITE]
        counter = live_text(
            lambda: f"step {reached(t.get_value(), len(GD_S))}",
            lambda: counter_color[0],
            [0, FORMULA_Y, 0],
        )
        dist_label = Text("distance to minimum", font_size=26, color=WHITE).move_to(
            [0, READOUT_Y, 0]
        )
        gd_ro = live_text(
            lambda: f"plain GD: {GD_DIST[reached(t.get_value(), len(GD_S))]:.2f}",
            lambda: ORANGE,
            [-4.3, READOUT_Y, 0],
        )
        mom_ro = live_text(
            lambda: f"momentum: {MOM_DIST[reached(t.get_value(), len(MOM_S))]:.2f}",
            lambda: GREEN,
            [4.3, READOUT_Y, 0],
        )
        self.play(
            FadeIn(counter), FadeIn(dist_label), FadeIn(gd_ro), FadeIn(mom_ro),
            run_time=0.6,
        )
        self.wait(0.6)

        cap1 = caption(
            r"Same start, same step size $\eta = 1.9$; momentum adds $\beta = 0.5$"
        )
        self.play(FadeIn(cap1), run_time=0.4)
        self.wait(3.4)

        # ---------------- Beat 2: both take 20 steps, 0.5 s per step
        sec_per_step = 0.5

        def run_to(target, *extra):
            dur = (target - t.get_value()) * sec_per_step
            self.play(t.animate.set_value(target), *extra,
                      run_time=dur, rate_func=linear)

        run_to(4.2)
        run_to(5.0, FadeOut(cap1))
        cap2 = caption("Momentum's side-to-side swings die out; it slides down the floor")
        run_to(5.8, FadeIn(cap2))
        run_to(20.0)
        self.wait(2.5)

        # ---------------- Beat 3: momentum freezes, plain GD continues to step 51
        for m in (mom_dot, mom_path, mom_trail, mom_ro):
            m.clear_updaters()
        # final GREEN readout: 'momentum: 0.09' stays at (4.3, -2.2);
        # 'at step 20' goes on a second GREEN line directly below it
        mom_final2 = Text(f"at step {N_MOM}", font_size=26, color=GREEN)
        mom_final2.next_to(mom_ro, DOWN, buff=0.2)
        counter_color[0] = ORANGE
        self.play(
            FadeIn(mom_final2, shift=0.15 * DOWN),
            counter.animate.set_color(ORANGE),
            run_time=0.6,
        )
        self.wait(0.4)

        sec_per_step = 0.15
        run_to(float(N_GD))
        self.wait(0.5)

        self.play(FadeOut(cap2), run_time=0.4)
        cap3 = caption("Plain GD needs 51 steps to get as close")
        self.play(FadeIn(cap3), run_time=0.4)
        self.wait(3.6)

        self.play(
            *[FadeOut(m) for m in self.mobjects if not isinstance(m, ValueTracker)],
            run_time=0.5,
        )
