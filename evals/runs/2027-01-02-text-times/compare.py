"""EVAL TOOLING: the re-check in PLAN.md. This run's reports, made by the changed checker, against each render's
reference report, made by the checker before the change. Run with the project's Python, from anywhere, once the
renders of jobs.txt are done:

    python evals/runs/2027-01-02-text-times/compare.py > evals/runs/2027-01-02-text-times/compare.txt

The late-caption measure reads each beyond-maths render's video from this run's output, which is not committed:
run the command in PLAN.md to get the videos back.
"""

import json
import re
import statistics
import subprocess
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RUNS = HERE.parent
REFERENCE_94 = "2026-12-30-script-kinds"
MAX_TEXT_LINES = 120  # pipeline/critic.py: the critic is sent this many lines of the list at most
# the caption band of an 854x480 frame, as in ../2026-12-30-beyond-math/late_starts.py
W, H, Y0, Y1 = 854, 480, 392, 476
LONG_TEXT = 24  # characters: a caption, not a label
SAME_S = 0.4  # a time that moved by no more than a sample counts as the same
# late_starts.py's candidates that are not captions (2026-12-30-beyond-math/grading/GRADES.md): the band is inked by
# the candidates' labels, or by the first line of a two-line caption
NOT_CAPTIONS = {"Earth's shadow: only during a lunar eclipse.", "A small election: 3 candidates, 9 voters.",
                "Nine voters, nine ranked ballots."}
# not compared: timings, paths, the timeline itself, and the sample count (text is now sampled in a ThreeDScene too)
NOT_FINDINGS = {"render_wall_s", "check_overhead_s", "file", "text_timeline", "n_samples"}


def jobs() -> list[tuple[str, Path, Path]]:
    """(name, this run's render directory, the reference's) for each line of jobs.txt."""
    out = []
    for line in (HERE / "jobs.txt").read_text().splitlines():
        scene, new = line.split()
        name = new.removeprefix(f"{HERE.name}/").removesuffix("/render")
        if name.startswith("beyond/"):
            ref = (RUNS / scene).parent / "render"
        else:
            ref = RUNS / new.replace(HERE.name, REFERENCE_94, 1)
        out.append((name, RUNS / new, ref))
    return out


def reports(render_dir: Path) -> dict[str, dict]:
    return {p.parent.name: json.loads(p.read_text()) for p in sorted(render_dir.glob("*/report.json"))}


def runs_of(report: dict) -> dict[str, list[list[float]]]:
    return {e["text"]: e["seen"] for e in report["text_timeline"]}


def band_ink(video: Path) -> np.ndarray:
    """Per frame: the number of bright pixels in the caption band."""
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(video), "-vf",
                          f"crop={W}:{Y1 - Y0}:0:{Y0},format=gray", "-f", "rawvideo", "-"],
                         capture_output=True, check=True).stdout
    return (np.frombuffer(raw, np.uint8).reshape(-1, Y1 - Y0, W) > 110).sum(axis=(1, 2))


def late_captions(report: dict, ink: np.ndarray) -> list[tuple[str, float, float, float]]:
    """(text, listed start, the time the band is inked from, the time it is fully inked from) for each listing of
    a long text. The band counts as this text's for as long as it is inked without a break before the listed start
    and no other long text is listed then, or was within half a second. Where another long text is listed at the
    start, nothing can be said, and the times are equal. Fully inked: the first frame from there with nine tenths
    of the most ink the band has in the two seconds that follow, which is about where a fade in ends."""
    fps = report["fps"]
    inked = ink > 150
    spans = [(a, b, e["text"]) for e in report["text_timeline"] if len(e["text"]) >= LONG_TEXT for a, b in e["seen"]]
    out = []
    for a, _, text in sorted(spans):
        others = [(a2, b2) for a2, b2, t2 in spans if t2 != text]
        i = j = int(round(a * fps))
        while j > 0 and inked[j - 1] and not any(a2 <= (j - 1) / fps <= b2 + 0.5 for a2, b2 in others):
            j -= 1
        full = i
        if j < i:
            window = ink[j:j + int(2 * fps)]
            full = j + int(np.argmax(window >= 0.9 * window.max()))
        out.append((text, a, round(j / fps, 2), round(full / fps, 2)))
    return out


