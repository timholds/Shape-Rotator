"""EVAL TOOLING: the changed checker's findings against the reference reports, for PLAN.md.

    python evals/runs/2026-12-28-text-gap/compare.py           # recall, parity, new findings, errors, overhead
    python evals/runs/2026-12-28-text-gap/compare.py --pages   # also review/<render>.jpg, one row per new text_gap

A text_gap finding is identified by its pair of texts, since the new rule can flag a pair the old one also flagged,
but earlier and with another shared length. Every other finding is identified by kind, first time and detail.
"""

import argparse
import json
import re
import statistics
import sys
import textwrap
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNS = HERE.parent
OVERLAP = re.compile(r"overlap (slightly|by \d+\.\d+)")
PAIR = re.compile(r"^(.*?) and (.*?) (?:overlap|touch|are only)")
MOMENTUM = {  # the two collisions the e2e critic caught and the checker missed
    "e2e/momentum_narrow_valley/Part3/01": ("distance to minimum", "momentum: 0.09 at step 20"),
    "e2e/momentum_narrow_valley/Part4/01": ("plain GD", "tuned momentum"),
}


def renders():
    """(name, new report, reference report) for every line of jobs.txt, in order."""
    for line in (HERE / "jobs.txt").read_text().splitlines():
        scene, out = line.split()
        out_dir = RUNS / out
        name = str(out_dir.parent.relative_to(HERE))
        if name.startswith("v2set/"):
            ref = RUNS / "2026-12-26-checker-v2" / "posthoc" / out_dir.parent.relative_to(HERE / "v2set") / "render"
        else:
            ref = (RUNS / scene).parent / "render"
        yield name, _report(out_dir), _report(ref)


def _report(render_dir: Path) -> dict:
    found = sorted(render_dir.glob("*/report.json"))
    assert len(found) == 1, (render_dir, found)
    return {**json.loads(found[0].read_text()), "_dir": str(found[0].parent)}


def ident(d: dict) -> tuple:
    if d["kind"] == "text_gap":
        m = PAIR.match(d["detail"])
        return ("text_gap", m.group(1), m.group(2)) if m else ("text_gap", d["detail"])
    return d["kind"], round(d["first_t"], 2), OVERLAP.sub("overlap", d["detail"])


def diff(new: dict, ref: dict) -> tuple[list[dict], list[dict]]:
    """(findings in the reference that are missing now, findings that are new)."""
    new_ids = {ident(d) for d in new["defects"]}
    ref_ids = {ident(d) for d in ref["defects"]}
    return ([d for d in ref["defects"] if ident(d) not in new_ids],
            [d for d in new["defects"] if ident(d) not in ref_ids])


def overhead(r: dict) -> float:
    return r["check_overhead_s"] / r["render_wall_s"] if r.get("render_wall_s") else float("nan")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pages", action="store_true")
    args = parser.parse_args()
    rows = list(renders())
    added_gaps = []
    print("| render | reference | now | missing | new |\n|---|---|---|---|---|")
    for name, new, ref in rows:
        missing, added = diff(new, ref)
        if missing or added:
            print(f"| {name} | {len(ref['defects'])} | {len(new['defects'])} | {len(missing)} | {len(added)} |")
        for d in missing:
            print(f"    MISSING [{d['kind']}] t={d['first_t']}: {d['detail'][:200]}")
        for i, d in enumerate(added, 1):
            print(f"    NEW {name}#{i} [{d['kind']}] t={d['first_t']}-{d['last_t']}: {d['detail'][:220]}")
            if d["kind"] == "text_gap":
                added_gaps.append((name, i, d, new))
    print("\nRecall on the two momentum collisions:")
    for name, (a, b) in MOMENTUM.items():
        new = next(n for k, n, _ in rows if k == name)
        hit = [d for d in new["defects"] if d["kind"] == "text_gap" and a in d["detail"] and b in d["detail"]]
        print(f"  {name}: {'flagged' if hit else 'MISSED'}" + (f" - {hit[0]['detail'][:160]}" if hit else ""))
    v2 = [g for g in added_gaps if g[0].startswith("v2set/")]
    print(f"\nNew text_gap findings: {len(v2)} on the 28 checker-v2 renders, {len(added_gaps) - len(v2)} on the 32 e2e "
          f"renders (the two momentum ones included)")
    errors = {name: len(new["checker_errors"]) for name, new, _ in rows if new["checker_errors"]}
    print(f"Checker errors: {sum(errors.values())} {errors or ''}")
    now, before = [overhead(n) for _, n, _ in rows], [overhead(r) for _, _, r in rows]
    print(f"Overhead, median: {statistics.median(now):.1%} now, {statistics.median(before):.1%} in the reference")
    if args.pages:
        pages(added_gaps)


def pages(added_gaps: list) -> None:
    """One page per render with new text_gap findings: the frame at the finding's worst time, its boxes outlined, and a
    x3 crop of them. Uses the checker-v2 review's helpers, so the evidence looks the same."""
    sys.path.insert(0, str(RUNS / "2026-12-26-checker-v2"))
    from PIL import Image, ImageDraw, ImageFont
    from review_pages import THUMB, ZOOM, frames_at, region, to_px

    out = HERE / "review"
    out.mkdir(exist_ok=True)
    font = ImageFont.load_default(size=13)
    by_render: dict[str, list] = {}
    for name, i, d, report in added_gaps:
        by_render.setdefault(name, []).append((i, d, report))
    for name, items in by_render.items():
        report = items[0][2]
        video = next(Path(report["_dir"]).glob("*.mp4"))
        want = {d.get("worst_t", d["first_t"]) - 1 / 15 for _, d, _ in items}
        frames = frames_at(video, want)
        rows = []
        for i, d, _ in items:
            t = d.get("worst_t", d["first_t"]) - 1 / 15  # a keyframe is the last frame of its play
            ft, img = frames[t]
            thumb, tiles = img.copy(), []
            where = region(d, report)
            if where:
                box, bounds = where
                (px0, py0), (px1, py1) = to_px(box[0], box[3], bounds, img.size), to_px(box[2], box[1], bounds, img.size)
                crop = img.crop((max(0, round(px0)), max(0, round(py0)), min(img.width, round(px1)),
                                 min(img.height, round(py1))))
                ImageDraw.Draw(thumb).rectangle((px0, py0, px1, py1), outline=(255, 40, 40), width=2)
                tiles.append(thumb.resize(THUMB, Image.LANCZOS))
                tiles.append(crop.resize((crop.width * ZOOM, crop.height * ZOOM), Image.LANCZOS))
            else:
                tiles.append(thumb.resize(THUMB, Image.LANCZOS))
            head = textwrap.wrap(f"{name}#{i} t={ft:.2f} {d['detail']}", 140)
            rows.append((head, tiles))
        width = max(900, max(sum(t.width + 6 for t in tiles) for _, tiles in rows) + 6)
        height = sum(16 * len(h) + max(t.height for t in tiles) + 14 for h, tiles in rows) + 6
        sheet = Image.new("RGB", (width, height), (30, 30, 30))
        draw, y = ImageDraw.Draw(sheet), 6
        for head, tiles in rows:
            for line in head:
                draw.text((6, y), line, fill=(240, 240, 240), font=font)
                y += 16
            x = 6
            for tile in tiles:
                sheet.paste(tile, (x, y))
                x += tile.width + 6
            y += max(t.height for t in tiles) + 14
        sheet.save(out / f"{name.replace('/', '__')}.jpg", quality=90)
    print(f"Review pages: {len(by_render)} in {out.relative_to(RUNS.parent.parent)}")


if __name__ == "__main__":
    main()
