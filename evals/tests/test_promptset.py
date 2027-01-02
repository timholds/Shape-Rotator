"""The prompt set is well formed, its answers are computable, and its splits do not leak."""
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import onscreen  # noqa: E402
import promptset  # noqa: E402
import verify  # noqa: E402

ITEMS = promptset.load()


def test_ids_are_unique_and_every_split_is_used():
    assert len({i["id"] for i in ITEMS}) == len(ITEMS)
    assert {i["split"] for i in ITEMS} == set(promptset.SPLITS)


def test_nothing_held_out_reaches_train_or_dev():
    held = {"areas": {"number_theory", "physics"}, "visuals": {"process", "space3d"}}
    for i in ITEMS:
        if i["split"] in ("train", "dev"):
            assert i["area"] not in held["areas"] and i["visual"] not in held["visuals"]


@pytest.mark.parametrize("item", ITEMS, ids=lambda i: i["id"])
def test_item(item):
    assert item["prompt"].strip() and len(item["rubric"]) == 2
    assert all(isinstance(r, str) and r.count("(") == r.count(")") for r in item["rubric"])
    given = {float(n) for n in re.findall(r"\d+(?:\.\d+)?", item["prompt"])}
    values = verify.answer_values(item["answers"])
    for v in values:
        assert abs(v) not in given, "the prompt gives the answer away"
    # A small whole number turns up on any axis, so an answer that is one proves nothing.
    assert not values or any(v != int(v) or abs(v) > 10 for v in values)
    # Written out to three significant digits, every answer is recognised on screen.
    for v in values:
        assert onscreen.shows(f"x = {float(f'{v:.3g}') if abs(v) < 100 else round(v):g}", v), v
