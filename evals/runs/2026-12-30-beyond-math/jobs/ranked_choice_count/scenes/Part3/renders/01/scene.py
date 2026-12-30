from manim import *

# ---------------------------------------------------------------------------
# Style guide constants (shared by all four scenes)
# ---------------------------------------------------------------------------
ANA_BLUE = "#58C4DD"
BEN_ORANGE = "#FF862F"
CAL_GREEN = "#83C167"
ELIM_FILL = "#444444"
CARD_FILL = "#1E1E1E"

CAND_COLOR = {"A": ANA_BLUE, "B": BEN_ORANGE, "C": CAL_GREEN}
CAND_NAME = {"A": "Ana", "B": "Ben", "C": "Cal"}
COL_X = {"A": -4.2, "B": 0.0, "C": 4.2}
SLOT_Y = [-1.6, -0.85, -0.1, 0.65, 1.4]   # slot 1 .. slot 5
SQUARE_DX = [-0.75, 0.0, 0.75]            # 1st, 2nd, 3rd choice
LABEL_Y = -2.4
TITLE_Y = 3.4
CAPTION_Y = -3.3
LINE_Y = 1.02

# The election: 4 ballots A,B,C; 3 ballots B,C,A; 2 ballots C,B,A.
ELECTION = {"A": ("ABC", 4), "B": ("BCA", 3), "C": ("CBA", 2)}
assert sum(n for _, n in ELECTION.values()) == 9


class Ballot:
    """Compact ballot card: three coloured squares, one white outline."""

    def __init__(self, order, x, y):
        self.order = order
        self.card = RoundedRectangle(
            width=2.4,
            height=0.6,
            corner_radius=0.08,
            stroke_color=GREY_B,
            stroke_width=2,
            fill_color=CARD_FILL,
            fill_opacity=1,
        )
        self.squares = VGroup()
        self.letters = VGroup()
        for dx, letter in zip(SQUARE_DX, order):
            sq = Square(
                side_length=0.42,
                stroke_width=0,
                fill_color=CAND_COLOR[letter],
                fill_opacity=1,
            )
            sq.move_to([dx, 0, 0])
            tx = Text(letter, font_size=22, color=BLACK, weight=BOLD)
            tx.move_to(sq.get_center())
            self.squares.add(sq)
            self.letters.add(tx)
        # the choice the ballot currently counts for: 1st choice to begin with
        self.outline = Square(
            side_length=0.42, stroke_color=WHITE, stroke_width=4, fill_opacity=0
        )
        self.outline.move_to(self.squares[0].get_center())
        self.mob = VGroup(self.card, self.squares, self.letters, self.outline)
        self.mob.shift([x, y, 0])

    def index_of(self, letter):
        return self.order.index(letter)


class ColumnLabel:
    """Chip + name + running count under a column."""

    def __init__(self, letter, count):
        x = COL_X[letter]
        self.chip = Square(
            side_length=0.5,
            stroke_width=0,
            fill_color=CAND_COLOR[letter],
            fill_opacity=1,
        ).move_to([x - 0.95, LABEL_Y, 0])
        self.chip_letter = Text(letter, font_size=24, color=BLACK).move_to(
            self.chip.get_center()
        )
        self.name = Text(
            CAND_NAME[letter], font_size=30, color=CAND_COLOR[letter]
        ).move_to([x - 0.1, LABEL_Y, 0])
        self.count_pos = [x + 0.9, LABEL_Y, 0]
        self.count = self.make_count(count)
        self.mob = VGroup(self.chip, self.chip_letter, self.name, self.count)

    def make_count(self, value, color=WHITE):
        return Text(str(value), font_size=40, color=color).move_to(self.count_pos)


def make_caption(text, color=WHITE):
    cap = Text(text, font_size=30, color=color)
    if cap.width > 12.5:
        cap.scale_to_fit_width(12.5)
    cap.move_to([0, CAPTION_Y, 0])
    return cap


