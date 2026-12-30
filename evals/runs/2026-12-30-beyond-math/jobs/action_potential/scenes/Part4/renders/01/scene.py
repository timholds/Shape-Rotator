from manim import *

# ---------------------------------------------------------------- constants
SEP_COL = "#3A3A3A"
Y_TOP = 1.4          # upper membrane line of the tube
Y_BOT = -0.2         # lower membrane line of the tube
Y_MID = 0.6          # centre line of the tube
PATCH_W = 1.6
PATCH_H = 1.6
N_PATCH = 8
PATCH_X = [-5.6 + PATCH_W * i for i in range(N_PATCH)]   # -5.6 ... 5.6
CAP_Y = -3.3
FIRE_OPACITY = 0.7
RECOVER_OPACITY = 0.35

NA = r"Na$^+$"
K = r"K$^+$"
ION_COL = {NA: ORANGE, K: BLUE}


def pt(x, y):
    return np.array([x, y, 0.0])


def tex_line(parts, size, color=WHITE):
    """One line of Tex; ion symbols are their own parts and get their colour."""
    line = Tex(*parts, font_size=size, color=color)
    for j, src in enumerate(parts):
        if src in ION_COL:
            line[j].set_color(ION_COL[src])
    return line


def caption(lines, color=WHITE):
    """One or two centred lines at the bottom, kept between y=-3.8 and -2.8."""
    block = VGroup(*[tex_line(parts, 44, color) for parts in lines])
    block.arrange(DOWN, buff=0.16)
    if block.width > 12.6:
        block.scale_to_fit_width(12.6)
    if block.height > 0.98:
        block.scale_to_fit_height(0.98)
    block.move_to(pt(0, CAP_Y))
    return block


def slider(start, end):
    """Move a mark from start to end, fading it in over the first quarter."""
    def upd(m, alpha):
        m.move_to(start + (end - start) * alpha)
        m.set_opacity(min(1.0, 4 * alpha))
    return upd


