from manim import *
import numpy as np

# ---------------------------------------------------------------- style guide
EXHAUST = "#B08968"                  # exhaust valve / burnt gas colour
AXIS_X = -3.0                        # cylinder axis
C = np.array([-3.0, -1.7, 0.0])      # crank centre
CRANK_R = 0.7
ROD_L = 2.0

# draw order, back to front
Z_DISC, Z_ARM, Z_ROD, Z_PISTON, Z_PIN, Z_HUB = 1, 2, 3, 4, 5, 6
Z_WALL, Z_VALVE, Z_PLUG, Z_NOTE = 7, 8, 9, 12


def crank_pin(theta_deg):
    """Crank pin P; theta in degrees, clockwise from straight up."""
    t = np.deg2rad(theta_deg)
    return np.array([C[0] + CRANK_R * np.sin(t), C[1] + CRANK_R * np.cos(t), 0.0])


def piston_pin(theta_deg):
    """Piston pin W, always on the cylinder axis; the rod keeps length 2.0."""
    t = np.deg2rad(theta_deg)
    y = C[1] + CRANK_R * np.cos(t) + np.sqrt(ROD_L ** 2 - (CRANK_R * np.sin(t)) ** 2)
    return np.array([AXIS_X, y, 0.0])


def make_valve(x, colour):
    """A closed valve: plate plugging the gap in the head, stem rising 0.5."""
    plate = Rectangle(width=0.56, height=0.08, stroke_width=0,
                      fill_color=colour, fill_opacity=1).move_to([x, 1.5, 0])
    stem = Line([x, 1.54, 0], [x, 2.04, 0], color=colour, stroke_width=4)
    return VGroup(plate, stem).set_z_index(Z_VALVE)


def leader(start, end, with_dot=True):
    line = Line(start, end, color=GREY_B, stroke_width=2)
    parts = VGroup(line)
    if with_dot:
        dot = Dot(end, radius=0.05, color=WHITE).set_stroke(BLACK, 1.5)
        parts.add(dot)
    return parts.set_z_index(Z_NOTE)


def caption(text):
    cap = Text(text, font_size=30, color=WHITE)
    if cap.width > 13.0:
        cap.scale_to_fit_width(13.0)
    cap.move_to([0, -3.3, 0])
    return cap


