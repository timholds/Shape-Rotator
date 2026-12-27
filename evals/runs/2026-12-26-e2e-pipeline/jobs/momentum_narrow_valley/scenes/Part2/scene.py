from manim import *
import numpy as np

# ---------------- style constants ----------------
TITLE_SIZE = 40
CAPTION_SIZE = 30
FORMULA_SIZE = 36
HEADER_SIZE = 30

TITLE_Y = 3.4
CAPTION_Y = -3.3

BETA = 0.5
ETA = 1.9
U = 1.2  # one push in screen units

# derived values (checked against the plan)
STEADY_SUM = 1.0 / (1.0 - BETA)       # 2
FLIP_SUM = 1.0 / (1.0 + BETA)         # 2/3
EFF_ALONG = ETA / (1.0 - BETA)        # 3.8
EFF_ACROSS = ETA / (1.0 + BETA)       # 1.2667
assert abs(STEADY_SUM - 2.0) < 1e-9
assert abs(FLIP_SUM - 2.0 / 3.0) < 1e-9
assert EFF_ACROSS < 2.0

EFF_ALONG_STR = f"{EFF_ALONG:.1f}"    # "3.8"
EFF_ACROSS_STR = f"{EFF_ACROSS:.2f}"  # "1.27"


def make_caption(text):
    cap = Text(text, font_size=CAPTION_SIZE, color=WHITE)
    if cap.width > 13.0:
        cap.scale_to_fit_width(13.0)
    cap.move_to([0, CAPTION_Y, 0])
    return cap


def vec_arrow(start, end, color):
    return Arrow(
        np.array(start, dtype=float),
        np.array(end, dtype=float),
        buff=0,
        color=color,
        stroke_width=6,
        tip_length=0.22,
        max_tip_length_to_length_ratio=0.5,
        max_stroke_width_to_length_ratio=40,
    )


def fit_width(mob, max_w):
    if mob.width > max_w:
        mob.scale_to_fit_width(max_w)
    return mob


