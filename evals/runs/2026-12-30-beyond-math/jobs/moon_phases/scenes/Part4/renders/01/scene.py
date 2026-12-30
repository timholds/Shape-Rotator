from manim import *

# ---------------------------------------------------------------- colours
MOON_LIT = ManimColor("#F4EFC9")
MOON_DARK = ManimColor("#3B3B3B")
SHADOW_GREY = ManimColor("#666666")
ECLIPSE_RED = ManimColor("#B5533C")

# ---------------------------------------------------------------- geometry
E = np.array([-4.0, 0.2, 0.0])          # Earth's centre (side view)
EARTH_R = 0.3
MOON_R = 0.2
TILT = 5 * DEGREES                      # tilt of the Moon's orbit
MOON_DX = 9.0                           # the Moon is 9 units to the right of Earth
LINE_DX = 9.6                           # the dashed orbit line ends at x = 5.6
MOON_DIST = MOON_DX / np.cos(TILT)      # Earth-to-Moon distance along the tilted line
LINE_LEN = LINE_DX / np.cos(TILT)

SHADOW_X0, SHADOW_X1 = -4.0, 6.6        # the shadow band runs from Earth to x = 6.6
SHADOW_START = -3.95                    # first sliver, hidden behind Earth


def shadow_top(x):
    """Upper edge of the tapering band: 0.5 at Earth, 0.4 at x = 6.6."""
    return 0.5 + (0.4 - 0.5) * (x - SHADOW_X0) / (SHADOW_X1 - SHADOW_X0)


def shadow_bottom(x):
    """Lower edge of the tapering band: -0.1 at Earth, 0.0 at x = 6.6."""
    return -0.1 + (0.0 + 0.1) * (x - SHADOW_X0) / (SHADOW_X1 - SHADOW_X0)


def shadow_corners(x_right):
    return [
        [SHADOW_X0, shadow_top(SHADOW_X0), 0.0],
        [x_right, shadow_top(x_right), 0.0],
        [x_right, shadow_bottom(x_right), 0.0],
        [SHADOW_X0, shadow_bottom(SHADOW_X0), 0.0],
    ]


def on_orbit(dist, angle):
    """Point at distance dist from Earth, angle above the shadow's axis."""
    return E + dist * np.array([np.cos(angle), np.sin(angle), 0.0])


def shaded_moon(centre, r=MOON_R):
    """Left half lit (it faces the sunlight), right half dark, GREY_B outline."""
    base = Circle(radius=r, stroke_width=0, fill_color=MOON_DARK, fill_opacity=1)
    lit = Arc(radius=r, start_angle=PI / 2, angle=PI,
              stroke_width=0, fill_color=MOON_LIT, fill_opacity=1)
    rim = Circle(radius=r, color=GREY_B, stroke_width=2)
    moon = VGroup(base, lit, rim)
    moon.move_to(centre)
    return moon


def faint_moon(centre, r=MOON_R, opacity=0.35):
    """The same shaded Moon as a faint copy; halves side by side so they do not blend."""
    dark = Arc(radius=r, start_angle=-PI / 2, angle=PI,
               stroke_width=0, fill_color=MOON_DARK, fill_opacity=opacity)
    lit = Arc(radius=r, start_angle=PI / 2, angle=PI,
              stroke_width=0, fill_color=MOON_LIT, fill_opacity=opacity)
    rim = Circle(radius=r, color=GREY_B, stroke_width=2)
    rim.set_stroke(opacity=opacity)
    outline_box = Circle(radius=r, stroke_width=0, fill_opacity=0)
    moon = VGroup(outline_box, dark, lit, rim)
    moon.move_to(centre)
    return moon


def caption(words):
    cap = Text(words, font_size=30)
    if cap.width > 12:
        cap.scale_to_fit_width(12)
    cap.move_to([0, -3.3, 0])
    return cap


