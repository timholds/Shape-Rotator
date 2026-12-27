from manim import *
import numpy as np

# ---------- style constants ----------
BASE_Y = -2.4       # chart baseline
TICK_Y = -2.75      # tick label row
CAPTION_Y = -3.3    # caption band
TITLE_Y = 3.4       # title band
PITCH = 0.55        # grid / stack pitch

PIP_LAYOUTS = {
    1: [(0, 0)],
    2: [(1, 1), (-1, -1)],
    3: [(1, 1), (0, 0), (-1, -1)],
    4: [(-1, 1), (1, 1), (-1, -1), (1, -1)],
    5: [(-1, 1), (1, 1), (0, 0), (-1, -1), (1, -1)],
    6: [(-1, 1), (-1, 0), (-1, -1), (1, 1), (1, 0), (1, -1)],
}


def make_pips(face, side, center):
    center = np.array(center, dtype=float)
    off = 0.27 * side
    r = 0.085 * side
    return VGroup(*[
        Dot(point=center + np.array([x * off, y * off, 0.0]), radius=r, color=WHITE)
        for x, y in PIP_LAYOUTS[face]
    ])


def make_die_body(side, center):
    body = RoundedRectangle(
        corner_radius=0.1 * side, width=side, height=side,
        stroke_color=WHITE, stroke_width=3,
        fill_color=GREY_E, fill_opacity=1,
    )
    body.move_to(center)
    return body


def make_caption(text):
    cap = Text(text, font_size=30, color=WHITE)
    if cap.width > 13.0:
        cap.scale_to_fit_width(13.0)
    cap.move_to([0, CAPTION_Y, 0])
    return cap


def ways_two_dice(s):
    return 6 - abs(s - 7)


