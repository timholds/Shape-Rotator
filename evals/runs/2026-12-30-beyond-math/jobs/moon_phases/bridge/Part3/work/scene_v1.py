from manim import *
import numpy as np

# ---------------------------------------------------------------- style guide
MOON_LIT = "#F4EFC9"
MOON_DARK = "#3B3B3B"

TITLE_Y = 3.4
CAPTION_Y = -3.3

E = np.array([-2.0, 0.2, 0.0])          # Earth's centre
EARTH_R = 0.5
ORBIT_R = 1.9
MOON_R = 0.4
ARC_R = 0.52

INSET_C = np.array([4.6, 0.3, 0.0])     # 'Seen from Earth' phase disc
INSET_R = 1.1
INSET_LABEL_POS = np.array([4.6, 1.9, 0.0])
PHASE_NAME_POS = np.array([4.6, -1.3, 0.0])

START_THETA = 225.0                      # degrees, waxing crescent


# -------------------------------------------------------------------- helpers
def ease(t):
    """Gentle ease in and out (smoothstep), clamped to the unit interval."""
    t = min(max(t, 0.0), 1.0)
    return 3 * t * t - 2 * t * t * t


def moon_centre(theta_deg):
    """Moon's centre for orbit angle theta, counterclockwise from +x at Earth."""
    a = np.deg2rad(theta_deg)
    return E + ORBIT_R * np.array([np.cos(a), np.sin(a), 0.0])


def shaded_moon(radius):
    """Top-down Moon: left half (facing the sunlight) lit, right half dark."""
    dark = Circle(radius=radius, stroke_width=0,
                  fill_color=MOON_DARK, fill_opacity=1)
    angles = np.linspace(PI / 2, 3 * PI / 2, 31)
    lit = Polygon(
        *[np.array([radius * np.cos(a), radius * np.sin(a), 0.0]) for a in angles],
        stroke_width=0, fill_color=MOON_LIT, fill_opacity=1,
    )
    rim = Circle(radius=radius, stroke_color=GREY_B, stroke_width=2,
                 fill_opacity=0)
    return VGroup(dark, lit, rim)


def orange_span(theta_deg):
    """(start angle, length), in degrees, of the sunlit part that faces Earth."""
    th = theta_deg % 360.0
    if th >= 180.0:
        return 90.0, th - 180.0          # runs from 90 deg to theta - 90 deg
    return th + 90.0, 180.0 - th         # runs from theta + 90 deg to 270 deg


def lit_region(phi_deg, r, centre):
    """Lit part of the phase disc for phase angle phi (0 = new, 180 = full)."""
    phi = phi_deg % 360.0
    hidden = phi < 0.3 or phi > 359.7    # new Moon: nothing lit
    if hidden:
        phi = 0.3 if phi < 180.0 else 359.7
    s = 1.0 if phi <= 180.0 else -1.0    # waxing: lit on the right
    c = np.cos(np.deg2rad(phi))
    us = np.linspace(-PI / 2, PI / 2, 41)    # t = sin(u) runs from -1 to 1
    limb = [centre + np.array([s * r * np.cos(u), r * np.sin(u), 0.0])
            for u in us]
    terminator = [centre + np.array([s * r * c * np.cos(u), r * np.sin(u), 0.0])
                  for u in us[-2:0:-1]]
    return Polygon(
        *limb, *terminator,
        stroke_width=0, fill_color=MOON_LIT,
        fill_opacity=0.0 if hidden else 1.0,
    )


def caption(text):
    cap = Text(text, font_size=30, color=WHITE)
    if cap.width > 12:
        cap.scale_to_fit_width(12)
    cap.move_to([0, CAPTION_Y, 0])
    return cap


def phase_name(text):
    return Text(text, font_size=26, color=WHITE).move_to(PHASE_NAME_POS)


