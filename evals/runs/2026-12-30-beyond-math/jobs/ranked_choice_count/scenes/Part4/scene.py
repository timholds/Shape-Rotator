from manim import *

# ---------------------------------------------------------------- style guide
A_COL = "#58C4DD"   # Ana  = A = BLUE
B_COL = "#FF862F"   # Ben  = B = ORANGE
C_COL = "#83C167"   # Cal  = C = GREEN
DEAD_FILL = "#444444"
CARD_FILL = "#1E1E1E"

CAND_COL = {"A": A_COL, "B": B_COL, "C": C_COL}
NAMES = {"A": "Ana", "B": "Ben", "C": "Cal"}
COL_X = {"A": -4.2, "B": 0.0, "C": 4.2}
SLOT_Y = [-1.6, -0.85, -0.1, 0.65, 1.4]      # slot 1 .. slot 5
SQ_DX = (-0.75, 0.0, 0.75)                   # 1st, 2nd, 3rd choice

TITLE_Y = 3.4
CAPTION_Y = -3.3
LABEL_Y = -2.4
LINE_Y = 1.02

ELIMINATED = ("C",)

# The election: 4 x (A,B,C), 3 x (B,C,A), 2 x (C,B,A)
ELECTION = [("ABC", 4), ("BCA", 3), ("CBA", 2)]
TOTAL = sum(n for _, n in ELECTION)
MAJORITY = TOTAL // 2 + 1


def counts_for(order):
    """Highest-ranked candidate on the ballot that is still in the race."""
    for letter in order:
        if letter not in ELIMINATED:
            return letter
    raise ValueError(order)


def make_ballot(order, center):
    """Compact ballot card. Returns its parts so single squares can be animated."""
    card = RoundedRectangle(
        corner_radius=0.08, width=2.4, height=0.6,
        stroke_color=GREY_B, stroke_width=2,
        fill_color=CARD_FILL, fill_opacity=1,
    ).move_to(center)
    cells = {}
    for dx, letter in zip(SQ_DX, order):
        dead = letter in ELIMINATED
        sq = Square(
            side_length=0.42, stroke_width=0,
            fill_color=DEAD_FILL if dead else CAND_COL[letter], fill_opacity=1,
        ).move_to(card.get_center() + RIGHT * dx)
        lt = Text(letter, font_size=22, color=GREY_B if dead else BLACK, weight=BOLD)
        lt.move_to(sq.get_center())
        cells[letter] = VGroup(sq, lt)
    target = counts_for(order)
    outline = Square(
        side_length=0.42, stroke_color=WHITE, stroke_width=4, fill_opacity=0,
    ).move_to(cells[target][0].get_center())
    group = VGroup(card, *[cells[l] for l in order], outline)
    return {"group": group, "cells": cells, "outline": outline, "order": order}


def make_label(letter, count, count_color, eliminated=False):
    x = COL_X[letter]
    chip = Square(
        side_length=0.5, stroke_width=0,
        fill_color=DEAD_FILL if eliminated else CAND_COL[letter], fill_opacity=1,
    ).move_to([x - 0.95, LABEL_Y, 0])
    chip_lt = Text(letter, font_size=24, color=GREY_B if eliminated else BLACK)
    chip_lt.move_to(chip.get_center())
    name = Text(NAMES[letter], font_size=30,
                color=GREY_B if eliminated else CAND_COL[letter])
    name.move_to([x - 0.1, LABEL_Y, 0])
    cnt = Text(str(count), font_size=40, color=count_color)
    cnt.move_to([x + 0.9, LABEL_Y, 0])
    parts = [chip, chip_lt, name, cnt]
    if eliminated:
        strike = Line(name.get_left() + LEFT * 0.08, name.get_right() + RIGHT * 0.08,
                      color=GREY_B, stroke_width=3)
        parts.append(strike)
    return VGroup(*parts)


def make_caption(text, color=WHITE):
    cap = Text(text, font_size=30, color=color)
    if cap.width > 12.5:
        cap.scale_to_fit_width(12.5)
    cap.move_to([0, CAPTION_Y, 0])
    return cap


def pulse(mob, factor=1.3, run_time=1.0):
    """Scale up and back, keeping the object's own colours."""
    return mob.animate(rate_func=there_and_back, run_time=run_time).scale(factor)