class Part4(Scene):
    # ------------------------------------------------------------ factories
    def minus_sign(self, i):
        return MathTex("-", font_size=40, color=WHITE).move_to(pt(PATCH_X[i], Y_MID))

    def plus_sign(self, i):
        return MathTex("+", font_size=40, color=BLACK).move_to(pt(PATCH_X[i], Y_MID))

    def in_arrows(self, i):
        x = PATCH_X[i]
        return [
            Arrow(pt(x, 2.3), pt(x, 1.05), buff=0, color=ORANGE, stroke_width=6),
            Arrow(pt(x, -1.1), pt(x, 0.15), buff=0, color=ORANGE, stroke_width=6),
        ]

    def out_arrows(self, i):
        x = PATCH_X[i]
        return [
            Arrow(pt(x, 1.05), pt(x, 2.3), buff=0, color=BLUE, stroke_width=6),
            Arrow(pt(x, 0.15), pt(x, -1.1), buff=0, color=BLUE, stroke_width=6),
        ]

    # ------------------------------------------------------- state changes
    def fire(self, i):
        fill = self.fills[i]
        fill.set_fill(YELLOW, opacity=0)          # invisible: only sets the colour
        plus = self.plus_sign(i)
        arrs = self.in_arrows(i)
        anims = [
            fill.animate.set_fill(YELLOW, opacity=FIRE_OPACITY),
            FadeOut(self.signs[i]),
            FadeIn(plus),
        ]
        anims += [GrowArrow(a) for a in arrs]
        self.signs[i] = plus
        self.arrows[i] = arrs
        self.state[i] = "firing"
        return anims

    def recover(self, i):
        minus = self.minus_sign(i)
        arrs = self.out_arrows(i)
        anims = [
            self.fills[i].animate.set_fill(BLUE, opacity=RECOVER_OPACITY),
            FadeOut(self.signs[i]),
            FadeIn(minus),
        ]
        anims += [FadeOut(a) for a in self.arrows[i]]
        anims += [GrowArrow(a) for a in arrs]
        self.signs[i] = minus
        self.arrows[i] = arrs
        self.state[i] = "recovering"
        return anims

    def rest(self, i):
        anims = [self.fills[i].animate.set_fill(BLUE, opacity=0)]
        anims += [FadeOut(a) for a in self.arrows[i]]
        self.arrows[i] = []
        self.state[i] = "resting"
        return anims

    def step(self, k):
        """One step of the wave: patch k fires, k-1 recovers, k-2 rests."""
        anims = []
        if 0 <= k < N_PATCH:
            anims += self.fire(k)
        if 0 <= k - 1 < N_PATCH:
            anims += self.recover(k - 1)
        if 0 <= k - 2 < N_PATCH:
            anims += self.rest(k - 2)
        return anims

    # ------------------------------------------------------------ the scene
    def construct(self):
        # ---- the axon tube -------------------------------------------------
        top = Line(pt(-6.4, Y_TOP), pt(6.4, Y_TOP), color=GREY_B, stroke_width=6)
        bot = Line(pt(-6.4, Y_BOT), pt(6.4, Y_BOT), color=GREY_B, stroke_width=6)
        seps = VGroup(*[
            Line(pt(-4.8 + PATCH_W * j, Y_BOT), pt(-4.8 + PATCH_W * j, Y_TOP),
                 color=SEP_COL, stroke_width=3)
            for j in range(N_PATCH - 1)
        ])
        seps.set_z_index(-1)

        self.fills = []
        for x in PATCH_X:
            r = Rectangle(width=PATCH_W, height=PATCH_H, stroke_width=0,
                          fill_color=YELLOW, fill_opacity=0)
            r.move_to(pt(x, Y_MID))
            r.set_z_index(-2)
            self.fills.append(r)
        self.add(*self.fills)                      # invisible until a patch fires

        self.signs = [self.minus_sign(i) for i in range(N_PATCH)]
        self.arrows = [[] for _ in range(N_PATCH)]
        self.state = ["resting"] * N_PATCH

        lab_l = Tex("from the cell body", font_size=30, color=GREY_A).move_to(pt(-5.0, -1.8))
        lab_r = Tex("to the axon's end", font_size=30, color=GREY_A).move_to(pt(5.0, -1.8))

        # ---- legend ----------------------------------------------------------
        sq1 = Square(side_length=0.35, color=YELLOW, stroke_width=2,
                     fill_color=YELLOW, fill_opacity=FIRE_OPACITY).move_to(pt(-5.2, 3.1))
        txt1 = tex_line(["firing: ", NA, " in"], 36).next_to(sq1, RIGHT, buff=0.2)
        sq2 = Square(side_length=0.35, color=BLUE, stroke_width=2,
                     fill_color=BLUE, fill_opacity=RECOVER_OPACITY).move_to(pt(0.6, 3.1))
        txt2 = tex_line(["recovering: ", K, " out"], 36).next_to(sq2, RIGHT, buff=0.2)

        # ================= beat 1: the spike begins in one patch ==============
        self.play(Create(top), Create(bot), run_time=1.0)
        self.play(FadeIn(seps), *[FadeIn(s) for s in self.signs],
                  FadeIn(lab_l), FadeIn(lab_r), run_time=0.7)
        cap1 = caption([["The spike begins in one patch of axon."]])
        self.play(FadeIn(cap1), run_time=0.5)
        self.wait(0.6)
        self.play(*self.step(0), run_time=0.8)      # patch 0 fires
        self.play(FadeIn(sq1), FadeIn(txt1), run_time=0.6)
        self.wait(3.8)

        # ================= beat 2: charge spreads, next patch fires ===========
        cap2 = caption([["Incoming charge spreads sideways and tips"],
                        ["the next patch past threshold."]])
        self.play(FadeOut(cap1), run_time=0.3)
        self.play(FadeIn(cap2), run_time=0.5)
        self.wait(0.6)

        starts = [pt(-5.3, 0.95), pt(-5.15, 0.25), pt(-5.0, 0.95)]
        ends = [pt(-4.4, 0.95), pt(-4.0, 0.25), pt(-3.6, 0.95)]
        marks = []
        slides = []
        for s, e in zip(starts, ends):
            m = MathTex("+", font_size=30, color=YELLOW)
            m.move_to(s).set_opacity(0)
            marks.append(m)
            slides.append(UpdateFromAlphaFunc(m, slider(s, e)))
        self.play(*slides, run_time=1.5)            # '+' marks drift into patch 1
        self.wait(0.4)

        # one step of the wave: patch 1 fires, patch 0 recovers
        self.play(*self.step(1), *[FadeOut(m) for m in marks], run_time=0.8)
        self.play(FadeIn(sq2), FadeIn(txt2), run_time=0.6)
        self.wait(4.0)

        # ================= beat 3: it cannot turn back ========================
        cap3 = caption([["It cannot turn back: the patch behind"],
                        ["still has plugged ", NA, " channels."]])
        self.play(FadeOut(cap2), run_time=0.3)
        self.play(FadeIn(cap3), run_time=0.5)
        self.wait(0.3)
        for k in (2, 3, 4):
            self.play(*self.step(k), run_time=0.7)
            self.wait(0.3)

        # blocked arrow: from the firing patch 4 back into the recovering patch 3
        block = Arrow(pt(0.45, Y_MID), pt(-0.45, Y_MID), buff=0, color=WHITE,
                      stroke_width=5, max_tip_length_to_length_ratio=0.3)
        cross = VGroup(
            Line(pt(-0.2, Y_MID - 0.2), pt(0.2, Y_MID + 0.2), color=RED, stroke_width=7),
            Line(pt(-0.2, Y_MID + 0.2), pt(0.2, Y_MID - 0.2), color=RED, stroke_width=7),
        )
        self.play(GrowArrow(block), run_time=0.5)
        self.play(FadeIn(cross, scale=1.8), run_time=0.3)
        self.wait(4.0)

        # ================= beat 4: arrives at full size =======================
        cap4 = caption([["Each patch fires afresh, so the spike"],
                        ["arrives at full size."]])
        self.play(FadeOut(cap3), FadeOut(block), FadeOut(cross), run_time=0.3)
        self.play(FadeIn(cap4), run_time=0.5)
        self.wait(0.3)
        for k in (5, 6, 7):
            self.play(*self.step(k), run_time=0.6)
            self.wait(0.2)
        self.wait(3.3)

        # ================= beat 5: a chain reaction ===========================
        cap5 = caption([["Firing is a chain reaction:"],
                        [NA, " in, ", K, " out, patch after patch."]], color=YELLOW)
        self.play(FadeOut(cap4), run_time=0.3)
        self.play(FadeIn(cap5), run_time=0.5)
        self.wait(0.3)
        for k in (8, 9):                            # the first wave runs off the end
            self.play(*self.step(k), run_time=0.4)
        for k in (0, 1, 2, 3, 4):                   # a new spike, up to patch 4
            self.play(*self.step(k), run_time=0.4)

        # final picture: patch 4 firing, patch 3 recovering, the other six resting
        assert self.state == ["resting", "resting", "resting", "recovering",
                              "firing", "resting", "resting", "resting"]
        self.wait(4.2)
