from manim import *

# ---- colours from the style guide
MOON_LIT = "#F4EFC9"
MOON_DARK = "#3B3B3B"
MOON_PLAIN = "#9A9A9A"
SHADOW_GREY = "#666666"

# ---- positions from the style guide (top-down diagram, not to scale)
E = np.array([-2.0, 0.2, 0.0])          # Earth's centre
EARTH_R = 0.5
ORBIT_R = 1.9
MOON_R = 0.4
THETA = 225 * DEGREES                    # crescent position on the orbit
INSET_C = np.array([4.6, 0.3, 0.0])      # 'Seen from Earth' phase disc
TITLE_Y = 3.4
CAPTION_Y = -3.3
ARROW_YS = (2.0, 1.1, 0.2, -0.7, -1.6)
SHADOW_END_X = 1.8                       # stops well short of the inset (left edge 3.5)


def phase_disc(radius, phi_deg, center):
    """The Moon's face seen from Earth (northern hemisphere).

    phi = 0 is new Moon, 180 is full Moon.  Lit limb: (s r sqrt(1-t^2), r t);
    terminator: (s r cos(phi) sqrt(1-t^2), r t); s = +1 while waxing.
    """
    phi = phi_deg % 360
    dark = Circle(radius=radius, stroke_width=0, fill_color=MOON_DARK, fill_opacity=1)
    parts = VGroup(dark)
    if phi > 1e-6:
        s = 1.0 if phi <= 180 else -1.0
        c = np.cos(np.radians(phi))
        ts = np.sin(np.linspace(-PI / 2, PI / 2, 40))      # t from -1 to 1
        limb = [
            np.array([s * radius * np.sqrt(max(0.0, 1 - t * t)), radius * t, 0.0])
            for t in ts
        ]
        term = [
            np.array([s * radius * c * np.sqrt(max(0.0, 1 - t * t)), radius * t, 0.0])
            for t in ts[::-1]
        ]
        lit = Polygon(*limb, *term[1:-1], stroke_width=0,
                      fill_color=MOON_LIT, fill_opacity=1)
        parts.add(lit)
    outline = Circle(radius=radius, stroke_color=GREY_B, stroke_width=2, fill_opacity=0)
    parts.add(outline)
    parts.shift(center)
    return parts


def shadow_band(x_right):
    """Earth's shadow: 1.0 tall, left edge fixed at Earth's centre line."""
    band = Polygon(
        [E[0], E[1] - 0.5, 0], [x_right, E[1] - 0.5, 0],
        [x_right, E[1] + 0.5, 0], [E[0], E[1] + 0.5, 0],
        stroke_width=0, fill_color=SHADOW_GREY, fill_opacity=0.7,
    )
    band.set_z_index(1)
    return band


def make_caption(words):
    cap = Text(words, font_size=30, color=WHITE)
    if cap.width > 12:
        cap.scale_to_fit_width(12)
    cap.move_to([0, CAPTION_Y, 0])
    return cap


