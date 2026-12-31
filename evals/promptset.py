"""Load evals/prompts.yaml as a flat list of prompts, each with its split.

    python evals/promptset.py              # prompts per split, area and visual type
    python evals/promptset.py test_area    # that split as JSON lines
"""
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

import yaml

PROMPTS = Path(__file__).with_name("prompts.yaml")
SPLITS = ("train", "dev", "test_area", "test_visual", "test_both")
DEV_ONE_IN = 6


def split_of(id: str, area: str, visual: str, held_out: dict) -> str:
    new_area, new_visual = area in held_out["areas"], visual in held_out["visuals"]
    if new_area or new_visual:
        return "test_both" if new_area and new_visual else "test_area" if new_area else "test_visual"
    # By hash, so adding a prompt never moves another one between train and dev.
    return "dev" if int(hashlib.sha256(id.encode()).hexdigest(), 16) % DEV_ONE_IN == 0 else "train"


def load(split: str | None = None) -> list[dict]:
    if split is not None and split not in SPLITS:
        raise ValueError(f"unknown split {split!r}, expected one of {', '.join(SPLITS)}")
    data = yaml.safe_load(PROMPTS.read_text())
    items = [{"id": f"{topic}-{visual}", "area": area, "topic": topic, "visual": visual,
              "split": split_of(f"{topic}-{visual}", area, visual, data["held_out"]), "answers": [], **entry}
             for area, topics in data["areas"].items()
             for topic, visuals in topics.items()
             for visual, entry in visuals.items()]
    return [i for i in items if split in (None, i["split"])]


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for item in load(sys.argv[1]):
            print(json.dumps(item))
    else:
        for key in ("split", "area", "visual"):
            print(f"{key}: " + ", ".join(f"{k} {n}" for k, n in Counter(i[key] for i in load()).most_common()))
