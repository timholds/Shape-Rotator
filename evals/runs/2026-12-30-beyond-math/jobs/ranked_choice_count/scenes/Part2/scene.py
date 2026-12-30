from manim import *

# ---------------------------------------------------------------- style guide
ANA_COL = "#58C4DD"   # BLUE
BEN_COL = "#FF862F"   # ORANGE
CAL_COL = "#83C167"   # GREEN
CARD_FILL = "#1E1E1E"

CAND = {"A": ("Ana", ANA_COL), "B": ("Ben", BEN_COL), "C": ("Cal", CAL_COL)}
COL_X = {"A": -4.2, "B": 0.0, "C": 4.2}
SLOT_Y = [-1.6, -0.85, -0.1, 0.65, 1.4]

TITLE_Y = 3.4
CAPTION_Y = -3.3
LABEL_Y = -2.4
LINE_Y = 1.02

N_BALLOTS = 9


def make_ballot(order):
    """Compact ballot card: three squares, 1st choice on the left."""
    card = RoundedRectangle(
        width=2.4,
        height=0.6,
        corner_radius=0.08,
        stroke_color=GREY_B,
        stroke_width=2,
        fill_color=CARD_FILL,
        fill_opacity=1,
    )
    squares = VGroup()
    letters = VGroup()
    for dx, ch in zip((-0.75, 0.0, 0.75), order):
        sq = Square(
            side_length=0.42,
            stroke_width=0,
            fill_color=CAND[ch][1],
            fill_opacity=1,
        ).move_to([dx, 0, 0])
        lt = Text(ch, font_size=22, color=BLACK, weight=BOLD).move_to(sq.get_center())
        squares.add(sq)
        letters.add(lt)
    # the choice the ballot currently counts for: its 1st choice (left square)
    outline = Square(
        side_length=0.42, stroke_color=WHITE, stroke_width=4, fill_opacity=0
    ).move_to(squares[0].get_center())
    ballot = VGroup(card, squares, letters, outline)
    ballot.order = order
    return ballot


def column_label(ch):
    name, col = CAND[ch]
    x = COL_X[ch]
    chip = Square(
        side_length=0.5, stroke_width=0, fill_color=col, fill_opacity=1
    ).move_to([x - 0.95, LABEL_Y, 0])
    chip_letter = Text(ch, font_size=24, color=BLACK).move_to(chip.get_center())
    name_text = Text(name, font_size=30, color=col).move_to([x - 0.1, LABEL_Y, 0])
    return VGroup(chip, chip_letter, name_text)


def count_text(ch, n):
    return Text(str(n), font_size=40, color=WHITE).move_to(
        [COL_X[ch] + 0.9, LABEL_Y, 0]
    )


def caption(words):
    t = Text(words, font_size=30, color=WHITE)
    if t.width > 12.5:
        t.scale_to_fit_width(12.5)
    t.move_to([0, CAPTION_Y, 0])
    return t