class Part4(Scene):
    def construct(self):
        # ------------------------------------------------ the final count
        # Every ballot sits in the column of the candidate it counts for.
        stacks = {"A": [], "B": [], "C": []}
        for order, n in ELECTION:
            for _ in range(n):
                col = counts_for(order)
                slot = len(stacks[col])
                stacks[col].append(make_ballot(order, [COL_X[col], SLOT_Y[slot], 0]))
        ana, ben = stacks["A"], stacks["B"]
        counts = {k: len(v) for k, v in stacks.items()}
        assert counts == {"A": 4, "B": 5, "C": 0} and sum(counts.values()) == 9
        assert MAJORITY == 5 and counts["B"] >= MAJORITY > counts["A"]
        all_ballots = ana + ben

        line = DashedLine([-6.6, LINE_Y, 0], [6.6, LINE_Y, 0],
                          color=YELLOW, stroke_width=3)
        line_label = Text(f"{MAJORITY} to win", font_size=26, color=YELLOW)
        line_label.move_to([5.9, 1.35, 0])

        label_a = make_label("A", counts["A"], WHITE)
        label_b = make_label("B", counts["B"], YELLOW)
        label_c = make_label("C", counts["C"], GREY_B, eliminated=True)

        title = Text("Why did the round-1 leader lose?", font_size=40, color=WHITE)
        title.move_to([0, TITLE_Y, 0])
        cap1 = make_caption("Ana led round 1 with only 4 of 9 ballots.")

        # ------------------------------------------------ beat 1 (about 7 s)
        picture = ([line, line_label] + [b["group"] for b in all_ballots]
                   + [label_a, label_b, label_c, title])
        self.play(*[FadeIn(m) for m in picture], run_time=1.0)
        self.play(FadeIn(cap1), run_time=0.6)
        self.wait(5.0)

        # ------------------------------------------------ beat 2 (about 12 s)
        grey_cells = [b["cells"]["C"] for b in all_ballots]
        self.play(
            FadeOut(line), FadeOut(line_label), FadeOut(label_c),
            *[FadeOut(c) for c in grey_cells],
            run_time=1.0,
        )
        for b in all_ballots:
            b["group"].remove(b["cells"]["C"])   # A and B squares stay where they were
        self.wait(0.4)

        # Ana's four ballots: A is left of B on each.
        tag_a = Text("Ana above Ben", font_size=26, color=A_COL)
        tag_a.move_to([COL_X["A"], 1.4, 0])
        a_marks = [VGroup(b["cells"]["A"], b["outline"]) for b in ana]
        assert all(b["order"].index("A") < b["order"].index("B") for b in ana)
        self.play(FadeIn(tag_a), *[pulse(m) for m in a_marks], run_time=1.2)
        self.wait(1.6)

        # Ben's five ballots: B is left of A on each. Pulse bottom to top.
        tag_b = Text("Ben above Ana", font_size=26, color=B_COL)
        tag_b.move_to([COL_X["B"], 2.15, 0])
        b_marks = [VGroup(b["cells"]["B"], b["outline"]) for b in ben]
        assert all(b["order"].index("B") < b["order"].index("A") for b in ben)
        self.play(
            FadeIn(tag_b, run_time=0.8),
            LaggedStart(*[pulse(m, run_time=0.8) for m in b_marks], lag_ratio=0.35),
        )
        self.wait(1.2)

        cap2 = make_caption(
            f"Head to head, {len(ben)} of {TOTAL} voters prefer Ben.")
        self.play(FadeOut(cap1), run_time=0.4)
        self.play(FadeIn(cap2), run_time=0.6)
        self.wait(3.8)

        # ------------------------------------------------ beat 3 (about 15 s)
        leaving = ([b["group"] for b in all_ballots]
                   + [label_a, label_b, tag_a, tag_b, cap2, title])
        self.play(*[FadeOut(m) for m in leaving], run_time=1.0)

        title2 = Text("Ranked-choice voting in three steps", font_size=40, color=WHITE)
        title2.move_to([0, TITLE_Y, 0])
        self.play(FadeIn(title2), run_time=0.8)
        self.wait(1.0)

        step_texts = [
            "1. Count each ballot for its top remaining choice.",
            "2. More than half? That candidate wins.",
            "3. If not, drop last place and count again.",
        ]
        for txt, y in zip(step_texts, (1.5, 0.5, -0.5)):
            step = Text(txt, font_size=30, color=WHITE)
            if step.width > 11.5:
                step.scale_to_fit_width(11.5)
            step.move_to([0, y, 0])
            # same baseline rule for all three lines: centre the leading digit on y
            step.shift(UP * (y - step[0].get_center()[1]))
            step.shift(RIGHT * (-5.0 - step.get_left()[0]))
            self.play(FadeIn(step, shift=RIGHT * 0.4), run_time=0.8)
            self.wait(2.7)

        # ------------------------------------------------ beat 4 (about 6 s)
        cap3 = make_caption(
            "Leading round 1 is not enough. You need more than half.", color=YELLOW)
        self.play(FadeIn(cap3), run_time=0.8)
        self.wait(5.2)