def main() -> None:
    all_jobs = jobs()
    pairs = []  # (name, scene, new report, reference report)
    missing = []
    for name, new_dir, ref_dir in all_jobs:
        new, ref = reports(new_dir), reports(ref_dir)
        if not new or set(new) != set(ref):
            missing.append((name, sorted(new), sorted(ref)))
        pairs += [(name, scene, new[scene], ref[scene]) for scene in sorted(set(new) & set(ref))]
    print(f"renders in jobs.txt: {len(all_jobs)}; report pairs: {len(pairs)}; jobs without a full pair: {len(missing)}")
    for m in missing:
        print("  MISSING", *m)

    print("\n== 1. renders that succeed, and checker errors ==")
    print(f"status ok: new {sum(n['status'] == 'ok' for _, _, n, _ in pairs)}, "
          f"reference {sum(r['status'] == 'ok' for _, _, _, r in pairs)}")
    print(f"checker errors: new {sum(len(n['checker_errors']) for _, _, n, _ in pairs)}, "
          f"reference {sum(len(r['checker_errors']) for _, _, _, r in pairs)}")
    for name, _, n, _ in pairs:
        for err in n["checker_errors"]:
            print(f"  CHECKER ERROR {name}: {err['summary']}")

    print("\n== 2. findings equal to the reference ==")
    differ = []
    for name, _, n, r in pairs:
        keys = sorted(k for k in set(n) | set(r) if k not in NOT_FINDINGS and n.get(k) != r.get(k))
        if keys:
            differ.append((name, keys))
    print(f"renders whose defects, warnings, counts, keyframes and other fields all equal the reference's: "
          f"{len(pairs) - len(differ)} of {len(pairs)}")
    for name, keys in differ:
        print(f"  DIFFERS {name}: {keys}")
    samples = [(name, r["n_samples"], n["n_samples"]) for name, _, n, r in pairs if n["n_samples"] != r["n_samples"]]
    print(f"renders whose sample count changed: {len(samples)} "
          f"(all with a reference count of 0, a ThreeDScene: {all(old == 0 for _, old, _ in samples)})")
    for name, old, new in samples:
        print(f"  {name}: {old} -> {new}")

    print("\n== 3. the text list, old against new ==")
    gone, split, shifts, ends, added_per_render, over_limit = [], [], [], [], [], []
    n_old_runs = 0
    for name, _, n, r in pairs:
        old, new = runs_of(r), runs_of(n)
        added = [t for t in new if t not in old]
        added_per_render.append((len(added), name, added))
        if len(new) > MAX_TEXT_LINES >= len(old):
            over_limit.append((name, len(old), len(new)))
        for text, old_runs in old.items():
            if text not in new:
                gone.append((name, text))
                continue
            for a, b in old_runs:
                n_old_runs += 1
                inside = [(a2, b2) for a2, b2 in new[text] if a2 <= a and b <= b2]
                if inside:
                    shifts.append((round(a - inside[0][0], 2), name, text))
                    ends.append(round(inside[0][1] - b, 2))
                else:
                    split.append((name, text, [a, b], new[text]))
    print(f"old listings (a text and one run of times): {n_old_runs}")
    print(f"texts of the old list missing from the new one: {len(gone)}")
    for g in gone:
        print("  GONE", *g)
    print(f"old listings not inside a new one: {len(split)} ({len(split) / n_old_runs:.2%})")
    for name, text, old_run, new_runs in split:
        print(f"  {name}: {text[:60]!r} old {old_run} new {new_runs}")
    same = sum(s <= SAME_S and e <= SAME_S for (s, _, _), e in zip(shifts, ends, strict=True))
    print(f"old listings whose two times are both within {SAME_S} s of the new listing's: {same} of {n_old_runs} "
          f"({same / n_old_runs:.1%})")
    moved = [s for s, _, _ in shifts]
    print(f"start moved earlier by more than 1 s: {sum(s > 1 for s in moved)} of {len(moved)} "
          f"({sum(s > 1 for s in moved) / len(moved):.1%}); by more than 2 s: {sum(s > 2 for s in moved)}; "
          f"not moved: {sum(s == 0 for s in moved)}; median {statistics.median(moved)}; max {max(moved)}")
    long_moved = [s for s, _, text in shifts if len(text) >= LONG_TEXT]
    print(f"  long texts only ({LONG_TEXT} characters or more): more than 1 s: {sum(s > 1 for s in long_moved)} of "
          f"{len(long_moved)} ({sum(s > 1 for s in long_moved) / len(long_moved):.1%}); median "
          f"{statistics.median(long_moved)}")
    print(f"end moved later: {sum(e > 0 for e in ends)} of {len(ends)}; by more than 1 s: {sum(e > 1 for e in ends)}; "
          f"median {statistics.median(ends)}; max {max(ends)}")
    counts = sorted(c for c, _, _ in added_per_render)
    print(f"lines added per render: median {statistics.median(counts)}; renders with none {counts.count(0)}; with 5 "
          f"or fewer {sum(c <= 5 for c in counts)} of {len(counts)} ({sum(c <= 5 for c in counts) / len(counts):.1%}); "
          f"max {counts[-1]}; total {sum(counts)}")
    for c, name, added in sorted(added_per_render, reverse=True):
        if c:
            print(f"  {c:3d} {name}")
            for text in added:
                print(f"        {text[:70]!r} {runs_of(next(n for nm, _, n, _ in pairs if nm == name))[text]}")
    print(f"renders whose list passes {MAX_TEXT_LINES} lines and did not before: {len(over_limit)}")
    for o in over_limit:
        print("  OVER", *o)

    print("\n== 4. captions against the video (the 19 beyond-maths renders) ==")
    still_late = []
    for name, scene, n, r in pairs:
        if not name.startswith("beyond/"):
            continue
        new_dir = next(d for nm, d, _ in all_jobs if nm == name)
        ink = band_ink(new_dir / scene / f"{scene}.mp4")
        new_runs = runs_of(n)
        for text, listed, shown, full in late_captions(r, ink):
            if listed - shown > 1.0:
                now = next(a for a, b in new_runs[text] if a <= listed <= b)
                kind = "not a caption" if text in NOT_CAPTIONS else "caption"
                print(f"  {name}: old list {listed:6.2f} ({listed - shown:4.2f} s after the band is inked); band inked "
                      f"from {shown:6.2f}, fully from {full:6.2f}; new list {now:6.2f} ({now - full:+.2f} s against "
                      f"fully inked) [{kind}] {text[:44]!r}")
        for text, listed, shown, full in late_captions(n, ink):
            if listed - full > 1.0:
                still_late.append((name, text, listed, shown, full))
    print(f"new list: long texts listed more than 1 s after the band is fully inked: {len(still_late)}")
    for name, text, listed, shown, full in still_late:
        kind = "not a caption" if text in NOT_CAPTIONS else "caption"
        print(f"  {name}: listed {listed:6.2f}, band inked from {shown:6.2f}, fully from {full:6.2f} [{kind}] {text[:44]!r}")

    print("\n== 5. check overhead ==")
    new_s, ref_s = sum(n["check_overhead_s"] for _, _, n, _ in pairs), sum(r["check_overhead_s"] for _, _, _, r in pairs)
    ratios = [n["check_overhead_s"] / r["check_overhead_s"] for _, _, n, r in pairs if r["check_overhead_s"] > 0]
    print(f"total check overhead: new {new_s:.1f} s, reference {ref_s:.1f} s ({new_s / ref_s - 1:+.1%}); "
          f"median ratio per render {statistics.median(ratios):.3f}")
    new_w, ref_w = sum(n["render_wall_s"] for _, _, n, _ in pairs), sum(r["render_wall_s"] for _, _, _, r in pairs)
    print(f"total render wall time: new {new_w:.0f} s, reference {ref_w:.0f} s; overhead as a share of wall time: "
          f"new {new_s / new_w:.1%}, reference {ref_s / ref_w:.1%}")

    print("\n== 6. text that is redrawn, in the source of the scenes ==")
    transform = re.compile(r"(?<![A-Za-z])Transform\(")
    redraw = re.compile(r"always_redraw\(|\.become\(")
    text_made = re.compile(r"(?<![A-Za-z])(Text|MathTex|Tex|DecimalNumber|Integer)\(")
    n_transform = n_redraw = files_transform = files_redraw = 0
    for line in (HERE / "jobs.txt").read_text().splitlines():
        source = (RUNS / line.split()[0]).read_text().splitlines()
        t = sum(len(transform.findall(ln)) for ln in source)
        # a redraw whose own line or the next two make a text: a count of candidates, not of texts redrawn
        d = sum(1 for i, ln in enumerate(source) if redraw.search(ln) and text_made.search(" ".join(source[i:i + 3])))
        n_transform, n_redraw = n_transform + t, n_redraw + d
        files_transform, files_redraw = files_transform + (t > 0), files_redraw + (d > 0)
    print(f"plain Transform calls: {n_transform} in {files_transform} of {len(all_jobs)} scene files")
    print(f"always_redraw or become that makes a text within three lines: {n_redraw} in {files_redraw} scene files")


if __name__ == "__main__":
    main()
