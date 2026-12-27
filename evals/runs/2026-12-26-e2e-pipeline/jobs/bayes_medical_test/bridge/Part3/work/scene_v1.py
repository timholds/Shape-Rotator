from manim import *
import numpy as np

# ---------------- numbers (storyboard) ----------------
N = 10000
P_SICK = 0.01      # P(D)
SENS = 0.90        # P(+ | D)
FPR = 0.09         # P(+ | H)
SICK = round(N * P_SICK)            # 100
HEALTHY = N - SICK                  # 9,900
TP = round(SICK * SENS)             # 90
FP = round(HEALTHY * FPR)           # 891
assert (SICK, HEALTHY, TP, FP) == (100, 9900, 90, 891)

# ---------------- geometry: area = people, to scale ----------------
RX0, RX1 = -6.0, 6.0
RY0, RY1 = -2.5, 2.0
RW, RH = RX1 - RX0, RY1 - RY0       # 12 x 4.5  -> 10,000 people
SX1 = RX0 + RW * P_SICK             # -5.88
SICK_W = SX1 - RX0                  # 0.12  (1% of 12)
HEAL_W = RX1 - SX1                  # 11.88 (99% of 12)
TP_H = RH * SENS                    # 4.05  (90% of 4.5)
FP_H = RH * FPR                     # 0.405 (9% of 4.5)
NPIECE = 10
PIECE_W = HEAL_W / NPIECE           # 1.188
COL_X0 = -0.8
COL_X1 = COL_X0 + PIECE_W           # 0.388
STRIP_X1 = -1.5
STRIP_X0 = STRIP_X1 - SICK_W        # -1.62
assert np.isclose(NPIECE * FP_H, TP_H)                       # same height
assert np.isclose((HEAL_W * FP_H) / (SICK_W * TP_H), FP / TP)  # 9.9
assert np.isclose(PIECE_W / SICK_W, FP / TP)                 # 9.9

STRIP_CX = (RX0 + SX1) / 2          # -5.94
COL_CX = (COL_X0 + COL_X1) / 2      # -0.206

CAP_Y = -3.3
CAP_MAX_W = 12.0


def tex_num(n):
    return f"{n:,}".replace(",", "{,}")


def make_caption(s):
    t = Text(s, font_size=30)
    if t.width > CAP_MAX_W:
        words = s.split()
        best = None
        for i in range(1, len(words)):
            a = Text(" ".join(words[:i]), font_size=30)
            b = Text(" ".join(words[i:]), font_size=30)
            w = max(a.width, b.width)
            if best is None or w < best[0]:
                best = (w, a, b)
        t = VGroup(best[1], best[2]).arrange(DOWN, buff=0.18)
    if t.width > CAP_MAX_W:
        t.scale_to_fit_width(CAP_MAX_W)
    t.move_to([0, CAP_Y, 0])
    if t.get_bottom()[1] < -3.68:
        t.shift(UP * (-3.68 - t.get_bottom()[1]))
    return t


def pointer(label, end):
    start = np.array([label.get_left()[0] - 0.1, label.get_center()[1] - 0.05, 0])
    return Arrow(start, np.array(end, dtype=float), buff=0, color=YELLOW,
                 stroke_width=3, max_tip_length_to_length_ratio=0.25)


def fly(mob, end, h):
    """Move mob's centre along a cubic Bezier: lift by h, travel, set down."""
    S = np.array(mob.get_center(), dtype=float)
    E = np.array(end, dtype=float)
    P1 = S + np.array([0, h, 0])
    P2 = E + np.array([0, h, 0])

    def upd(m, a):
        p = (1 - a) ** 3 * S + 3 * (1 - a) ** 2 * a * P1 + 3 * (1 - a) * a ** 2 * P2 + a ** 3 * E
        m.move_to(p)

    return UpdateFromAlphaFunc(mob, upd, rate_func=smooth)


