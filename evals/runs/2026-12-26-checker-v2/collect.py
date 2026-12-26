"""Collect render_check v2's findings for the validation in PLAN.md, and score them against review.yaml.

    python evals/runs/2026-12-26-checker-v2/collect.py            # list findings, parity, overhead
    python evals/runs/2026-12-26-checker-v2/collect.py --score    # also recall and precision
    python evals/runs/2026-12-26-checker-v2/collect.py --dir posthoc --score   # the post-hoc re-run

review.yaml maps each finding id ("<prompt>/<version>#<n>") to a class: a defect id from PLAN.md
(D1 ... D14) when it matches that graded defect, or "new", "minor" or "false", each with a note.
"""

import argparse
import json
import re
from collections import Counter
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
RUNS = HERE.parent
PROMPTS = ["cholesky_psd", "gradient_sharpness", "hilbert_projection_theorem", "diagonalizable", "mse_vs_mae"]
VERSIONS = {  # version -> the committed v1 render of the same scene file
    "baseline": "2026-12-20-baseline/{p}/render",
    "A": "2026-12-21-revision/{p}/report/render",
    "B": "2026-12-21-revision/{p}/report_sheet/render",
    "A2": "2026-12-25-fresh-revisers/{p}/report/render",
    "B2": "2026-12-25-fresh-revisers/{p}/report_sheet/render",
}
REFERENCE = ["gradient_sharpness", "hilbert_projection_theorem", "learning_rate_warmup"]
V1_KINDS = {"text_offframe", "text_overlap", "tiny_text"}
# PLAN.md's ground truth: defect -> (prompt, check in principle, versions it is present in)
DEFECTS = {
    "D1": ("cholesky_psd", "stroke_text", ["baseline", "A"]),
    "D2": ("gradient_sharpness", "stroke_text", ["baseline", "A", "A2"]),
    "D3": ("gradient_sharpness", "stroke_text", ["baseline", "A", "B"]),
    "D4": ("hilbert_projection_theorem", "stroke_text", ["baseline", "A"]),
    "D5": ("hilbert_projection_theorem", "jump", ["baseline", "A", "B"]),
    "D6": ("hilbert_projection_theorem", "shape_offframe", ["baseline", "A", "B"]),
    "D7": ("hilbert_projection_theorem", "text_gap", ["A", "B"]),
    "D8": ("diagonalizable", "plane_gap", ["baseline", "A"]),
    "D9": ("mse_vs_mae", None, ["baseline", "A", "A2", "B2"]),
    "D10": ("mse_vs_mae", None, ["baseline", "A", "A2"]),
    "D11": ("mse_vs_mae", "shape_offframe", ["baseline", "A"]),
    "D12": ("mse_vs_mae", "stroke_text", ["baseline", "A"]),
    "D13": ("mse_vs_mae", "stroke_text", ["baseline", "A", "B", "A2"]),
    "D14": ("mse_vs_mae", "stroke_text", ["A2"]),
}


def renders(base: Path = HERE):
    """(name, v2 report, v1 report or None, held_out) for every render in the plan, in order."""
    for p in PROMPTS:
        for v, v1 in VERSIONS.items():
            yield f"{p}/{v}", _report(base / p / v / "render"), _report(RUNS / v1.format(p=p)), False
    for n in REFERENCE:
        v1 = next((RUNS / "2026-12-20-baseline/reference_2025" / n).glob("*/report.json"), None)
        yield f"reference_2025/{n}", _report(base / "reference_2025" / n / "render"), _load(v1), True


def _report(render_dir: Path):
    found = sorted(render_dir.glob("*/report.json"))
    assert len(found) <= 1, found  # one scene per file in this set
    return _load(found[0]) if found else None


def _load(path):
    return json.loads(Path(path).read_text()) if path else None


def is_v2(d: dict) -> bool:
    return d["kind"] not in V1_KINDS or "when" in d


def findings(report: dict) -> list[dict]:
    """The report's v2 findings in a stable order: by first time, then kind and detail."""
    return sorted((d for d in report["defects"] if is_v2(d)), key=lambda d: (d["first_t"], d["kind"], d["detail"]))


