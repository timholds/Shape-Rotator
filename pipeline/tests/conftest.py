from __future__ import annotations

import copy

import pytest

BOARD = {
    "title": "A test video",
    "audience": "anyone",
    "big_idea": "Two words follow one another.",
    "style_guide": "white text on black; captions at y = -3.3, size 30",
    "scenes": [
        {"title": "First word", "goal": "see the first word",
         "beats": [{"visual": "the word Hello fades in at the centre", "on_screen_text": ["Hello"], "seconds": 12}],
         "must_be_correct": [], "hands_off": "the frame fades to black"},
        {"title": "Second word", "goal": "see the second word",
         "beats": [{"visual": "the word World fades in at the centre", "on_screen_text": ["World"], "seconds": 12}],
         "must_be_correct": [], "hands_off": "end of the video"},
    ],
}

# A scene that renders in a few seconds and that the layout checker finds nothing wrong with.
CLEAN_SCENE = '''from manim import *


class {name}(Scene):
    def construct(self):
        word = Text("{word}", font_size=48)
        self.play(FadeIn(word))
        self.wait(1.5)  # ends holding its picture, as scene.md asks
'''


@pytest.fixture
def board_dict() -> dict:
    return copy.deepcopy(BOARD)
