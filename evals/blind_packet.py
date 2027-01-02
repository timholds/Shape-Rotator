"""Build a blind grading packet: each prompt's versions under shuffled labels.

For every prompt directory in RUN_DIR that has all the named arms rendered (the video at
RUN_DIR/<prompt>/<arm>/render/<Scene>/<Scene>.mp4), this writes to RUN_DIR/blind/:

  <prompt>/X.mp4, Y.mp4, ...  the arms' videos, shuffled per prompt
  grades.yaml                  the sheet to fill in: rubric per video, layout score, ranking
  GRADING.md                   instructions for the grader
  key.json                     which label is which arm: do not open until grading is done
  key.sha256                   the key's hash, to quote in the run's report, so the key cannot
                               be changed after grading without it showing

The videos are copies of git-ignored renders; re-run this to rebuild them. The same seed gives
the same labels.

Usage:
  python evals/blind_packet.py RUN_DIR --arms baseline report report_sheet [--seed N]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import shutil
from pathlib import Path

import yaml

BENCHMARK = Path(__file__).parent / "benchmark.yaml"
LABELS = "XYZWVU"

GRADING = """\
# Blind grading

Each folder holds one prompt's videos, labelled {labels} in an order shuffled per prompt.
They differ only in layout fixes, so watch for what you would notice as a viewer.

1. Watch each video. In `grades.yaml`, give each rubric item `met`, `partial` or `missed`, and a
   `layout` score from 1 (defects that get in the way) to 5 (nothing to fix).
2. Rank the videos of each prompt, best first.
3. Only then open `key.json`. Its hash is in the run's report, so it cannot have changed.

The prompts and rubrics are in `evals/benchmark.yaml`.
"""


def build(run_dir: Path, arms: list[str], seed: int = 0) -> dict[str, dict[str, str]]:
    """Write the packet and return the key: {prompt: {label: arm}}."""
    if len(arms) > len(LABELS):
        raise SystemExit(f"at most {len(LABELS)} arms")
    rubrics = {p["id"]: p.get("rubric") or [] for p in yaml.safe_load(BENCHMARK.read_text())["prompts"]}
    out = run_dir / "blind"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir()

    key: dict[str, dict[str, str]] = {}
    for prompt_dir in sorted(p for p in run_dir.iterdir() if p.is_dir() and p != out):
        videos = {arm: sorted((prompt_dir / arm / "render").glob("*/*.mp4")) for arm in arms}
        if not all(len(v) == 1 for v in videos.values()):
            continue  # not a prompt directory, or an arm has no single rendered video
        order = list(arms)
        random.Random(f"{seed}:{prompt_dir.name}").shuffle(order)
        key[prompt_dir.name] = {}
        (out / prompt_dir.name).mkdir()
        for label, arm in zip(LABELS, order):
            shutil.copy2(videos[arm][0], out / prompt_dir.name / f"{label}.mp4")
            key[prompt_dir.name][label] = arm
    if not key:
        raise SystemExit(f"no prompt in {run_dir} has all of {arms} rendered")

    key_text = json.dumps(key, indent=2, sort_keys=True) + "\n"
    (out / "key.json").write_text(key_text)
    (out / "key.sha256").write_text(hashlib.sha256(key_text.encode()).hexdigest() + "  key.json\n")
    (out / "GRADING.md").write_text(GRADING.format(labels=", ".join(LABELS[:len(arms)])))
    (out / "grades.yaml").write_text(_grade_sheet(key, rubrics))
    return key


def _grade_sheet(key: dict[str, dict[str, str]], rubrics: dict[str, list[str]]) -> str:
    lines = ["# rubric: met | partial | missed, one per item in order.  layout: 1 (in the way) to 5 (clean).",
             "# ranking: labels, best first."]
    for prompt, labels in key.items():
        items = rubrics.get(prompt, [])
        lines.append(f"{prompt}:")
        lines.append("  rubric_items:" + ("" if items else " []"))
        lines += [f"    - {json.dumps(item)}" for item in items]  # a JSON string is a valid YAML scalar
        lines.append("  videos:")
        for label in labels:
            lines.append(f"    {label}: {{rubric: [{', '.join(['null'] * len(items))}], layout: null, notes: \"\"}}")
        lines.append("  ranking: []")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("run_dir", type=Path)
    parser.add_argument("--arms", nargs="+", required=True)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args(argv)
    key = build(args.run_dir, args.arms, args.seed)
    print(f"{args.run_dir / 'blind'}: {len(key)} prompts, {len(args.arms)} videos each")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
