"""Summarise an eval run as a markdown table.

Combines the automatic numbers in each scene's report.json (written by render_check.py) with
the attempts, rubric grades and unflagged defects recorded by hand in the run's run.yaml. A prompt
entry is either one version (render, attempts, rubric, unflagged_defects) or `arms:`, a mapping of
arm name to such an entry.

Usage:  python evals/summarize_run.py evals/runs/<run>
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import yaml

GRADE = {"met": 1.0, "partial": 0.5, "missed": 0.0}


def flagged_share(report: dict) -> float:
    """Share of the video whose end-of-play state has a flagged defect (tiny text excluded).

    A keyframe is the state at the end of one play; it is counted until the next keyframe, so a
    defect is charged for the following animation too. An approximation, at keyframe resolution.
    """
    keyframes, duration = report["keyframes"], report["duration_s"]
    if not keyframes or duration <= 0:
        return 0.0
    bad = 0.0
    for i, kf in enumerate(keyframes):
        end = keyframes[i + 1]["t"] if i + 1 < len(keyframes) else duration
        if any(kind != "tiny_text" for kind in kf["findings"]):
            bad += end - kf["t"]
    return bad / duration


def row(name: str, entry: dict, run_dir: Path) -> dict:
    reports = [json.loads(p.read_text()) for p in (run_dir / entry["render"]).glob("*/report.json")]
    if len(reports) != 1:
        raise SystemExit(f"{name}: expected one scene report under {entry['render']}, found {len(reports)}")
    r = reports[0]
    grades = [GRADE[g] for g, _ in entry.get("rubric", [])]
    return {
        "name": name,
        "attempts": len(entry["attempts"]) if "attempts" in entry else None,
        "status": r["status"],
        "video_s": r["duration_s"],
        "wall_s": r["render_wall_s"],
        "offframe": r["counts"]["text_offframe"],
        "overlap": r["counts"]["text_overlap"],
        "share": flagged_share(r),
        "unflagged": len(entry.get("unflagged_defects", [])),
        "rubric": (sum(grades), len(grades)) if grades else None,
    }


def table(rows: list[dict]) -> str:
    head = ("| prompt | attempts | video (s) | render (s) | text off-frame | text overlap "
            "| video with a flagged defect | defects not flagged | rubric |")
    lines = [head, "|" + "---|" * (head.count("|") - 1)]
    for r in rows:
        rubric = f"{r['rubric'][0]:g} / {r['rubric'][1]}" if r["rubric"] else "n/a"
        attempts = str(r["attempts"]) if r["attempts"] is not None else "-"
        lines.append(f"| {r['name']} | {attempts} | {r['video_s']:.0f} | {r['wall_s']:.0f} | {r['offframe']} "
                     f"| {r['overlap']} | {r['share']:.0%} | {r['unflagged']} | {rubric} |")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("run_dir", type=Path)
    args = parser.parse_args(argv)
    spec = yaml.safe_load((args.run_dir / "run.yaml").read_text())
    for section in ("prompts", "references"):
        if section in spec:
            print(f"### {section}\n")
            print(table([row(name, entry, args.run_dir) for name, entry in _entries(spec[section])]))
            print()


def _entries(section: dict) -> list[tuple[str, dict]]:
    """(row name, entry) pairs; a prompt with `arms:` gives one row per arm, named 'prompt · arm'."""
    out = []
    for name, entry in section.items():
        if "arms" in entry:
            out += [(f"{name} · {arm}", sub) for arm, sub in entry["arms"].items()]
        else:
            out.append((name, entry))
    return out


if __name__ == "__main__":
    main()