# ---------------------------------------------------------------------- scene
class Part3(Scene):
    def construct(self):
        theta = ValueTracker(START_THETA)

        # ---- top-down diagram, exactly as scene 2 left it (no sight line)
        orbit = DashedVMobject(
            Circle(radius=ORBIT_R, color=GREY, stroke_width=2).move_to(E),
            num_dashes=40,
        )
        orbit.set_stroke(color=GREY, width=2)

        arrows = VGroup(*[
            Arrow(start=[-6.8, y, 0], end=[-5.4, y, 0], buff=0,
                  color=YELLOW, stroke_width=4)
            for y in (2.0, 1.1, 0.2, -0.7, -1.6)
        ])
        sun_label = Text("sunlight", font_size=26, color=YELLOW)
        sun_label.move_to([-6.1, 2.6, 0])

        earth = Circle(radius=EARTH_R, stroke_width=0,
                       fill_color=BLUE, fill_opacity=1).move_to(E)
        earth_label = Text("Earth", font_size=26, color=BLUE)
        earth_label.move_to([-2.0, 1.0, 0])

        moon = shaded_moon(MOON_R).move_to(moon_centre(START_THETA))
        moon.add_updater(lambda m: m.move_to(moon_centre(theta.get_value())))

        def make_teal_arc():
            th = theta.get_value()
            return Arc(
                radius=ARC_R, start_angle=np.deg2rad(th + 90.0), angle=PI,
                arc_center=moon_centre(th), color=TEAL, stroke_width=6,
            )

        def make_orange_arc():
            th = theta.get_value()
            start, length = orange_span(th)
            arc = Arc(
                radius=ARC_R, start_angle=np.deg2rad(start),
                angle=np.deg2rad(max(length, 0.5)),
                arc_center=moon_centre(th), color=ORANGE, stroke_width=8,
            )
            if length < 0.5:             # new Moon: no sunlit part faces us
                arc.set_stroke(opacity=0)
            return arc

        teal_arc = always_redraw(make_teal_arc)
        orange_arc = always_redraw(make_orange_arc)

        # ---- inset: the Moon's face as seen from Earth
        inset_dark = Circle(radius=INSET_R, stroke_width=0,
                            fill_color=MOON_DARK, fill_opacity=1).move_to(INSET_C)
        inset_lit = always_redraw(
            lambda: lit_region(theta.get_value() - 180.0, INSET_R, INSET_C)
        )
        inset_rim = Circle(radius=INSET_R, stroke_color=GREY_B, stroke_width=2,
                           fill_opacity=0).move_to(INSET_C)
        inset_label = Text("Seen from Earth", font_size=26, color=WHITE)
        inset_label.move_to(INSET_LABEL_POS)

        self.add(orbit, arrows, sun_label, earth, earth_label,
                 moon, teal_arc, orange_arc,
                 inset_dark, inset_lit, inset_rim, inset_label)

        # ---- beat 1: title, phase name, caption; nothing moves yet
        title = Text("One trip round Earth, one cycle of phases",
                     font_size=40, color=WHITE)
        if title.width > 12.5:
            title.scale_to_fit_width(12.5)
        title.move_to([0, TITLE_Y, 0])

        name = phase_name("Waxing crescent")
        cap = caption("Now follow the Moon once round the Earth.")

        self.play(FadeIn(title), run_time=0.8)
        self.play(FadeIn(name), run_time=0.6)
        self.play(FadeIn(cap), run_time=0.6)
        self.wait(3.6)

        # ---- beat 2: 225 -> 270 degrees, first quarter
        self.play(FadeOut(cap), run_time=0.5)
        self.play(theta.animate(run_time=2.5, rate_func=ease).set_value(270.0))
        self.play(FadeOut(name), run_time=0.3)
        name = phase_name("First quarter")
        cap = caption("We see half of the sunlit half.")
        self.play(FadeIn(name), FadeIn(cap), run_time=0.6)
        self.wait(3.8)

        # ---- beats 3 to 5: a quarter of the orbit each
        legs = [
            (360.0, "Waxing gibbous", "Full Moon",
             "The whole sunlit half faces us.", 3.4),
            (450.0, "Waning gibbous", "Last quarter",
             "Half again, now lit on the other side.", 3.6),
            (540.0, "Waning crescent", "New Moon",
             "The sunlit half faces away from us.", 3.5),
        ]
        for target, moving, arrival, cap_text, hold in legs:
            self.play(FadeOut(cap), FadeOut(name), run_time=0.5)
            name = phase_name(moving)
            self.play(
                theta.animate(run_time=4.0, rate_func=ease).set_value(target),
                FadeIn(name, run_time=0.6),
            )
            self.play(FadeOut(name), run_time=0.3)
            name = phase_name(arrival)
            cap = caption(cap_text)
            self.play(FadeIn(name), FadeIn(cap), run_time=0.6)
            self.wait(hold)

        # ---- beat 6: 180 -> 225 degrees, back where it started
        self.play(FadeOut(cap), FadeOut(name), run_time=0.5)
        name = phase_name("Waxing crescent")
        self.play(
            theta.animate(run_time=2.5, rate_func=ease).set_value(585.0),
            FadeIn(name, run_time=0.6),
        )
        # one complete trip: the orbit brightens once
        self.play(
            orbit.animate(rate_func=there_and_back, run_time=1.0)
            .set_stroke(color=WHITE, width=5)
        )
        cap = caption("The whole cycle takes about 29.5 days.")
        self.play(FadeIn(cap), run_time=0.6)
        self.wait(3.6)