class Part3(Scene):
    def swap_caption(self, old, text):
        new = make_caption(text)
        self.play(FadeOut(old), run_time=0.4)
        self.play(FadeIn(new), run_time=0.5)
        return new

    def construct(self):
        # ------------------------------------------------------------------
        # Beat 1: the end picture of scene 2, under a new title and caption
        # ------------------------------------------------------------------
        line = DashedLine(
            [-6.6, LINE_Y, 0], [6.6, LINE_Y, 0], color=YELLOW, stroke_width=3
        )
        line_label = Text("5 to win", font_size=26, color=YELLOW).move_to(
            [5.9, 1.35, 0]
        )

        stacks = {}
        for letter, (order, n) in ELECTION.items():
            stacks[letter] = [
                Ballot(order, COL_X[letter], SLOT_Y[i]) for i in range(n)
            ]
        ana, ben, cal = stacks["A"], stacks["B"], stacks["C"]

        # running counts, computed from the stacks
        counts = {k: len(v) for k, v in stacks.items()}
        assert counts == {"A": 4, "B": 3, "C": 2}
        labels = {k: ColumnLabel(k, counts[k]) for k in "ABC"}

        # the picture carried over from scene 2 is there from the first frame,
        # with the ballot cards in front of the majority line
        self.add(line, line_label)
        self.add(*[b.mob for b in ana + ben + cal])
        self.add(*[labels[k].mob for k in "ABC"])

        title = Text(
            "Round 2: eliminate last place", font_size=40, color=WHITE
        ).move_to([0, TITLE_Y, 0])
        caption = make_caption("No majority, so the count goes on.")
        self.play(FadeIn(title), FadeIn(caption), run_time=1.0)
        self.wait(4.5)

        # ------------------------------------------------------------------
        # Beat 2: Cal is last, Cal is eliminated
        # ------------------------------------------------------------------
        last = min(counts, key=counts.get)
        assert last == "C"
        self.play(
            *[b.mob.animate(rate_func=there_and_back).scale(1.15) for b in cal],
            run_time=1.0,
        )
        caption = self.swap_caption(
            caption, "Cal is last with 2. Cal is eliminated."
        )
        self.wait(1.0)

        cal_label = labels["C"]
        self.play(
            cal_label.chip.animate.set_fill(ELIM_FILL),
            cal_label.chip_letter.animate.set_color(GREY_B),
            cal_label.name.animate.set_color(GREY_B),
            run_time=0.8,
        )
        strike = Line(
            cal_label.name.get_left() + LEFT * 0.08,
            cal_label.name.get_right() + RIGHT * 0.08,
            color=GREY_B,
            stroke_width=3,
        )
        self.play(Create(strike), run_time=0.5)
        self.wait(2.8)

        # ------------------------------------------------------------------
        # Beat 3: the C square turns grey on all nine ballots
        # ------------------------------------------------------------------
        grey_anims = []
        for b in ana + ben + cal:
            i = b.index_of("C")
            grey_anims.append(b.squares[i].animate.set_fill(ELIM_FILL))
            grey_anims.append(b.letters[i].animate.set_color(GREY_B))
        self.play(*grey_anims, run_time=1.0)
        caption = self.swap_caption(caption, "Cal's ballots are not thrown away.")
        self.wait(4.0)

        # ------------------------------------------------------------------
        # Beat 4: Cal's ballots count for their next choice, Ben
        # ------------------------------------------------------------------
        caption = self.swap_caption(
            caption, "Each counts for its next choice: Ben."
        )
        self.wait(1.3)

        # next choice still in the race on a C,B,A ballot: the middle square, B
        next_idx = {}
        for b in cal:
            remaining = [i for i, c in enumerate(b.order) if c != "C"]
            next_idx[b] = remaining[0]
            assert b.order[next_idx[b]] == "B"
        self.play(
            *[
                b.outline.animate.move_to(b.squares[next_idx[b]].get_center())
                for b in cal
            ],
            run_time=1.0,
        )
        self.wait(0.6)

        ben_label = labels["B"]
        # upper ballot first -> slot 4, then the lower one -> slot 5
        moves = [(cal[1], 3, PI / 2, 1.1), (cal[0], 4, 2 * PI / 3, 1.2)]
        for k, (b, slot, arc, rt) in enumerate(moves):
            self.play(
                b.mob.animate(path_arc=arc).move_to([COL_X["B"], SLOT_Y[slot], 0]),
                run_time=rt,
            )
            counts["B"] += 1
            counts["C"] -= 1
            ben.append(b)
            cal_color = WHITE if counts["C"] > 0 else GREY_B
            self.play(
                Transform(ben_label.count, ben_label.make_count(counts["B"])),
                Transform(
                    cal_label.count,
                    cal_label.make_count(counts["C"], color=cal_color),
                ),
                run_time=0.25,
            )
            self.wait(0.4 if k == 0 else 2.4)

        assert counts == {"A": 4, "B": 5, "C": 0}
        assert sum(counts.values()) == 9

        # ------------------------------------------------------------------
        # Beat 5: Ben now has 3 + 2 = 5 ballots
        # ------------------------------------------------------------------
        caption = self.swap_caption(caption, "Ben now has 3 + 2 = 5 ballots.")
        self.wait(0.8)
        self.play(
            *[
                b.mob.animate(rate_func=there_and_back).scale(1.15)
                for b in ben[3:]
            ],
            run_time=1.0,
        )
        self.wait(2.3)

        # ------------------------------------------------------------------
        # Beat 6: Ben wins
        # ------------------------------------------------------------------
        self.play(ben_label.count.animate.set_color(YELLOW), run_time=0.5)
        win_box = Rectangle(
            width=2.7, height=3.9, stroke_color=YELLOW, stroke_width=4
        ).move_to([0, -0.1, 0])   # x from -1.35 to 1.35, y from -2.05 to 1.85
        self.play(Create(win_box), run_time=1.0)
        winner = Text("WINNER", font_size=30, color=YELLOW).move_to([0, 2.3, 0])
        self.play(FadeIn(winner), run_time=0.6)
        caption = self.swap_caption(caption, "Round 2: Ben 5, Ana 4. Ben wins.")
        self.wait(5.0)
