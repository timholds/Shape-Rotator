from manim import *
import numpy as np

# ---------------------------------------------------------------- timeline
# All times are scene seconds (self.time).
T_WRITE = 1.5            # title writes in
T_CAR = 1.0              # car + road fade in
M0 = T_WRITE + T_CAR     # 2.5 s: wheels and road start moving
R0 = 8.0                 # beat 2: the car speeds up
R1 = R0 + 2.0            # 10.0 s: apparent spin flips to backward
R2 = R1 + 2.0            # 12.0 s: backward spin has settled
T_STOP = 21.5            # everything stops; hold to 23.0 s

TURN = 360.0             # degrees per turn

# Wheel angular velocity, degrees per second, Manim sign
# (negative = clockwise = forward for a car driving right).
OMEGA_KNOTS = [
    (M0, -0.5 * TURN),   # beat 1: 0.5 turns/s clockwise
    (R0, -0.5 * TURN),
    (R1, -1.0 * TURN),   # ramps to 1 turn/s clockwise
    (R1, +1.0 * TURN),   # abrupt flip: 1 turn/s counterclockwise (seen on video)
    (R2, +0.25 * TURN),  # slows to 0.25 turns/s counterclockwise, then steady
]
# Road-dash leftward scroll speed, units per second.
SPEED_KNOTS = [
    (M0, 1.5),
    (R0, 1.5),
    (R1, 6.0),           # ramps 1.5 -> 6 over 2 s, then stays at 6
]


def pl_integral(knots, t):
    """Integral from 0 to t of a piecewise-linear rate (0 before the first
    knot, constant after the last one)."""
    total = 0.0
    for (ta, va), (tb, vb) in zip(knots[:-1], knots[1:]):
        if t <= ta:
            return total
        if tb == ta:
            continue
        te = min(t, tb)
        ve = va + (vb - va) * (te - ta) / (tb - ta)
        total += 0.5 * (va + ve) * (te - ta)
    tl, vl = knots[-1]
    if t > tl:
        total += vl * (t - tl)
    return total


# ---------------------------------------------------------------- geometry
SPOKE_ANGLES = [90, 162, 234, 306, 18]   # frame-0 orientation
WHEEL_R = 0.7
REAR_C = np.array([-1.6, -1.1, 0.0])
FRONT_C = np.array([1.6, -1.1, 0.0])

ROAD_Y = -1.8
DASH_Y = -2.3
ROAD_XL, ROAD_XR = -7.0, 7.0
DASH_LEN, DASH_GAP = 0.6, 0.6


def unit(deg):
    a = deg * DEGREES
    return np.array([np.cos(a), np.sin(a), 0.0])


def make_wheel(center, r):
    tyre = Circle(radius=r).move_to(center)
    tyre.set_stroke(GREY_B, width=5).set_fill(BLACK, opacity=1)
    spokes = VGroup(*[
        Line(center, center + r * unit(a), color=WHITE, stroke_width=4)
        for a in SPOKE_ANGLES
    ])
    hub = Dot(center, radius=0.06, color=WHITE)
    wheel = VGroup(tyre, spokes, hub)
    wheel.center_pt = np.array(center)
    wheel.r = r
    return wheel


def set_wheel_angle(wheel, phi_deg):
    c, r = wheel.center_pt, wheel.r
    for spoke, a in zip(wheel[1], SPOKE_ANGLES):
        spoke.set_points_as_corners([c, c + r * unit(a + phi_deg)])


def dash_points(offset):
    """Bezier points for the dash row scrolled `offset` units to the left,
    clipped to the road's extent (one VMobject, one subpath per dash)."""
    period = DASH_LEN + DASH_GAP
    sh = offset % period
    pts = []
    x = ROAD_XL - period - sh
    while x < ROAD_XR:
        a, b = max(x, ROAD_XL), min(x + DASH_LEN, ROAD_XR)
        if b - a > 0.02:
            A = np.array([a, DASH_Y, 0.0])
            B = np.array([b, DASH_Y, 0.0])
            pts += [A, A + (B - A) / 3, A + 2 * (B - A) / 3, B]
        x += period
    return np.array(pts)


def caption(s):
    t = Text(s, font_size=30, color=WHITE)
    if t.width > 12.6:
        t.scale_to_fit_width(12.6)
    return t.move_to([0, -3.3, 0])