class Part4(Scene):
    def construct(self):
        # ------------------------------------------------------------ beat 1
        title = Text("What about Earth's shadow?", font_size=40).move_to([0, 3.4, 0])
        self.play(FadeIn(title), run_time=0.8)

        arrows = VGroup(*[
            Arrow([-6.8, y, 0], [-5.4, y, 0], buff=0, stroke_width=4, color=YELLOW)
            for y in (1.0, 0.2, -0.6)
        ])
        self.play(
            LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.2),
            run_time=1.0,
        )

        earth = Circle(radius=EARTH_R, stroke_width=0, fill_color=BLUE, fill_opacity=1)
        earth.move_to(E)
        earth.set_z_index(2)
        earth_label = Text("Earth", font_size=26, color=BLUE).move_to([-4.0, -0.5, 0])
        self.play(FadeIn(earth), FadeIn(earth_label), run_time=0.8)

        # Earth's shadow grows to the right, away from the Sun, from behind Earth
        shadow = Polygon(
            *shadow_corners(SHADOW_START),
            stroke_width=0, fill_color=SHADOW_GREY, fill_opacity=0.7,
        )
        shadow.set_z_index(0)
        self.add(shadow)

        def grow_shadow(mob, alpha):
            corners = shadow_corners(interpolate(SHADOW_START, SHADOW_X1, alpha))
            mob.set_points_as_corners(corners + [corners[0]])

        self.play(UpdateFromAlphaFunc(shadow, grow_shadow), run_time=2.0)

        shadow_label = Text("Earth's shadow", font_size=26).move_to([-1.5, -0.55, 0])
        cap1 = caption("From the side: Earth's shadow stretches away from the Sun.")
        self.play(FadeIn(shadow_label), FadeIn(cap1), run_time=0.8)
        self.wait(3.6)

        # ------------------------------------------------------------ beat 2
        orbit_up = DashedLine(
            E, on_orbit(LINE_LEN, TILT),
            dash_length=0.12, color=GREY, stroke_width=2,
        )
        orbit_up.set_z_index(1)
        self.play(Create(orbit_up), FadeOut(cap1), run_time=1.5)

        moon = shaded_moon(on_orbit(MOON_DIST, TILT))      # (5.0, 0.99)
        moon.set_z_index(3)
        self.play(FadeIn(moon), run_time=0.7)

        full_label = Text("full Moon", font_size=26).move_to([5.0, 1.6, 0])
        tilt_label = Text("orbit tilted about 5°", font_size=26).move_to([2.0, 1.3, 0])
        self.play(FadeIn(full_label), FadeIn(tilt_label), run_time=0.8)

        cap2 = caption("But the Moon's orbit is tilted by about 5°.")
        self.play(FadeIn(cap2), run_time=0.7)
        self.wait(4.0)

        # ------------------------------------------------------------ beat 3
        orbit_down = DashedLine(
            E, on_orbit(LINE_LEN, -TILT),
            dash_length=0.12, color=GREY, stroke_width=2,
        )
        orbit_down.set_stroke(opacity=0.35)
        orbit_down.set_z_index(1)
        moon_low = faint_moon(on_orbit(MOON_DIST, -TILT))  # (5.0, -0.59)
        moon_low.set_z_index(3)
        self.play(FadeIn(orbit_down), FadeIn(moon_low), FadeOut(cap2), run_time=1.2)

        self.play(moon.animate(rate_func=there_and_back).scale(1.5), run_time=1.0)
        self.play(moon_low.animate(rate_func=there_and_back).scale(1.5), run_time=1.0)

        cap3 = caption("So most full Moons pass above or below the shadow.")
        self.play(FadeIn(cap3), run_time=0.7)
        self.wait(4.0)

        # ------------------------------------------------------------ beat 4
        self.play(
            FadeOut(orbit_down), FadeOut(moon_low),
            FadeOut(tilt_label), FadeOut(full_label), FadeOut(cap3),
            run_time=1.0,
        )

        # The line and its Moon swing down 5 degrees about Earth's centre.
        # The Moon stays upright (its lit half faces the Sun) and turns
        # coppery red as it sinks into the shadow band.
        moon_base, moon_lit, moon_rim = moon
        state = {"angle": TILT}

        def swing(group, alpha):
            angle = interpolate(TILT, 0.0, alpha)
            orbit_up.rotate(angle - state["angle"], about_point=E)
            state["angle"] = angle
            centre = on_orbit(MOON_DIST, angle)
            moon.move_to(centre)
            # fraction of the Moon's height that is below the band's top edge
            inside = (shadow_top(centre[0]) - (centre[1] - MOON_R)) / (2 * MOON_R)
            f = float(np.clip(inside, 0.0, 1.0))
            moon_base.set_fill(interpolate_color(MOON_DARK, ECLIPSE_RED, f), opacity=1)
            moon_lit.set_fill(interpolate_color(MOON_LIT, ECLIPSE_RED, f), opacity=1)

        self.play(UpdateFromAlphaFunc(VGroup(orbit_up, moon), swing), run_time=3.0)

        eclipse_label = Text("lunar eclipse", font_size=26).move_to([5.0, 0.95, 0])
        self.play(FadeIn(eclipse_label), run_time=0.7)

        cap4 = caption("Now and then one passes straight through: a lunar eclipse.")
        self.play(FadeIn(cap4), run_time=0.7)
        self.wait(4.5)

        # ------------------------------------------------------------ beat 5
        self.play(FadeOut(cap4), run_time=0.6)

        sum1 = Text(
            "Phases: our changing view of the Moon's sunlit half.", font_size=30
        ).move_to([0, -2.5, 0])
        sum2 = Text(
            "Earth's shadow: only during a lunar eclipse.", font_size=30
        ).move_to([0, -3.2, 0])
        self.play(FadeIn(sum1), run_time=0.8)
        self.wait(1.2)
        self.play(FadeIn(sum2), run_time=0.8)
        self.wait(0.8)

        box = SurroundingRectangle(
            VGroup(sum1, sum2), color=YELLOW, stroke_width=2, buff=0.2
        )
        self.play(Create(box), run_time=1.0)
        self.wait(5.0)