class Part2(Scene):
    def swap_caption(self, old, new):
        self.play(FadeOut(old), run_time=0.3)
        self.play(FadeIn(new), run_time=0.4)

    def construct(self):
        # ------------------------------------------------------------ data
        grid_orders = [
            ["ABC", "BCA", "ABC"],
            ["BCA", "CBA", "ABC"],
            ["ABC", "CBA", "BCA"],
        ]
        grid_xs = [-2.8, 0.0, 2.8]
        grid_ys = [1.8, 0.9, 0.0]
        flat = [o for row in grid_orders for o in row]
        assert len(flat) == N_BALLOTS
        assert (flat.count("ABC"), flat.count("BCA"), flat.count("CBA")) == (4, 3, 2)

        # ------------------------------------------- beat 1: the nine ballots
        title = Text("Round 1: count first choices", font_size=40, color=WHITE)
        title.move_to([0, TITLE_Y, 0])
        labels = {ch: column_label(ch) for ch in "ABC"}
        counts = {ch: count_text(ch, 0) for ch in "ABC"}

        grid = {}
        for r in range(3):
            for c in range(3):
                grid[(r, c)] = make_ballot(grid_orders[r][c]).move_to(
                    [grid_xs[c], grid_ys[r], 0]
                )

        first = grid[(1, 1)]  # the C, B, A ballot handed over by scene 1
        assert first.order == "CBA"
        self.play(
            FadeIn(title),
            *[FadeIn(labels[ch]) for ch in "ABC"],
            *[FadeIn(counts[ch]) for ch in "ABC"],
            FadeIn(first),
            run_time=1.0,
        )
        others = [grid[(r, c)] for r in range(3) for c in range(3) if (r, c) != (1, 1)]
        # eight ballots, 0.2 s apart (each fade lasts 0.4 s)
        self.play(
            LaggedStart(*[FadeIn(b) for b in others], lag_ratio=0.5),
            run_time=1.8,
        )
        cap = caption("Nine voters, nine ranked ballots.")
        self.play(FadeIn(cap), run_time=0.5)
        self.wait(2.3)

        # ------------------------------------- beat 2: sort by first choice
        new_cap = caption("Sort the ballots by 1st choice.")
        self.swap_caption(cap, new_cap)
        cap = new_cap
        self.wait(0.6)

        # One group at a time.  A column slot is only filled once the grid
        # ballot that sits in the same place has already left, so no two
        # ballots ever rest on top of each other.
        sort_plan = [
            ("C", [(2, 1), (1, 1)]),
            ("B", [(2, 2), (1, 0), (0, 1)]),
            ("A", [(2, 0), (0, 0), (1, 2), (0, 2)]),
        ]
        stacks = {ch: [] for ch in "ABC"}
        for ch, keys in sort_plan:
            for slot, key in enumerate(keys):
                ballot = grid[key]
                assert ballot.order[0] == ch
                self.bring_to_front(ballot)
                self.play(
                    ballot.animate.move_to([COL_X[ch], SLOT_Y[slot], 0]),
                    run_time=0.7,
                )
                stacks[ch].append(ballot)
                # the count changes at the moment the ballot lands
                new_count = count_text(ch, len(stacks[ch]))
                self.remove(counts[ch])
                self.add(new_count)
                counts[ch] = new_count
                self.play(
                    new_count.animate(rate_func=there_and_back).scale(1.3),
                    run_time=0.2,
                )
            self.wait(0.3)

        tally = {ch: len(stacks[ch]) for ch in "ABC"}
        assert tally == {"A": 4, "B": 3, "C": 2}
        assert sum(tally.values()) == N_BALLOTS

        # --------------------------------------- beat 3: Ana has the most
        leader = max(tally, key=tally.get)
        assert leader == "A"
        new_cap = caption(
            f"Ana has the most first choices: {tally['A']} of {N_BALLOTS}."
        )
        self.swap_caption(cap, new_cap)
        cap = new_cap
        self.wait(0.4)
        stack_centre = VGroup(*stacks["A"]).get_center()
        self.play(
            *[
                b.animate(rate_func=there_and_back).scale(1.1, about_point=stack_centre)
                for b in stacks["A"]
            ],
            counts["A"].animate(rate_func=there_and_back).scale(1.1),
            run_time=1.0,
        )
        self.wait(3.0)

        # ------------------------------------------- beat 4: the majority
        half = N_BALLOTS / 2              # 4.5
        need = int(np.floor(half)) + 1    # more than half: 5
        assert half == 4.5 and need == 5

        line = DashedLine(
            [-6.6, LINE_Y, 0], [6.6, LINE_Y, 0], color=YELLOW, stroke_width=3
        )
        line.set_z_index(-1)  # ballot cards are drawn in front of the line
        self.play(Create(line, rate_func=linear), run_time=1.2)

        formula = MathTex(
            r"\frac{%d}{2} = %s" % (N_BALLOTS, f"{half:g}"),
            font_size=45,
            color=YELLOW,
        ).move_to([0, 2.4, 0])
        new_cap = caption(
            f"To win, you need more than half: {need} of {N_BALLOTS}."
        )
        self.play(FadeOut(cap), run_time=0.3)
        self.play(FadeIn(formula), FadeIn(new_cap), run_time=0.6)
        cap = new_cap
        self.wait(4.0)

        line_label = Text(f"{need} to win", font_size=26, color=YELLOW)
        line_label.move_to([5.9, 1.35, 0])
        self.play(ReplacementTransform(formula, line_label), run_time=1.2)
        self.wait(0.8)

        # ------------------------------------------ beat 5: no winner yet
        assert tally["A"] < need
        new_cap = caption(f"Ana has only {tally['A']}. No winner yet.")
        self.swap_caption(cap, new_cap)
        cap = new_cap
        self.play(
            counts["A"].animate.set_color(RED),
            line.animate.set_stroke(width=7),
            run_time=0.35,
        )
        self.wait(0.3)
        self.play(
            counts["A"].animate.set_color(WHITE),
            line.animate.set_stroke(width=3),
            run_time=0.35,
        )
        self.wait(3.8)