class Part2(Scene):
    def swap_caption(self, old, new):
        if old is not None:
            self.play(FadeOut(old), run_time=0.4)
        self.play(FadeIn(new), run_time=0.4)
        return new

    def run_pushes(self, base, axis, perp, pushes, sum_tex, groups):
        """Animate v <- beta*v + p for each push p; returns the final GREEN arrow."""
        base = np.array(base, dtype=float)
        v = 0.0
        green = None
        for i, p in enumerate(pushes):
            if green is not None:
                v_half = BETA * v
                half_tip = base + axis * U * v_half
                self.play(
                    Transform(green, vec_arrow(base, half_tip, GREEN)),
                    run_time=0.35,
                )
                self.wait(0.1)
            else:
                v_half = 0.0
                half_tip = base.copy()
            # a push that reverses the velocity is drawn a little to the side
            offset = perp * 0.15 if v_half * p < 0 else ORIGIN
            start = half_tip + offset
            end = start + axis * U * p
            yellow = vec_arrow(start, end, YELLOW)
            self.play(GrowArrow(yellow), run_time=0.45)
            if green is None:
                self.wait(0.3)
            v = v_half + p
            new_tip = base + axis * U * v
            new_green = vec_arrow(base, new_tip, GREEN)
            anims = [ReplacementTransform(yellow, new_green)]
            if green is not None:
                anims.append(FadeOut(green))
            anims += [Write(sum_tex[j]) for j in groups[i]]
            self.play(*anims, run_time=0.45)
            green = new_green
            self.wait(0.15)
        return green, v

    def construct(self):
        # ================= Beat 1: the momentum update =================
        title = Text("Momentum: a running sum of pushes", font_size=TITLE_SIZE)
        title.move_to([0, TITLE_Y, 0])
        self.play(Write(title), run_time=1.2)
        self.wait(0.3)

        eq1 = MathTex(
            r"v_{k+1}", r"=", r"\beta\, v_k", r"-\eta\,\nabla f(\theta_k)",
            font_size=40,
        )
        eq1[0].set_color(GREEN)
        eq1[2][1:].set_color(GREEN)  # v_k green, beta stays white
        eq1[3].set_color(YELLOW)
        eq1.move_to([0, 1.2, 0])

        eq2 = MathTex(
            r"\theta_{k+1}", r"=", r"\theta_k", r"+", r"v_{k+1}", font_size=40
        )
        eq2[4].set_color(GREEN)
        eq2.move_to([0, 0.2, 0])

        params = MathTex(
            rf"\beta = {BETA:g}, \quad \eta = {ETA:g}, \quad v_0 = 0",
            font_size=32,
        )
        params.move_to([0, -0.9, 0])

        self.play(Write(eq1), run_time=1.5)
        self.wait(0.3)
        self.play(Write(eq2), run_time=1.2)
        self.wait(0.3)
        self.play(FadeIn(params), run_time=0.8)
        self.wait(0.5)

        cap = make_caption("Each step: halve the old velocity, then add the new push")
        self.play(
            AnimationGroup(
                FadeIn(cap, run_time=0.4),
                Indicate(eq1[2], color=GREEN, run_time=1.0),
            )
        )
        self.play(Indicate(eq1[3], color=YELLOW, run_time=1.0))
        self.wait(2.4)

        # ================= Beat 2: unrolled sum =================
        self.play(FadeOut(eq2), FadeOut(params), run_time=0.6)

        push_def = MathTex(
            r"p_k", r"=", r"-\eta\,\nabla f(\theta_k)", font_size=FORMULA_SIZE,
            color=YELLOW,
        )
        push_def.move_to([0, 0.2, 0])
        self.play(Write(push_def), run_time=1.0)
        self.wait(0.6)

        unrolled = MathTex(
            r"v_{k+1}", r"=", r"p_k", r"+", r"\tfrac{1}{2}\,", r"p_{k-1}",
            r"+", r"\tfrac{1}{4}\,", r"p_{k-2}", r"+", r"\tfrac{1}{8}\,",
            r"p_{k-3}", r"+", r"\cdots",
            font_size=40,
        )
        unrolled[0].set_color(GREEN)
        for j in (2, 5, 8, 11):
            unrolled[j].set_color(YELLOW)
        fit_width(unrolled, 12.5)
        unrolled.move_to([0, 1.2, 0])

        self.play(
            TransformMatchingTex(
                eq1, unrolled, key_map={r"-\eta\,\nabla f(\theta_k)": r"p_k"}
            ),
            run_time=1.6,
        )
        self.wait(0.4)
        cap = self.swap_caption(
            cap,
            make_caption(
                "Velocity sums recent pushes; each older push counts half as much"
            ),
        )
        self.wait(3.8)

        # ================= Beat 3: steady pushes pile up =================
        self.play(FadeOut(unrolled), FadeOut(push_def), run_time=0.6)

        left_header = Text("along the floor", font_size=HEADER_SIZE, color=TEAL)
        left_header.move_to([-4.6, 1.5, 0])
        left_base = np.array([-5.8, 0.2, 0.0])
        tick_x = left_base[0] + U * STEADY_SUM  # -3.4
        left_tick = DashedLine([tick_x, -0.1, 0], [tick_x, 0.5, 0], dash_length=0.08)
        left_tick.set_stroke(WHITE, width=2, opacity=0.6)

        self.play(FadeIn(left_header), run_time=0.5)
        self.play(Create(left_tick), run_time=0.5)
        self.wait(0.2)

        left_sum = MathTex(
            r"1", r"+", r"\tfrac{1}{2}", r"+", r"\tfrac{1}{4}", r"+",
            r"\tfrac{1}{8}", r"+", r"\cdots", r"=", r"2",
            font_size=FORMULA_SIZE,
        )
        fit_width(left_sum, 4.2)
        left_sum.move_to([-4.6, -1.7, 0])
        groups = [[0], [1, 2], [3, 4], [5, 6]]

        left_green, v_left = self.run_pushes(
            left_base, RIGHT, UP, [1, 1, 1, 1], left_sum, groups
        )
        assert abs(v_left - 1.875) < 1e-9
        self.play(*[Write(left_sum[j]) for j in (7, 8, 9, 10)], run_time=0.8)
        # regroup the formula as one object on screen (no visual change)
        self.remove(*left_sum.submobjects)
        self.add(left_sum)
        self.wait(0.2)
        cap = self.swap_caption(
            cap, make_caption("Pushes that agree pile up: twice a single push")
        )
        self.wait(3.0)

        # ================= Beat 4: flipping pushes cancel =================
        right_header = Text("across the valley", font_size=HEADER_SIZE, color=PINK)
        right_header.move_to([3.6, 1.5, 0])
        right_base = np.array([3.6, -0.1, 0.0])
        tick_up_y = right_base[1] + U * FLIP_SUM     # 0.7
        tick_dn_y = right_base[1] - U * FLIP_SUM     # -0.9
        right_ticks = VGroup(
            DashedLine([3.2, tick_up_y, 0], [4.0, tick_up_y, 0], dash_length=0.08),
            DashedLine([3.2, tick_dn_y, 0], [4.0, tick_dn_y, 0], dash_length=0.08),
        )
        right_ticks.set_stroke(WHITE, width=2, opacity=0.6)

        self.play(FadeIn(right_header), run_time=0.5)
        self.play(Create(right_ticks), run_time=0.6)
        self.wait(0.2)

        right_sum = MathTex(
            r"1", r"-", r"\tfrac{1}{2}", r"+", r"\tfrac{1}{4}", r"-",
            r"\tfrac{1}{8}", r"+", r"\cdots", r"=", r"\tfrac{2}{3}",
            font_size=FORMULA_SIZE,
        )
        fit_width(right_sum, 5.4)
        right_sum.move_to([3.6, -1.7, 0])

        right_green, v_right = self.run_pushes(
            right_base, UP, RIGHT, [1, -1, 1, -1], right_sum, groups
        )
        assert abs(v_right + 0.625) < 1e-9
        self.play(*[Write(right_sum[j]) for j in (7, 8, 9, 10)], run_time=0.8)
        self.remove(*right_sum.submobjects)
        self.add(right_sum)
        self.wait(0.2)
        cap = self.swap_caption(
            cap, make_caption("Pushes that flip cancel: only about two-thirds of a push")
        )
        self.wait(3.3)

        # ================= Beat 5: effective step sizes =================
        left_eff = MathTex(
            r"\frac{\eta}{1-\beta}", r"=",
            r"\frac{" + f"{ETA:g}" + r"}{" + f"{1 - BETA:g}" + r"}",
            r"=", EFF_ALONG_STR,
            font_size=FORMULA_SIZE, color=TEAL,
        )
        fit_width(left_eff, 4.2)
        left_eff.move_to([-4.6, -1.7, 0])

        right_eff = MathTex(
            r"\frac{\eta}{1+\beta}", r"=",
            r"\frac{" + f"{ETA:g}" + r"}{" + f"{1 + BETA:g}" + r"}",
            r"\approx", EFF_ACROSS_STR, r"<", r"2",
            font_size=FORMULA_SIZE, color=PINK,
        )
        fit_width(right_eff, 5.8)
        right_eff.move_to([3.6, -1.7, 0])

        self.play(
            TransformMatchingTex(left_sum, left_eff, key_map={r"2": EFF_ALONG_STR}),
            TransformMatchingTex(
                right_sum, right_eff, key_map={r"\tfrac{2}{3}": EFF_ACROSS_STR}
            ),
            run_time=1.6,
        )
        self.wait(1.2)
        cap = self.swap_caption(
            cap,
            make_caption(
                f"Like step size {EFF_ALONG_STR} along the floor, "
                "but safely under 2 across"
            ),
        )
        self.wait(5.0)

        # fade everything out
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.5)