class Part1(Scene):
    def swap_caption(self, old, new):
        self.play(FadeOut(old), run_time=0.4)
        self.play(FadeIn(new), run_time=0.6)

    def construct(self):
        # ------------------------------------------------------------ objects
        title = Text("Is it Earth's shadow?", font_size=40).move_to([0, TITLE_Y, 0])

        cap1 = make_caption("A crescent Moon. What hides the rest of it?")
        cap2 = make_caption("Now look down on Earth and the Moon's orbit from above.")
        cap3 = make_caption("Earth's shadow always points straight away from the Sun.")
        cap4 = make_caption("But a crescent Moon always sits near the Sun in our sky.")
        cap5 = make_caption("Nowhere near the shadow. So what makes the crescent?")

        # crescent: phase angle 45 degrees, lit fraction (1 - cos 45)/2 = 0.146
        crescent = phase_disc(1.3, 45, np.array([0.0, 0.2, 0.0]))
        seen_label = Text("Seen from Earth", font_size=26).move_to([4.6, 1.9, 0])

        # sunlight from the left
        arrows = VGroup(*[
            Arrow([-6.8, y, 0], [-5.4, y, 0], buff=0, color=YELLOW, stroke_width=4)
            for y in ARROW_YS
        ])
        sun_label = Text("sunlight", font_size=26, color=YELLOW).move_to([-6.1, 2.6, 0])
        left_limit = -config.frame_width / 2 + 0.3
        if sun_label.get_left()[0] < left_limit:
            sun_label.shift(RIGHT * (left_limit - sun_label.get_left()[0]))

        # Earth and the Moon's orbit
        earth = Circle(radius=EARTH_R, stroke_width=0, fill_color=BLUE, fill_opacity=1)
        earth.move_to(E).set_z_index(3)
        earth_label = Text("Earth", font_size=26, color=BLUE).move_to([-2.0, 1.0, 0])
        orbit = DashedVMobject(
            Circle(radius=ORBIT_R, color=GREY, stroke_width=2).move_to(E),
            num_dashes=48,
        )
        orbit.set_stroke(GREY, width=2)
        orbit.set_z_index(0)

        # Earth's shadow, pointing away from the Sun (to the right).  The band
        # stops at x = 1.8, far from the inset, and its label sits just below it.
        shadow = shadow_band(E[0] + 0.01)
        shadow_label = Text("Earth's shadow", font_size=26, color=WHITE)
        shadow_label.move_to([1.4, -0.75, 0]).set_z_index(4)
        # keep the label clear of the orbit's dashes (orbit is at x = -0.28 there)
        if shadow_label.get_left()[0] < 0.0:
            shadow_label.shift(RIGHT * (0.0 - shadow_label.get_left()[0]))

        # plain grey Moon at theta = 225 degrees: (-3.34, -1.14)
        u = np.array([np.cos(THETA), np.sin(THETA), 0.0])
        moon_c = E + ORBIT_R * u
        moon = Circle(radius=MOON_R, stroke_color=GREY_B, stroke_width=2,
                      fill_color=MOON_PLAIN, fill_opacity=1)
        moon.move_to(moon_c).set_z_index(3)

        # sight lines from Earth's rim: to the Sun (180 deg) and to the Moon
        # (225 deg).  Same weight and long dashes, so they read as a pair.
        sun_line = DashedLine(E + EARTH_R * LEFT, [-5.0, 0.2, 0], dash_length=0.18,
                              dashed_ratio=0.7, color=YELLOW, stroke_width=4)
        moon_line = DashedLine(E + EARTH_R * u, E + (ORBIT_R - MOON_R) * u,
                               dash_length=0.18, dashed_ratio=0.7,
                               color=TEAL, stroke_width=4)
        angle_arc = Arc(radius=1.0, start_angle=PI, angle=THETA - PI, arc_center=E,
                        color=WHITE, stroke_width=3)
        VGroup(sun_line, moon_line, angle_arc).set_z_index(2)

        # ------------------------------------------------- beat 1: the puzzle
        self.play(FadeIn(title), run_time=1.0)
        self.play(FadeIn(crescent), run_time=1.0)
        self.play(FadeIn(cap1), run_time=0.8)
        self.wait(4.2)

        # ------------------------------------- beat 2: the view from above
        self.play(
            crescent.animate.scale(1.1 / 1.3).move_to(INSET_C),
            FadeOut(cap1),
            run_time=1.3,
        )
        self.play(FadeIn(seen_label), FadeIn(cap2), run_time=0.7)
        self.play(
            LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.15),
            FadeIn(sun_label),
            run_time=1.2,
        )
        self.play(GrowFromCenter(earth), FadeIn(earth_label), run_time=0.8)
        self.play(Create(orbit), run_time=1.6)
        self.wait(3.0)

        # ------------------------------------------- beat 3: Earth's shadow
        self.swap_caption(cap2, cap3)
        self.add(shadow)
        self.play(Transform(shadow, shadow_band(SHADOW_END_X)), run_time=2.0)
        self.play(FadeIn(shadow_label), run_time=0.6)
        self.play(
            *[
                a.animate(rate_func=there_and_back)
                .set_stroke(width=8, family=False)
                .set_color(YELLOW_A)
                for a in arrows
            ],
            run_time=1.0,
        )
        self.wait(2.4)

        # ---------------------------------- beat 4: where the crescent sits
        self.swap_caption(cap3, cap4)
        self.play(FadeIn(moon), run_time=0.8)
        self.play(Create(sun_line), run_time=0.8)
        self.play(Create(moon_line), run_time=0.8)
        self.play(Create(angle_arc), run_time=0.6)
        self.wait(0.6)
        self.play(
            crescent.animate(rate_func=there_and_back).scale(1.12),
            moon.animate(rate_func=there_and_back).scale(1.3),
            run_time=1.0,
        )
        self.wait(2.1)

        # ------------------------------------ beat 5: nowhere near the shadow
        self.play(
            shadow.animate(rate_func=there_and_back).set_fill("#A6A6A6", opacity=0.95),
            run_time=0.9,
        )
        self.play(moon.animate(rate_func=there_and_back).scale(1.3), run_time=0.9)
        self.swap_caption(cap4, cap5)
        self.wait(2.5)
        self.play(
            FadeOut(shadow, shadow_label, sun_line, moon_line, angle_arc),
            run_time=1.5,
        )
        self.wait(2.2)