class Part1(Scene):
    def construct(self):
        # ================= Beat 1: one die =================
        title = Text("Why do dice sums make a bell curve?", font_size=40, color=WHITE)
        if title.width > 13.0:
            title.scale_to_fit_width(13.0)
        title.move_to([0, TITLE_Y, 0])
        self.play(Write(title), run_time=1.2)

        p_face = 1 / 6
        unit = 3.0 / p_face                # 18 units per unit of probability
        tick_y = BASE_Y + p_face * unit    # = 0.6

        base1 = Line([-0.4, BASE_Y, 0], [6.2, BASE_Y, 0], color=WHITE, stroke_width=2)
        yaxis = Line([0, BASE_Y, 0], [0, 1.0, 0], color=WHITE, stroke_width=2)
        ytick = Line([-0.1, tick_y, 0], [0.1, tick_y, 0], color=WHITE, stroke_width=2)
        ytick_lbl = MathTex(r"\frac{1}{6}", font_size=24, color=WHITE)
        ytick_lbl.next_to(ytick, LEFT, buff=0.1)
        chance = Text("chance", font_size=24, color=WHITE)
        chance.next_to(yaxis.get_top(), UP, buff=0.15)
        face_lbl = Text("face", font_size=24, color=WHITE)
        face_lbl.move_to([6.6, BASE_Y, 0])
        if face_lbl.get_right()[0] > 6.85:
            face_lbl.shift(LEFT * (face_lbl.get_right()[0] - 6.85))

        face_x = {k: 0.6 + (k - 1) * 1.0 for k in range(1, 7)}
        face_ticks = VGroup(*[
            Text(str(k), font_size=24, color=WHITE).move_to([face_x[k], TICK_Y, 0])
            for k in range(1, 7)
        ])
        bars1 = VGroup(*[
            Rectangle(width=0.8, height=p_face * unit, fill_color=BLUE,
                      fill_opacity=1, stroke_width=0)
            .move_to([face_x[k], BASE_Y, 0], aligned_edge=DOWN)
            for k in range(1, 7)
        ])

        self.play(Create(base1), Create(yaxis), Create(ytick), run_time=0.8)
        self.play(FadeIn(face_ticks), FadeIn(face_lbl), FadeIn(chance),
                  FadeIn(ytick_lbl), run_time=0.6)

        side = 1.4
        die_c = np.array([-3.6, 0.0, 0.0])
        body = make_die_body(side, die_c)
        pips = make_pips(1, side, die_c)
        self.play(FadeIn(body), FadeIn(pips), run_time=0.5)
        self.play(GrowFromEdge(bars1[0], DOWN), run_time=0.4)
        for k in range(2, 7):
            # flip: squash the die edge-on, swap the face, open it back up
            self.play(VGroup(body, pips).animate.stretch(0.05, 1, about_point=die_c),
                      run_time=0.15)
            self.remove(pips)
            pips = make_pips(k, side, die_c).stretch(0.05, 1, about_point=die_c)
            self.add(pips)
            self.play(VGroup(body, pips).animate.stretch(20, 1, about_point=die_c),
                      run_time=0.15)
            self.play(GrowFromEdge(bars1[k - 1], DOWN), run_time=0.4)

        cap1 = make_caption("One die: each face is equally likely.")
        self.play(FadeIn(cap1), run_time=0.5)
        self.wait(2.5)

        # ================= Beat 2: 6 x 6 grid =================
        self.play(FadeOut(VGroup(body, pips, bars1, base1, yaxis, ytick, ytick_lbl,
                                 chance, face_lbl, face_ticks, cap1)), run_time=0.8)

        grid_c = np.array([-3.6, -0.3, 0.0])

        def grid_pos(r, c):
            return grid_c + np.array([PITCH * (c - 3.5), PITCH * (3.5 - r), 0.0])

        keys = [(r, c) for r in range(1, 7) for c in range(1, 7)]
        squares, nums, cells = {}, {}, {}
        for (r, c) in keys:
            sq = Square(side_length=0.5, fill_color=BLUE, fill_opacity=0.6,
                        stroke_width=0).move_to(grid_pos(r, c))
            num = Text(str(r + c), font_size=22, color=WHITE).move_to(grid_pos(r, c))
            squares[(r, c)] = sq
            nums[(r, c)] = num
            cells[(r, c)] = VGroup(sq, num)
        assert len(keys) == 36
        by_sum = sorted(keys, key=lambda rc: (rc[0] + rc[1], rc[0]))

        cap2 = make_caption("Two dice: 36 equally likely pairs.")
        self.play(LaggedStart(*[GrowFromCenter(squares[k]) for k in keys], lag_ratio=0.04),
                  FadeIn(cap2), run_time=1.5)

        col_hdr = VGroup(*[
            Text(str(c), font_size=24, color=WHITE).move_to([grid_pos(1, c)[0], 1.6, 0])
            for c in range(1, 7)
        ])
        row_hdr = VGroup(*[
            Text(str(r), font_size=24, color=WHITE).move_to([-5.5, grid_pos(r, 1)[1], 0])
            for r in range(1, 7)
        ])
        second_lbl = Text("second die", font_size=26, color=WHITE).move_to([grid_c[0], 2.05, 0])
        first_lbl = Text("first die", font_size=26, color=WHITE).rotate(PI / 2)
        first_lbl.move_to([-6.2, grid_c[1], 0])
        self.play(FadeIn(col_hdr), FadeIn(row_hdr), FadeIn(second_lbl), FadeIn(first_lbl),
                  run_time=1.0)
        self.wait(0.5)
        self.play(LaggedStart(*[Write(nums[k]) for k in by_sum], lag_ratio=0.08), run_time=3.0)
        self.wait(3.0)

        # ================= Beat 3: group by sum =================
        self.play(FadeOut(VGroup(col_hdr, row_hdr, second_lbl, first_lbl, cap2)), run_time=0.8)

        def sum_x(s):
            return 0.2 + PITCH * (s - 2)

        base2 = Line([-0.15, BASE_Y, 0], [6.0, BASE_Y, 0], color=WHITE, stroke_width=2)
        sum_ticks = VGroup(*[
            Text(str(s), font_size=24, color=WHITE).move_to([sum_x(s), TICK_Y, 0])
            for s in range(2, 13)
        ])
        sum_lbl = Text("sum", font_size=24, color=WHITE).move_to([6.45, BASE_Y, 0])
        cap3 = make_caption("Group the pairs by their sum.")
        self.play(Create(base2), FadeIn(sum_ticks), FadeIn(sum_lbl), FadeIn(cap3), run_time=1.2)

        targets = {}
        total = 0
        for s in range(2, 13):
            rows = [r for r in range(1, 7) if 1 <= s - r <= 6]
            assert len(rows) == ways_two_dice(s)
            total += len(rows)
            for i, r in enumerate(rows):
                targets[(r, s - r)] = np.array([sum_x(s), -2.12 + PITCH * i, 0.0])
        assert total == 36

        self.play(LaggedStart(*[cells[k].animate.move_to(targets[k]) for k in by_sum],
                              lag_ratio=0.05), run_time=5.0)
        self.wait(3.5)

        # ================= Beat 4: highlight 7 vs 2 and 12 =================
        green_sq = [squares[(r, 7 - r)] for r in range(1, 7)]
        red_sq = [squares[(1, 1)], squares[(6, 6)]]
        self.play(*[sq.animate.set_fill(GREEN, opacity=0.9) for sq in green_sq],
                  *[sq.animate.set_fill(RED, opacity=0.9) for sq in red_sq],
                  FadeOut(cap3), run_time=1.2)
        cap4 = make_caption("Sum 7: 6 ways. Sums 2 and 12: 1 way each.")
        self.play(FadeIn(cap4), run_time=0.6)
        self.wait(5.5)

        self.play(FadeOut(Group(*self.mobjects)), run_time=0.5)