class Part3(Scene):
    def swap_caption(self, old, s):
        new = make_caption(s)
        if old is not None:
            self.play(FadeOut(old), run_time=0.5)
        self.play(FadeIn(new), run_time=0.5)
        return new

    def construct(self):
        # ---------- Beat 1: the whole population as an area ----------
        title = Text("Why is it so low?", font_size=40).move_to([0, 3.4, 0])
        self.play(Write(title), run_time=1.0)

        outline = Rectangle(width=RW, height=RH).set_stroke(WHITE, width=3).set_fill(opacity=0)
        outline.move_to([(RX0 + RX1) / 2, (RY0 + RY1) / 2, 0])
        outline.set_z_index(2)
        self.play(Create(outline), run_time=1.2)

        sick_all = Rectangle(width=SICK_W, height=RH).set_fill(YELLOW, opacity=0.6).set_stroke(width=0)
        sick_all.move_to([STRIP_CX, (RY0 + RY1) / 2, 0])
        heal_all = Rectangle(width=HEAL_W, height=RH).set_fill(BLUE, opacity=0.6).set_stroke(width=0)
        heal_all.move_to([(SX1 + RX1) / 2, (RY0 + RY1) / 2, 0])
        self.play(GrowFromEdge(sick_all, DOWN), run_time=0.8)
        self.play(GrowFromEdge(heal_all, LEFT), run_time=1.0)

        lab_sick = Text(f"{SICK} sick", font_size=26, color=YELLOW).move_to([-4.4, 2.45, 0])
        lab_sick.set_z_index(3)
        arrow1 = pointer(lab_sick, [STRIP_CX, RY1, 0])
        self.play(FadeIn(lab_sick), GrowArrow(arrow1), run_time=1.0)

        lab_heal = Text(f"{HEALTHY:,} healthy", font_size=28, color=WHITE).move_to([0.5, 0.5, 0])
        lab_heal.set_z_index(3)
        self.play(FadeIn(lab_heal), run_time=0.8)

        cap = self.swap_caption(None, "Area stands for people. The sick are a 1% sliver.")
        self.wait(3.0)

        # ---------- Beat 2: apply the test ----------
        cap = self.swap_caption(cap, "90% of a thin sliver vs 9% of nearly everyone.")

        sick_pos = Rectangle(width=SICK_W, height=TP_H).set_fill(YELLOW, opacity=1).set_stroke(width=0)
        sick_pos.move_to([STRIP_CX, RY0 + TP_H / 2, 0])
        lab_tp = Text(f"{TP} positive", font_size=26, color=YELLOW).move_to(lab_sick.get_center())
        lab_tp.set_z_index(3)
        arrow2 = pointer(lab_tp, [STRIP_CX, 1.2, 0])
        self.play(
            sick_all.animate.set_fill(opacity=0.2),
            FadeIn(sick_pos),
            ReplacementTransform(lab_sick, lab_tp),
            ReplacementTransform(arrow1, arrow2),
            run_time=1.5,
        )
        self.wait(1.0)

        heal_pos = Rectangle(width=HEAL_W, height=FP_H).set_fill(BLUE, opacity=1).set_stroke(width=0)
        heal_pos.move_to([(SX1 + RX1) / 2, RY0 + FP_H / 2, 0])
        lab_fp = Text(f"{FP} positive", font_size=28, color=WHITE).move_to([0.5, -1.75, 0])
        lab_fp.set_z_index(3)
        self.play(
            heal_all.animate.set_fill(opacity=0.2),
            FadeIn(heal_pos),
            ReplacementTransform(lab_heal, lab_fp),
            run_time=1.5,
        )
        self.wait(5.5)

        # ---------- Beat 3: stack the false alarms ----------
        self.play(FadeOut(VGroup(sick_all, heal_all, outline, arrow2, lab_tp, lab_fp)), run_time=1.5)
        cap = self.swap_caption(cap, "Stack the false alarms: same height, 9.9 times as wide.")

        pieces = VGroup(*[
            Rectangle(width=PIECE_W, height=FP_H)
            .set_fill(BLUE, opacity=1)
            .set_stroke(BLACK, width=2)
            .move_to([SX1 + PIECE_W * (k + 0.5), RY0 + FP_H / 2, 0])
            for k in range(NPIECE)
        ])
        self.play(FadeIn(pieces), run_time=0.8)
        self.remove(heal_pos)
        self.wait(0.3)

        def slot_center(j):
            return [COL_CX, RY0 + FP_H * (j + 0.5), 0]

        # nearest pieces first, alternating sides, so nothing lands on a piece still in the band
        order = [(5, 1, 1.2), (4, 0, 0.0), (3, 2, 1.2), (6, 3, 1.2), (2, 4, 1.2),
                 (7, 5, 1.2), (1, 6, 1.2), (8, 7, 1.2), (0, 8, 1.2), (9, 9, 1.2)]
        anims = [fly(pieces[k], slot_center(j), h) for k, j, h in order]
        self.play(LaggedStart(*anims, lag_ratio=0.3), run_time=4.0)

        self.play(sick_pos.animate.move_to([(STRIP_X0 + STRIP_X1) / 2, RY0 + TP_H / 2, 0]), run_time=1.5)

        lab90 = Text(f"{TP}", font_size=28, color=YELLOW).move_to([(STRIP_X0 + STRIP_X1) / 2, 1.9, 0])
        lab891 = Text(f"{FP}", font_size=28, color=BLUE).move_to([COL_CX, 1.9, 0])
        self.play(FadeIn(lab90), FadeIn(lab891), run_time=1.0)
        self.wait(2.0)

        # ---------- Beat 4: the two products ----------
        f_blue = MathTex(rf"{round(FPR * 100)}\% \times {tex_num(HEALTHY)} = {tex_num(FP)}",
                         font_size=36, color=BLUE).move_to([3.8, 0.6, 0])
        f_yel = MathTex(rf"{round(SENS * 100)}\% \times {tex_num(SICK)} = {tex_num(TP)}",
                        font_size=36, color=YELLOW).move_to([3.8, -0.4, 0])
        self.play(Write(f_blue), run_time=1.5)
        self.wait(0.3)
        self.play(Write(f_yel), run_time=1.5)
        self.wait(0.5)
        cap = self.swap_caption(cap, "Rare disease: false alarms outnumber real cases almost 10 to 1.")
        self.play(Indicate(pieces, color=BLUE, scale_factor=1.06), run_time=1.0)
        self.wait(3.5)

        # hold, then clear (scene 4 starts from an empty frame)
        self.wait(1.0)
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.5)
