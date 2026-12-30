from manim import *
import numpy as np

# ---------------------------------------------------------------- style guide
MOON_LIT = "#F4EFC9"
MOON_DARK = "#3B3B3B"
MOON_PLAIN = "#9A9A9A"

TITLE_Y = 3.4
CAPTION_Y = -3.3

E = np.array([-2.0, 0.2, 0.0])   # Earth's centre
EARTH_R = 0.5
ORBIT_R = 1.9
MOON_R = 0.4
ARC_R = 0.52
THETA = 225 * DEGREES            # orbit angle of the Moon in this scene

INSET_C = np.array([4.6, 0.3, 0.0])
INSET_R = 1.1
PHI_DEG = 225.0 - 180.0          # phase angle = theta - 180 deg = 45 deg


def unit(angle):
    return np.array([np.cos(angle), np.sin(angle), 0.0])


def caption(words):
    cap = Text(words, font_size=30)
    if cap.width > 12:
        cap.scale_to_fit_width(12)
    cap.move_to([0, CAPTION_Y, 0])
    return cap


def polygon_area(pts):
    x = np.array([p[0] for p in pts])
    y = np.array([p[1] for p in pts])
    return 0.5 * abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))


def phase_disc(r, phi_deg, centre):
    """The Moon's face as seen from Earth (northern hemisphere).

    Returns (whole disc, lit region); the lit region is None at new Moon.
    """
    phi_deg = phi_deg % 360
    phi = phi_deg * DEGREES
    dark = Circle(radius=r, color=GREY_B, stroke_width=2)
    dark.set_fill(MOON_DARK, opacity=1)
    parts = VGroup(dark)
    lit = None
    if phi_deg > 1e-6:
        s = 1.0 if phi_deg <= 180 else -1.0
        # t = sin(a), so sqrt(1 - t^2) = cos(a); a runs from -90 deg to 90 deg
        a = np.linspace(-PI / 2, PI / 2, 40)
        limb = [np.array([s * r * np.cos(x), r * np.sin(x), 0.0]) for x in a]
        term = [
            np.array([s * r * np.cos(phi) * np.cos(x), r * np.sin(x), 0.0])
            for x in a[::-1]
        ]
        pts = limb + term[1:-1]
        # lit fraction of the disc must be (1 - cos phi) / 2
        frac = polygon_area(pts) / (PI * r * r)
        assert abs(frac - (1 - np.cos(phi)) / 2) < 0.005
        lit = Polygon(*pts, stroke_width=0)
        lit.set_fill(MOON_LIT, opacity=1)
        parts.add(lit)
    rim = Circle(radius=r, color=GREY_B, stroke_width=2)
    parts.add(rim)
    parts.move_to(centre)
    return parts, lit


def shaded_moon(centre, r=MOON_R):
    """Top-down Moon: left half (facing the sunlight) lit, right half dark."""
    dark = Circle(radius=r, color=GREY_B, stroke_width=0)
    dark.set_fill(MOON_DARK, opacity=1)
    dark.move_to(centre)
    a = np.linspace(PI / 2, 3 * PI / 2, 41)
    lit = Polygon(*[centre + r * unit(x) for x in a], stroke_width=0)
    lit.set_fill(MOON_LIT, opacity=1)
    rim = Circle(radius=r, color=GREY_B, stroke_width=2).move_to(centre)
    return VGroup(dark, lit, rim)