class Part1(Scene):
    def construct(self):
        theta = ValueTracker(60.0)

        title = Text("Inside one cylinder", font_size=40, color=WHITE).move_to([0, 3.4, 0])

        # ------------------------------------------------------ fixed parts
        left_wall = VMobject().set_points_as_corners(
            [[-4.0, -0.8, 0], [-4.0, 1.5, 0], [-3.8, 1.5, 0]])
        right_wall = VMobject().set_points_as_corners(
            [[-2.0, -0.8, 0], [-2.0, 1.5, 0], [-2.2, 1.5, 0]])
        head_mid = Line([-3.2, 1.5, 0], [-2.8, 1.5, 0])
        walls = VGroup(left_wall, right_wall, head_mid).set_stroke(GREY_B, 6)
        ports = VGroup(*[Line([x, 1.5, 0], [x, 2.1, 0]) for x in (-3.8, -3.2, -2.8, -2.2)])
        ports.set_stroke(GREY_B, 4)
        shell = VGroup(walls, ports).set_z_index(Z_WALL)

        valve_in = make_valve(-3.5, BLUE)        # LEFT  = intake
        valve_ex = make_valve(-2.5, EXHAUST)     # RIGHT = exhaust
        plug = Rectangle(width=0.16, height=0.6, stroke_width=0,
                         fill_color=WHITE, fill_opacity=1).move_to([-3.0, 1.7, 0])
        plug.set_z_index(Z_PLUG)
        fixed = VGroup(shell, valve_in, valve_ex, plug)

        # ----------------------------------------------------- moving parts
        P0, W0 = crank_pin(60.0), piston_pin(60.0)
        disc = Circle(radius=0.85, stroke_color=GREY_B, stroke_width=4,
                      fill_color=GREY_E, fill_opacity=1).move_to(C).set_z_index(Z_DISC)
        arm = Line(C, P0, color=GREEN, stroke_width=10).set_z_index(Z_ARM)
        rod = Line(P0, W0, color=GREY_A, stroke_width=10).set_z_index(Z_ROD)
        piston = Rectangle(width=1.9, height=0.6, stroke_color=WHITE, stroke_width=2,
                           fill_color=GREY_C, fill_opacity=1).move_to(W0).set_z_index(Z_PISTON)
        pin_w = Dot(W0, radius=0.08, color=WHITE).set_z_index(Z_PIN)
        pin_p = Dot(P0, radius=0.1, color=GREEN).set_z_index(Z_HUB)
        hub = Dot(C, radius=0.1, color=WHITE).set_z_index(Z_HUB)

        # every moving part is a function of theta, from its first frame
        arm.add_updater(lambda m: m.put_start_and_end_on(C, crank_pin(theta.get_value())))
        rod.add_updater(lambda m: m.put_start_and_end_on(
            crank_pin(theta.get_value()), piston_pin(theta.get_value())))
        piston.add_updater(lambda m: m.move_to(piston_pin(theta.get_value())))
        pin_w.add_updater(lambda m: m.move_to(piston_pin(theta.get_value())))
        pin_p.add_updater(lambda m: m.move_to(crank_pin(theta.get_value())))
        moving = VGroup(disc, arm, rod, piston, pin_w, pin_p, hub)

        # ============================================================ beat 1
        self.play(FadeIn(title), run_time=1.0)
        self.play(Create(fixed, lag_ratio=0.2), run_time=1.5)
        self.play(FadeIn(moving), run_time=1.5)
        self.add(fixed)      # fixed parts stay in front of the moving ones

        cap1 = caption("A car engine has several cylinders. Here is one, cut open.")
        self.play(FadeIn(cap1), run_time=0.7)
        self.wait(2.8)

        # ============================================================ beat 2
        # x of the rod where it crosses y = -0.4 (its midpoint at theta = 60)
        rod_x = P0[0] + (W0[0] - P0[0]) * ((-0.4 - P0[1]) / (W0[1] - P0[1]))
        side_specs = [
            ("cylinder", 1.15, -2.0),         # right wall
            ("piston", 0.55, -2.6),           # inside the piston
            ("connecting rod", -0.4, rod_x),  # on the rod
            ("crankshaft", -1.7, -2.15),      # right edge of the crank disc
        ]
        side_notes = []
        for word, y, x_end in side_specs:
            lab = Text(word, font_size=26, color=WHITE)
            lab.move_to([-0.4, y, 0], aligned_edge=LEFT).set_z_index(Z_NOTE)
            note = VGroup(lab, leader([-0.55, y, 0], [x_end, y, 0]))
            side_notes.append(note)
            self.play(FadeIn(note), run_time=0.5)
            self.wait(0.25)

        cap2 = caption("The piston is a sliding plug that seals the cylinder.")
        self.play(FadeOut(cap1), run_time=0.4)
        self.play(FadeIn(cap2), run_time=0.6)
        self.wait(4.0)

        # ============================================================ beat 3
        rot = Arc(radius=1.1, start_angle=45 * DEGREES, angle=-90 * DEGREES,
                  arc_center=C, color=GREEN, stroke_width=6)
        rot.add_tip(tip_length=0.25, tip_width=0.25)
        rot.set_z_index(Z_NOTE)

        self.play(*[FadeOut(n) for n in side_notes], FadeOut(cap2), run_time=0.6)
        self.play(FadeIn(rot), run_time=0.6)

        # the caption is fully on screen before the crank starts to turn
        cap3 = caption("The piston goes up and down. The crankshaft goes round.")
        self.play(FadeIn(cap3), run_time=0.5)
        # 60 -> 780 degrees: exactly two clockwise turns at a steady rate
        self.play(theta.animate.set_value(780.0), run_time=7.0, rate_func=linear)
        self.wait(1.2)

        # ============================================================ beat 4
        cap4 = caption("Valves let gas in and out. A spark plug lights the fuel.")
        self.play(FadeOut(cap3), run_time=0.4)
        self.play(FadeIn(cap4), run_time=0.6)

        lab_in = Text("intake valve", font_size=26, color=BLUE).move_to([-5.6, 2.3, 0])
        lead_in = leader([max(-4.6, lab_in.get_right()[0] + 0.15), 2.3, 0], [-3.5, 1.9, 0])

        lab_sp = Text("spark plug", font_size=26, color=YELLOW).move_to([-3.0, 2.8, 0])
        gap = title.get_bottom()[1] - lab_sp.get_top()[1]
        if gap < 0.2:                      # keep clear of the title
            lab_sp.shift(DOWN * (0.2 - gap))
        lead_sp = leader([-3.0, min(2.55, lab_sp.get_bottom()[1] - 0.1), 0],
                         [-3.0, 2.05, 0], with_dot=False)

        lab_ex = Text("exhaust valve", font_size=26, color=EXHAUST).move_to([-0.5, 2.3, 0])
        lead_ex = leader([min(-1.55, lab_ex.get_left()[0] - 0.15), 2.3, 0], [-2.5, 1.9, 0])

        for lab in (lab_in, lab_sp, lab_ex):
            lab.set_z_index(Z_NOTE)
        note_in = VGroup(lab_in, lead_in)
        note_sp = VGroup(lab_sp, lead_sp)
        note_ex = VGroup(lab_ex, lead_ex)

        def valve_pulse(valve, colour):
            # swell about the valve's seat, so the valve never looks open
            seat = valve[0].get_center()
            bright = interpolate_color(ManimColor(colour), WHITE, 0.6)
            return valve.animate(run_time=1.0, rate_func=there_and_back).scale(
                1.5, about_point=seat).set_color(bright)

        self.play(FadeIn(note_in, run_time=0.5), valve_pulse(valve_in, BLUE))
        self.wait(0.3)
        self.play(FadeIn(note_sp, run_time=0.5),
                  Indicate(plug, scale_factor=1.4, color=YELLOW, run_time=1.0))
        self.wait(0.3)
        self.play(FadeIn(note_ex, run_time=0.5), valve_pulse(valve_ex, EXHAUST))
        self.wait(3.5)

        # ============================================================ beat 5
        # range the piston's top face travels: y = -0.1 (bottom) to 1.3 (top)
        y_low = piston_pin(180.0)[1] + 0.3
        y_high = piston_pin(0.0)[1] + 0.3
        stroke_arrow = DoubleArrow([-4.5, y_low, 0], [-4.5, y_high, 0], buff=0,
                                   color=WHITE, stroke_width=4, tip_length=0.2)
        stroke_arrow.set_z_index(Z_NOTE)
        cap5 = caption("One trip up or down is a stroke. A full cycle has four.")

        self.play(FadeOut(note_in), FadeOut(note_sp), FadeOut(note_ex), FadeOut(cap4),
                  run_time=0.5)
        self.play(FadeIn(stroke_arrow), FadeIn(cap5), run_time=0.7)
        self.wait(0.5)
        self.play(theta.animate.set_value(900.0), run_time=1.5)    # down to the bottom
        self.wait(0.4)
        self.play(theta.animate.set_value(1080.0), run_time=1.5)   # back up to the top
        self.wait(2.5)
