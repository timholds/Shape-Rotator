from manim import *

NODE_FONT = 28
CAPTION_FONT = 30
CAPTION_Y = -3.3
CAPTION_MAX_W = 12.0
PAD = 0.3
EDGE = 7.11 - 0.32  # keep boxes at least 0.3 inside the frame

# Uniform box height from a reference with tall ascenders and descenders,
# and the baseline offset of a digit inside that reference, so every node's
# digits sit on the same baseline in the same-height box.
_REF = Text("0,9 hlkpgy", font_size=NODE_FONT)
BOX_H = _REF.height + 2 * PAD
BASE_OFF = _REF[0].get_bottom()[1] - _REF.get_center()[1]


def pt(x, y):
    return np.array([x, y, 0.0])


def node(label, color, center, fill_opacity=0.0, clamp=False):
    t = Text(label, font_size=NODE_FONT, color=color)
    w = t.width + 2 * PAD
    cx, cy = center[0], center[1]
    if clamp:
        # Pull the box inward only if it would come too close to the edge.
        if cx + w / 2 > EDGE:
            cx = EDGE - w / 2
        if cx - w / 2 < -EDGE:
            cx = -EDGE + w / 2
    c = pt(cx, cy)
    box = RoundedRectangle(
        corner_radius=0.15, width=w, height=BOX_H,
        stroke_color=color, stroke_width=3,
    )
    box.set_fill(color, opacity=fill_opacity)
    box.move_to(c)
    t.move_to(c)
    # align the first glyph (always a digit) to the shared baseline
    t.shift(UP * (cy + BASE_OFF - t[0].get_bottom()[1]))
    return VGroup(box, t)


def link(parent, child, color):
    return Line(parent.get_bottom(), child.get_top(), color=color, stroke_width=3)


def caption(s):
    c = Text(s, font_size=CAPTION_FONT, color=WHITE)
    if c.width > CAPTION_MAX_W:
        c.scale_to_fit_width(CAPTION_MAX_W)
    c.move_to(pt(0, CAPTION_Y))
    return c


class Part1(Scene):
    def swap_caption(self, old, new_text):
        new = caption(new_text)
        if old is not None:
            self.play(FadeOut(old), run_time=0.5)
        self.play(FadeIn(new), run_time=0.5)
        return new

    def construct(self):
        # Numbers, computed from the rates
        total = 10000
        sick_n = round(total * 0.01)            # 100
        healthy_n = total - sick_n              # 9,900
        tp = round(sick_n * 0.90)               # 90
        fn = sick_n - tp                        # 10
        fp = round(healthy_n * 0.09)            # 891
        tn = healthy_n - fp                     # 9,009
        assert (sick_n, healthy_n, tp, fn, fp, tn) == (100, 9900, 90, 10, 891, 9009)
        assert tp + fn + fp + tn == total

        def fmt(n):
            return f"{n:,}"

        # ---- Beat 1: root box ----
        root = node(f"{fmt(total)} people", WHITE, pt(0, 2.3))
        self.play(Create(root[0]), Write(root[1]), run_time=1.5)
        cap = self.swap_caption(None, "Picture 10,000 people taking this test.")
        self.wait(4.0)

        # ---- Beat 2: sick / healthy ----
        sick = node(f"{fmt(sick_n)} sick", YELLOW, pt(-3.6, 0.6))
        healthy = node(f"{fmt(healthy_n)} healthy", BLUE, pt(3.6, 0.6))
        l_sick = link(root, sick, YELLOW)
        l_healthy = link(root, healthy, BLUE)
        cap = self.swap_caption(cap, "1% have the disease: 100 sick, 9,900 healthy.")
        self.play(Create(l_sick), Create(l_healthy), run_time=1.2)
        self.play(FadeIn(sick), FadeIn(healthy), run_time=0.8)
        self.wait(5.0)

        # ---- Beat 3: split the sick ----
        pos90 = node(f"{fmt(tp)} positive", YELLOW, pt(-5.3, -1.3), fill_opacity=0.3)
        neg10 = node(f"{fmt(fn)} negative", GREY_B, pt(-1.9, -1.3))
        l_pos90 = link(sick, pos90, YELLOW)
        l_neg10 = link(sick, neg10, GREY_B)
        cap = self.swap_caption(cap, "The test catches 90% of the sick: 90 test positive.")
        self.play(Create(l_pos90), Create(l_neg10), run_time=1.2)
        self.play(FadeIn(pos90), FadeIn(neg10), run_time=0.8)
        self.wait(5.0)

        # ---- Beat 4: split the healthy ----
        pos891 = node(f"{fmt(fp)} positive", BLUE, pt(1.9, -1.3), fill_opacity=0.3)
        neg9009 = node(f"{fmt(tn)} negative", GREY_B, pt(5.3, -1.3), clamp=True)
        l_pos891 = link(healthy, pos891, BLUE)
        l_neg9009 = link(healthy, neg9009, GREY_B)
        cap = self.swap_caption(cap, "But 9% of the healthy also test positive: 891.")
        self.play(Create(l_pos891), Create(l_neg9009), run_time=1.2)
        self.play(FadeIn(pos891), FadeIn(neg9009), run_time=0.8)
        self.play(Indicate(pos891, color=BLUE), run_time=1.0)
        self.wait(5.0)

        # ---- Beat 5: keep only the positives ----
        self.play(FadeOut(cap), run_time=0.5)
        self.play(
            FadeOut(VGroup(
                root, sick, healthy, neg10, neg9009,
                l_sick, l_healthy, l_pos90, l_neg10, l_pos891, l_neg9009,
            )),
            run_time=1.5,
        )
        cap = self.swap_caption(None, "Everyone who tests positive is in these two boxes.")
        self.play(
            Indicate(pos90, scale_factor=1.1, color=YELLOW),
            Indicate(pos891, scale_factor=1.1, color=BLUE),
            run_time=1.0,
        )
        # Hold; scene 2 picks up these two boxes, so no fade-out.
        self.wait(3.5)