class Part1(Scene):
    def construct(self):
        # ---------------- beat 1: forward car, wheels turn clockwise
        title = Text("Why do wheels spin backwards on video?",
                     font_size=40, color=WHITE).move_to([0, 3.4, 0])

        road = Line([ROAD_XL, ROAD_Y, 0], [ROAD_XR, ROAD_Y, 0],
                    color=GREY_C, stroke_width=4)
        dashes = VMobject()
        dashes.set_stroke(GREY_B, width=4).set_fill(opacity=0)
        dashes.points = dash_points(0.0)

        body = RoundedRectangle(width=5.0, height=1.0, corner_radius=0.25)
        body.move_to([0, -0.6, 0])
        body.set_fill(TEAL_E, opacity=1).set_stroke(TEAL_B, width=3)
        cabin = Polygon([-1.5, -0.1, 0], [1.3, -0.1, 0],
                        [0.8, 0.8, 0], [-1.0, 0.8, 0])
        cabin.set_fill(TEAL_D, opacity=1).set_stroke(TEAL_B, width=3)
        window = Polygon([-1.25, 0.0, 0], [1.05, 0.0, 0],
                         [0.7, 0.65, 0], [-0.9, 0.65, 0])
        window.set_fill(GREY_E, opacity=1).set_stroke(width=0)

        rear = make_wheel(REAR_C, WHEEL_R)
        front = make_wheel(FRONT_C, WHEEL_R)
        wheels = [rear, front]

        car = VGroup(body, cabin, window, rear, front)

        self.play(Write(title), run_time=T_WRITE)
        self.play(FadeIn(road), FadeIn(dashes), FadeIn(car), run_time=T_CAR)

        # One driver moves everything from the scene clock, so wheels and
        # dashes follow the planned speed profile exactly.
        clock = ValueTracker(0)

        def drive(mob, dt):
            t = min(self.time, T_STOP)
            phi = pl_integral(OMEGA_KNOTS, t)
            s = pl_integral(SPEED_KNOTS, t)
            for w in wheels:
                set_wheel_angle(w, phi)
            dashes.points = dash_points(s)

        clock.add_updater(drive)
        self.add(clock)

        fwd_arrow = Arrow([-1, 1.5, 0], [1, 1.5, 0], buff=0, color=YELLOW,
                          stroke_width=6, tip_length=0.25)
        fwd_label = Text("forward", font_size=26, color=YELLOW).move_to([0, 1.85, 0])
        cap1 = caption("A car drives forward. Its wheels turn clockwise.")

        self.play(GrowArrow(fwd_arrow), FadeIn(fwd_label), run_time=0.8)
        self.play(FadeIn(cap1), run_time=0.6)
        self.wait(R0 - self.time)                      # to 8.0 s

        # ---------------- beat 2: speed up, then the wheels seem to reverse
        cap2 = caption("Faster... and on video, the wheels seem to turn backwards!")
        self.play(FadeOut(cap1), run_time=0.4)
        self.play(FadeIn(cap2), run_time=0.6)
        self.wait(R2 + 0.2 - self.time)                # backward spin settled

        R_ARC = 0.95
        TIP_L, TIP_W = 0.2, 0.2
        d_deg = (TIP_L / R_ARC) / DEGREES
        back_arc = Arc(radius=R_ARC, start_angle=-30 * DEGREES,
                       angle=(150 - d_deg) * DEGREES, arc_center=FRONT_C,
                       color=RED, stroke_width=5)
        apex = FRONT_C + R_ARC * unit(120)
        base_c = FRONT_C + R_ARC * unit(120 - d_deg)
        u = (apex - base_c) / np.linalg.norm(apex - base_c)
        n = np.array([-u[1], u[0], 0.0])
        back_tip = Polygon(apex, base_c + n * TIP_W / 2, base_c - n * TIP_W / 2)
        back_tip.set_fill(RED, opacity=1).set_stroke(RED, width=1)
        back_label = Text("backwards?", font_size=26, color=RED).move_to([3.4, 0.2, 0])

        self.play(Create(back_arc), run_time=1.0)
        self.play(FadeIn(back_tip), FadeIn(back_label), run_time=0.5)
        self.wait(17.0 - self.time)                    # to 17.0 s

        # ---------------- beat 3: the car is fine -- so what's going on?
        cap3 = caption("The car is fine. So what is actually going on?")
        self.play(FadeOut(cap2), run_time=0.4)
        self.play(FadeIn(cap3), run_time=0.6)
        self.wait(T_STOP - self.time)                  # motion continues

        # Everything stops where it is; hold the final picture.
        drive(clock, 0)
        clock.clear_updaters()
        self.wait(1.5)