class Part2(Scene):
    def construct(self):
        mc = E + ORBIT_R * unit(THETA)   # Moon's centre: (-3.34, -1.14)
        u = unit(THETA)                  # direction from Earth to the Moon

        # ------------------------------------------------------------------
        # The picture exactly as scene 1 left it (no animation)
        # ------------------------------------------------------------------
        sun_arrows = VGroup(*[
            Arrow(
                np.array([-6.8, y, 0.0]), np.array([-5.4, y, 0.0]),
                buff=0, color=YELLOW, stroke_width=4,
            )
            for y in (2.0, 1.1, 0.2, -0.7, -1.6)
        ])
        sun_label = Text("sunlight", font_size=26, color=YELLOW)
        sun_label.move_to([-6.1, 2.6, 0])

        orbit = DashedVMobject(
            Circle(radius=ORBIT_R, color=GREY, stroke_width=2).move_to(E),
            num_dashes=48,
        )
        earth = Circle(radius=EARTH_R, color=BLUE, stroke_width=0)
        earth.set_fill(BLUE, opacity=1)
        earth.move_to(E)
        earth_label = Text("Earth", font_size=26, color=BLUE)
        earth_label.move_to([-2.0, 1.0, 0])

        plain_moon = Circle(radius=MOON_R, color=GREY_B, stroke_width=2)
        plain_moon.set_fill(MOON_PLAIN, opacity=1)
        plain_moon.move_to(mc)

        inset, inset_lit = phase_disc(INSET_R, PHI_DEG, INSET_C)
        inset_label = Text("Seen from Earth", font_size=26)
        inset_label.move_to([4.6, 1.9, 0])

        self.add(
            sun_arrows, sun_label, orbit, earth, earth_label,
            plain_moon, inset, inset_label,
        )

        # ------------------------------------------------------------------
        # Beat 1: sunlight reaches the Moon, which is half lit
        # ------------------------------------------------------------------
        title = Text("The Moon is always half lit", font_size=40)
        title.move_to([0, TITLE_Y, 0])
        self.wait(0.3)
        self.play(FadeIn(title), run_time=1.0)

        thin_arrows = VGroup(*[
            Arrow(
                np.array([-5.3, mc[1] + dy, 0.0]),
                # the Moon's left rim at this height
                np.array([mc[0] - np.sqrt(MOON_R ** 2 - dy ** 2), mc[1] + dy, 0.0]),
                buff=0, color=YELLOW, stroke_width=3, tip_length=0.16,
            )
            for dy in (0.2, 0.0, -0.2)
        ])
        self.play(*[GrowArrow(a) for a in thin_arrows], run_time=1.2)

        moon = shaded_moon(mc)
        self.play(FadeIn(moon), run_time=0.8)
        self.remove(plain_moon)
        self.wait(0.5)
        self.play(FadeOut(thin_arrows), run_time=0.7)

        cap1 = caption("The Sun always lights the half of the Moon that faces it.")
        self.play(FadeIn(cap1), run_time=0.8)
        self.wait(4.5)

        # ------------------------------------------------------------------
        # Beat 2: the half that faces Earth
        # ------------------------------------------------------------------
        sight = DashedLine(
            E + EARTH_R * u, E + (ORBIT_R - ARC_R) * u,
            color=TEAL, stroke_width=3, dash_length=0.1,
        )
        # half of the rim nearest Earth: Moon-centred theta+90 .. theta+270,
        # i.e. -45 deg .. 135 deg
        teal_arc = Arc(
            radius=ARC_R, start_angle=THETA + 90 * DEGREES, angle=180 * DEGREES,
            arc_center=mc, color=TEAL, stroke_width=6,
        )
        cap2 = caption("From Earth, we see only the half that faces us.")

        self.play(FadeOut(cap1), run_time=0.4)
        self.play(Create(sight), FadeIn(cap2), run_time=1.0)
        self.play(Create(teal_arc), run_time=1.3)
        self.wait(5.0)

        # ------------------------------------------------------------------
        # Beat 3: the overlap of the two halves
        # ------------------------------------------------------------------
        # lit half is 90 .. 270 deg; overlap with the TEAL arc: 90 .. theta-90
        orange_arc = Arc(
            radius=ARC_R, start_angle=90 * DEGREES, angle=THETA - 180 * DEGREES,
            arc_center=mc, color=ORANGE, stroke_width=8,
        )
        cap3 = caption("Only a sliver of the sunlit half faces us: a crescent.")

        self.play(FadeOut(cap2), run_time=0.4)
        self.play(Create(orange_arc), FadeIn(cap3), run_time=1.0)

        arc_big = orange_arc.copy().scale(1.25, about_point=mc)
        arc_big.set_stroke(width=13)
        lit_big = inset_lit.copy().scale(1.1, about_point=INSET_C)
        lit_big.set_fill(ORANGE, opacity=1)
        self.play(
            Transform(orange_arc, arc_big, rate_func=there_and_back),
            Transform(inset_lit, lit_big, rate_func=there_and_back),
            run_time=1.4,
        )
        self.wait(4.8)

        # ------------------------------------------------------------------
        # Beat 4: the key insight, boxed
        # ------------------------------------------------------------------
        cap4 = caption("A phase is how much of the sunlit half we can see.")
        box = SurroundingRectangle(cap4, color=YELLOW, stroke_width=2, buff=0.2)
        low = box.get_bottom()[1]
        if low < -3.7:   # keep the box 0.3 inside the frame edge
            VGroup(cap4, box).shift(UP * (-3.7 - low))

        self.play(FadeOut(cap3), run_time=0.4)
        self.play(FadeIn(cap4), run_time=0.8)
        self.play(Create(box), run_time=0.8)
        self.wait(6.5)
