"""EVAL TOOLING: the measures PLAN.md adds for this run, read from the finished jobs.

  python evals/runs/2026-12-30-beyond-math/measure.py JOBS_DIR [--json OUT.json]

For each scene it prints:
  - its renders, and the tiny_text warnings on the first successful render and on the final one;
  - every issue of the round-1 critique and of the audit, with its severity and category;
  - which of those issues say something is absent ("never appears", "missing", ...). The words only pick the
    candidates out: whether each claim is true is judged by hand against the video and the text timeline.

It measures nothing that needs judgement, and changes nothing.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

SERIOUS = ("blocker", "major")
# An issue that claims something is not on screen. Deliberately wide: a false match costs one look by hand.
ABSENCE = re.compile(
    r"\b(never (appears?|shows?|shown|drawn|visible|comes?)|(is|are|was|were) (missing|absent)|"
    r"(does|do|did) not (appear|show)|not (shown|drawn|present|on screen|visible)|no (caption|label|text)\b|"
    r"omitted|left out)", re.I)


def _read(path: Path):
    return json.loads(path.read_text()) if path.is_file() else None


def _warnings(scene_dir: Path, name: str, index: int) -> list[str]:
    report = _read(scene_dir / "renders" / f"{index:02d}" / "render" / name / "report.json")
    return [w["detail"] for w in (report or {}).get("warnings", []) if w.get("kind") == "tiny_text"]


def scene_measures(scene_dir: Path) -> dict | None:
    outcome = _read(scene_dir / "outcome.json")
    if outcome is None:
        return None
    name = outcome["name"]
    ok = [r["index"] for r in outcome["renders"] if r["ok"]]
    issues = []
    reviews = [("round 1", c) for c in outcome.get("critiques") or []]
    if outcome.get("audit"):
        reviews.append(("audit", outcome["audit"]))
    for which, review in reviews:
        for issue in review.get("issues", []):
            text = issue["problem"]
            issues.append({"review": which, "render": review.get("render"), "severity": issue["severity"],
                           "category": issue["category"], "claims_absence": bool(ABSENCE.search(text)),
                           "problem": text})
    return {
        "scene": name, "status": outcome["status"], "renders": len(outcome["renders"]),
        "first_render_ok": bool(outcome["renders"]) and outcome["renders"][0]["ok"],
        "final_render": outcome.get("final_render"), "final_defects": outcome.get("final_findings"),
        "final_ends_empty": outcome.get("final_ends_empty"),
        "tiny_text_first": _warnings(scene_dir, name, ok[0]) if ok else None,
        "tiny_text_final": _warnings(scene_dir, name, outcome["final_render"]) if outcome.get("final_render") else None,
        "issues": issues,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("jobs_dir", type=Path)
    parser.add_argument("--json", type=Path)
    args = parser.parse_args()

    out = {}
    for job in sorted(p for p in args.jobs_dir.iterdir() if (p / "result.json").is_file()):
        scenes = [m for d in sorted((job / "scenes").glob("Part*")) if (m := scene_measures(d))]
        out[job.name] = scenes
        print(f"\n== {job.name}")
        for m in scenes:
            first, final = m["tiny_text_first"], m["tiny_text_final"]
            print(f"  {m['scene']}: {m['status']}, {m['renders']} render(s), final {m['final_render']}, "
                  f"defects {m['final_defects']}, tiny_text first {len(first or [])} final {len(final or [])}")
            for w in final or []:
                print(f"      warned at the end: {w[:230]}")
            for i in m["issues"]:
                mark = " [ABSENCE?]" if i["claims_absence"] else ""
                print(f"      {i['review']} {i['severity']}/{i['category']}{mark}: {i['problem'][:260]}")

    scenes = [m for job in out.values() for m in job]
    done = [m for m in scenes if m["final_render"]]
    serious = [i for m in scenes for i in m["issues"] if i["severity"] in SERIOUS]
    print(f"\nscenes {len(scenes)}; final render warned for tiny_text {sum(bool(m['tiny_text_final']) for m in done)}"
          f" of {len(done)}; first successful render warned {sum(bool(m['tiny_text_first']) for m in done)}")
    print(f"blocker or major issues {len(serious)}, of which claim absence "
          f"{sum(i['claims_absence'] for i in serious)}; all issues claiming absence "
          f"{sum(i['claims_absence'] for m in scenes for i in m['issues'])}")
    if args.json:
        args.json.write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
