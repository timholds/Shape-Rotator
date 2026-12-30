from manim import *

# ---- Style guide ---------------------------------------------------------
ANA_BLUE = "#58C4DD"
BEN_ORANGE = "#FF862F"
CAL_GREEN = "#83C167"
CARD_FILL = "#1E1E1E"

COLOUR = {"A": ANA_BLUE, "B": BEN_ORANGE, "C": CAL_GREEN}
NAME = {"A": "Ana", "B": "Ben", "C": "Cal"}
COLUMN_X = {"A": -4.2, "B": 0.0, "C": 4.2}

TITLE_Y = 3.4
CAPTION_Y = -3.3
LABEL_Y = -2.4
RANK_LABEL_Y = 2.0
BALLOT_CENTRE = np.array([0.0, 0.9, 0.0])

# Compact ballot card (used in every scene) and the big one shown here.
CARD_W, CARD_H, CARD_R = 2.4, 0.6, 0.08
SQUARE_SIDE = 0.42
SQUARE_OFFSETS = [-0.75, 0.0, 0.75]
LETTER_SIZE = 22
BIG = 2.5            # big ballot = compact card scaled x2.5
SHRINK = 1 / BIG     # 0.4, back to the compact size

# The example ballot, left to right: 1st, 2nd, 3rd choice.
EXAMPLE_BALLOT = ["C", "B", "A"]
RANK_WORDS = ["1st", "2nd", "3rd"]


def make_caption(words):
    cap = Text(words, font_size=30, color=WHITE)
    if cap.width > 12.5:
        cap.scale_to_fit_width(12.5)
    cap.move_to([0, CAPTION_Y, 0])
    return cap


def make_chip(letter):
    square = Square(
        side_length=0.5,
        stroke_width=0,
        fill_color=COLOUR[letter],
        fill_opacity=1,
    )
    mark = Text(letter, font_size=24, color=BLACK)
    mark.move_to(square)
    chip = VGroup(square, mark)
    chip.move_to([COLUMN_X[letter] - 0.95, LABEL_Y, 0])
    return chip


def make_name(letter):
    name = Text(NAME[letter], font_size=30, color=COLOUR[letter])
    name.move_to([COLUMN_X[letter] - 0.1, LABEL_Y, 0])
    return name


class Part1(Scene):
    def swap_caption(self, old, new):
        self.play(FadeOut(old), run_time=0.4)
        self.play(FadeIn(new), run_time=0.6)

    def construct(self):
        # ---- Beat 1: title, the three candidates, the setup -------------
        title = Text("Ranked-choice voting", font_size=40, color=WHITE)
        title.move_to([0, TITLE_Y, 0])
        self.play(FadeIn(title), run_time=1.0)
        self.wait(0.5)

        chips = {k: make_chip(k) for k in "ABC"}
        names = {k: make_name(k) for k in "ABC"}
        for k in "ABC":
            self.play(
                FadeIn(chips[k], scale=0.5),
                FadeIn(names[k]),
                run_time=0.6,
            )
            self.wait(0.15)

        cap1 = make_caption("A small election: 3 candidates, 9 voters.")
        self.play(FadeIn(cap1), run_time=0.6)
        self.wait(3.2)

        # ---- Beat 2: a blank ballot, filled in by one voter -------------
        card = RoundedRectangle(
            width=CARD_W * BIG,
            height=CARD_H * BIG,
            corner_radius=CARD_R * BIG,
            stroke_color=GREY_B,
            stroke_width=4,
            fill_color=CARD_FILL,
            fill_opacity=1,
        ).move_to(BALLOT_CENTRE)

        slots = VGroup()
        letters = VGroup()
        for letter, dx in zip(EXAMPLE_BALLOT, SQUARE_OFFSETS):
            slot = Square(
                side_length=SQUARE_SIDE * BIG,
                stroke_color=GREY_B,
                stroke_width=3,
                fill_color=COLOUR[letter],
                fill_opacity=0,
            ).move_to(BALLOT_CENTRE + RIGHT * dx * BIG)
            mark = Text(
                letter,
                font_size=LETTER_SIZE * BIG,
                color=BLACK,
                weight=BOLD,
            ).move_to(slot)
            slots.add(slot)
            letters.add(mark)

        rank_labels = VGroup()
        for word, dx in zip(RANK_WORDS, SQUARE_OFFSETS):
            lab = Text(word, font_size=26, color=GREY_B)
            lab.move_to([dx * BIG, RANK_LABEL_Y, 0])
            rank_labels.add(lab)
        for lab in rank_labels:
            lab.align_to(rank_labels[0], DOWN)

        self.play(FadeIn(card), FadeIn(slots), run_time=1.0)
        self.play(
            LaggedStart(
                *[FadeIn(lab, shift=DOWN * 0.15) for lab in rank_labels],
                lag_ratio=0.3,
            ),
            run_time=0.9,
        )

        cap2 = make_caption("Each voter ranks them: 1st, 2nd, 3rd choice.")
        self.swap_caption(cap1, cap2)
        self.wait(2.5)

        for i, letter in enumerate(EXAMPLE_BALLOT):
            self.play(
                slots[i].animate.set_fill(COLOUR[letter], opacity=1).set_stroke(width=0),
                FadeIn(letters[i], scale=0.6),
                chips[letter].animate(rate_func=there_and_back).scale(1.3),
                run_time=0.7,
            )
            self.wait(0.3)
        self.wait(1.0)

        # ---- Beat 3: the ballot counts for its 1st choice ---------------
        outline = Square(
            side_length=SQUARE_SIDE * BIG,
            stroke_color=WHITE,
            stroke_width=8,
            fill_opacity=0,
        ).move_to(slots[0])
        self.play(Create(outline), run_time=0.8)
        self.wait(0.3)

        cap3 = make_caption("A ballot counts for its 1st choice. The rest are backups.")
        self.swap_caption(cap2, cap3)
        self.wait(3.8)

        # Shrink to the compact card (2.4 x 0.6), still centred at (0, 0.9).
        self.play(
            FadeOut(rank_labels),
            card.animate.scale(SHRINK, about_point=BALLOT_CENTRE).set_stroke(width=2),
            slots.animate.scale(SHRINK, about_point=BALLOT_CENTRE),
            letters.animate.scale(SHRINK, about_point=BALLOT_CENTRE),
            outline.animate.scale(SHRINK, about_point=BALLOT_CENTRE).set_stroke(width=4),
            run_time=1.2,
        )
        self.wait(2.5)