def keyframe_v1(report: dict) -> Counter:
    """The keyframe findings of the v1 kinds. The baseline run's reports predate two details that v1
    gained later ("past the right edge by 0.41", "around x=.., y=.."), so details are cut before them."""
    def what(detail: str) -> str:
        return re.sub(r" \(\d+% of the smaller box.*", "", re.sub(r" extends past .*", " extends past", detail))

    return Counter((d["kind"], what(d["detail"]), d["first_t"], d["last_t"], d["n_keyframes"])
                   for d in report["defects"] + report["warnings"] if not is_v2(d))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--score", action="store_true")
    parser.add_argument("--dir", default=".", help="the renders' directory, relative to this file's")
    args = parser.parse_args()
    base = (HERE / args.dir).resolve()
    rows = list(renders(base))
    missing = [name for name, r, _, _ in rows if r is None]
    assert not missing, f"not rendered yet: {missing}"

    print("## Findings\n")
    ids = {}
    for name, r, _, held in rows:
        for i, d in enumerate(findings(r), 1):
            fid = f"{name}#{i}"
            ids[fid] = (name, d, held)
            when = d.get("when", "after")
            n = d.get("n_keyframes", 0) + d.get("n_samples", 0)
            print(f"- `{fid}` [{d['kind']}] {d['first_t']}-{d['last_t']} s ({when}, x{n}): {d['detail']}")

    print("\n## v1 parity, overhead, errors\n")
    print("| render | v1 keyframe findings | same in v2 | overhead v1 | overhead v2 | samples | errors |")
    print("|---|---|---|---|---|---|---|")
    for name, r, v1, _ in rows:
        a, b = keyframe_v1(v1), keyframe_v1(r)
        same = "yes" if a == b else f"**no**: v1 only {sorted(a - b)}, v2 only {sorted(b - a)}"
        o1 = v1["check_overhead_s"] / v1["render_wall_s"]
        o2 = r["check_overhead_s"] / r["render_wall_s"]
        print(f"| {name} | {sum(a.values())} | {same} | {o1:.1%} | {o2:.1%} ({r['check_overhead_s']:.1f} of "
              f"{r['render_wall_s']:.0f} s) | {r['n_samples']} | {len(r['checker_errors'])} |")
    ratios = sorted(r["check_overhead_s"] / r["render_wall_s"] for _, r, _, _ in rows)
    print(f"\noverhead v2: median {ratios[len(ratios) // 2]:.1%}, max {ratios[-1]:.1%}")

    if args.score:
        score(ids, base / "review.yaml")


def score(ids: dict, review_file: Path) -> None:
    review = yaml.safe_load(review_file.read_text())
    unknown = set(review) - set(ids)
    unreviewed = set(ids) - set(review)
    assert not unknown and not unreviewed, (sorted(unknown), sorted(unreviewed))
    classes = {fid: entry["class"] for fid, entry in review.items()}
    for fid, c in classes.items():
        if c.startswith("D"):
            prompt, _, present = DEFECTS[c]
            name = ids[fid][0]
            assert name.split("/")[0] == prompt and name.split("/")[1] in present, (fid, c)

    print("\n## Recall\n")
    print("| defect | check | present in | flagged in |")
    print("|---|---|---|---|")
    hit = total = 0
    by_check = Counter()
    for dfc, (prompt, check, present) in DEFECTS.items():
        flagged = [v for v in present if any(c == dfc and ids[f][0] == f"{prompt}/{v}" for f, c in classes.items())]
        if check:
            hit, total = hit + len(flagged), total + len(present)
            by_check[(check, "hit")] += len(flagged)
            by_check[(check, "all")] += len(present)
        print(f"| {dfc} | {check or 'none (vision)'} | {', '.join(present)} | {', '.join(flagged) or '-'} |")
    print(f"\nin scope: {hit} of {total}")
    for check in sorted({c for c, _ in by_check}):
        print(f"- {check}: {by_check[(check, 'hit')]} of {by_check[(check, 'all')]}")

    print("\n## Precision\n")
    print("| set | check | findings | graded | new | minor | false | precision (minor true / false) |")
    print("|---|---|---|---|---|---|---|---|")
    for held in (False, True):
        group = [f for f in ids if ids[f][2] == held]
        kinds = sorted({ids[f][1]["kind"] for f in group})
        for kind in kinds + ["all"]:
            fs = [f for f in group if kind == "all" or ids[f][1]["kind"] == kind]
            n = Counter("graded" if classes[f].startswith("D") else classes[f] for f in fs)
            true_strict = n["graded"] + n["new"]
            p_loose = (true_strict + n["minor"]) / len(fs) if fs else float("nan")
            p_strict = true_strict / len(fs) if fs else float("nan")
            print(f"| {'held out' if held else 'the 25'} | {kind} | {len(fs)} | {n['graded']} | {n['new']} "
                  f"| {n['minor']} | {n['false']} | {p_loose:.2f} / {p_strict:.2f} |")


if __name__ == "__main__":
    main()
