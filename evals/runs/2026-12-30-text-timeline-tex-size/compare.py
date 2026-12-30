"""EVAL TOOLING: the changed checker's reports against the reference checker's, for PLAN.md (measures 1 to 6, and
the review sheets for 7 and 8). Run with the project's Python, which has ManimCE, from anywhere:

    python evals/runs/2026-12-30-text-timeline-tex-size/compare.py --ref REF            # the measures
    python evals/runs/2026-12-30-text-timeline-tex-size/compare.py --ref REF --pages    # also review/*.jpg
    python evals/runs/2026-12-30-text-timeline-tex-size/compare.py --posthoc FIX --pages  # the post-hoc fixes

REF is the reference run's output root: jobs.txt's output paths, with this run's directory replaced by REF. FIX is
the root of the same renders checked with the two fixes made after this run (see REPORT.md); its defects, timelines
and tiny_text warnings are compared with this run's, into posthoc.txt and review/P*.jpg.
"""

import argparse
import json
import random
import re
import statistics
import sys
import textwrap
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNS = HERE.parent
sys.path.insert(0, str(RUNS.parents[1]))
from pipeline.critic import MAX_TEXT_LINES, text_on_screen  # noqa: E402

MIN_FONT_SIZE = 18
TEX_SCALE = 0.68
FALSE_CLAIMS = [  # PLAN measure 1: render, caption, the window it is really on screen (s)
    ("harder/wagon_wheel_aliasing/Part2/01", "A video is a series of snapshots: 30 every second.", (3.7, 7.3)),
    ("harder/wagon_wheel_aliasing/Part2/02", "But real spokes all look alike, so which is which?", (18.7, 23.2)),
]
ONE = re.compile(r"^(\w+)\(.*\) has font size ([0-9.]+)(?:, which draws like Text at ([0-9.]+))? \(< 18\)$")
MANY = re.compile(r"^(\d+) (\w+) mobjects have font size ([0-9.]+)(?:, which draw like Text at ([0-9.]+))? \(< 18\)")
SMALL = re.compile(r"\b(small|tiny|font size|too thin|px tall|hard to read|squint)", re.I)
SPOT_SEED, SPOT_N = 20261230, 12


def renders(ref_root: Path):
    """(name, scene, new report, reference report) for each scene of each line of jobs.txt, in order."""
    for line in (HERE / "jobs.txt").read_text().splitlines():
        _, out = line.split()
        new_dir = RUNS / out
        name = str(new_dir.parent.relative_to(HERE))
        ref_dir = ref_root / new_dir.relative_to(HERE)
        news = {p.parent.name: json.loads(p.read_text()) for p in new_dir.glob("*/report.json")}
        refs = {p.parent.name: json.loads(p.read_text()) for p in ref_dir.glob("*/report.json")}
        for scene in sorted(set(news) | set(refs), key=lambda s: (news.get(s) or refs[s])["order"]):
            yield name, scene, news.get(scene), refs.get(scene)


def group(detail: str) -> tuple[str, float, int, float | None]:
    """A tiny_text warning's (class, nominal size, count, size Text would draw it at)."""
    if m := ONE.match(detail):
        return m.group(1), float(m.group(2)), 1, float(m.group(3)) if m.group(3) else None
    if m := MANY.match(detail):
        return m.group(2), float(m.group(3)), int(m.group(1)), float(m.group(4)) if m.group(4) else None
    raise ValueError(f"unparsed tiny_text detail: {detail}")


def tex_drawn(cls: str) -> bool:
    import manim

    kind = getattr(manim, cls, None)
    return isinstance(kind, type) and issubclass(kind, (manim.SingleStringMathTex, manim.DecimalNumber))


def section(report: dict) -> str:
    """The text_on_screen section as pipeline/critic.py adds it to the critic's message."""
    texts = text_on_screen(report)
    return f"<text_on_screen>\n{texts}\n</text_on_screen>\n\n" if texts else ""


def defect_key(d: dict) -> tuple:
    return d["kind"], d["first_t"], d["first_at"], d["last_t"], d["detail"]


def critic_complaints():
    """PLAN measure 6: critic and audit issues, category unreadable, saying text is too small, with the render."""
    for run, prefix in (("2026-12-26-e2e-pipeline", "e2e"), ("2026-12-28-harder-prompts", "harder")):
        for outcome in sorted((RUNS / run / "jobs").glob("*/scenes/*/outcome.json")):
            o = json.loads(outcome.read_text())
            job, part = outcome.parts[-4], outcome.parts[-2]
            for which, c in [("critic", c) for c in o.get("critiques") or []] + [("audit", o.get("audit"))]:
                for issue in (c or {}).get("issues", []):
                    if issue["category"] == "unreadable" and SMALL.search(issue["problem"]):
                        yield f"{prefix}/{job}/{part}/{c['render']:02d}", which, issue


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref", type=Path)
    ap.add_argument("--posthoc", type=Path)
    ap.add_argument("--pages", action="store_true")
    args = ap.parse_args()
    if args.posthoc:
        return posthoc(args.posthoc, args.pages)
    rows = list(renders(args.ref))
    by_name = {(n, s): (new, ref) for n, s, new, ref in rows}
    out = []

    out.append("## 1. Recall on the two false claims")
    for name, caption, (lo, hi) in FALSE_CLAIMS:
        new = next(new for (n, _), (new, _) in by_name.items() if n == name)
        seen = next((e["seen"] for e in new.get("text_timeline", []) if e["text"] == caption), [])
        hit = any(a <= hi and b >= lo for a, b in seen)
        out.append(f"{'FOUND' if hit else 'MISSED'} {name}: {caption!r} seen {seen}, on screen {lo}-{hi} s")

    out.append("\n## 2. Defect parity, checker errors, overhead")
    n_diff, n_err, n_err_ref, over_new, over_ref = 0, 0, 0, [], []
    for name, scene, new, ref in rows:
        if new is None or ref is None or new["status"] != ref["status"]:
            n_diff += 1
            out.append(f"STATUS {name}/{scene}: new {new and new['status']}, reference {ref and ref['status']}")
            continue
        a, b = {defect_key(d) for d in new["defects"]}, {defect_key(d) for d in ref["defects"]}
        for d in sorted(a - b):
            n_diff += 1
            out.append(f"NEW {name}/{scene}: {d}")
        for d in sorted(b - a):
            n_diff += 1
            out.append(f"GONE {name}/{scene}: {d}")
        n_err += len(new["checker_errors"])
        n_err_ref += len(ref["checker_errors"])
        if new["status"] == "ok" and new["render_wall_s"] and ref["render_wall_s"]:
            over_new.append(100 * new["check_overhead_s"] / new["render_wall_s"])
            over_ref.append(100 * ref["check_overhead_s"] / ref["render_wall_s"])
    out.append(f"scene reports: {len(rows)}; defect differences: {n_diff}; checker errors: {n_err} "
               f"(reference {n_err_ref})")
    out.append(f"median overhead: {statistics.median(over_new):.1f}% (reference {statistics.median(over_ref):.1f}%)")

    out.append("\n## 3-4. tiny_text: reference warnings kept, new groups explained")
    lost, new_groups, warned_new, warned_ref = [], [], set(), set()
    for name, scene, new, ref in rows:
        if not new or not ref:
            continue
        g_new = {group(w["detail"])[:2]: w for w in new["warnings"]}
        g_ref = {group(w["detail"])[:2] for w in ref["warnings"]}
        warned_new |= {name} if g_new else set()
        warned_ref |= {name} if g_ref else set()
        lost += [(name, scene, g) for g in sorted(g_ref - set(g_new))]
        for g in sorted(set(g_new) - g_ref):
            cls, size, n, draws_as = group(g_new[g]["detail"])
            explained = tex_drawn(cls) and MIN_FONT_SIZE <= size < MIN_FONT_SIZE / TEX_SCALE and draws_as is not None
            new_groups.append((name, scene, g_new[g], n, explained))
    out.append(f"reference warnings with no group now: {len(lost)}")
    out += [f"  LOST {n}/{s}: {g}" for n, s, g in lost]
    out.append(f"renders with a tiny_text warning: reference {len(warned_ref)}, new {len(warned_new)} of "
               f"{len({n for n, *_ in rows})}")
    out.append(f"new groups: {len(new_groups)}; outside the TeX 18-26.4 band: {sum(not e for *_, e in new_groups)}")
    for i, (name, scene, w, _, explained) in enumerate(new_groups, 1):
        out.append(f"  G{i:02d} {'' if explained else 'UNEXPLAINED '}{name}/{scene} t={w['worst_t']}: {w['detail']}")

    out.append("\n## 5. Timeline size")
    lines = [len(new.get("text_timeline", [])) for _, _, new, _ in rows if new and new["status"] == "ok"]
    chars = [len(section(new)) for _, _, new, _ in rows if new and new["status"] == "ok"]
    out.append(f"texts per scene report: median {statistics.median(lines)}, max {max(lines)}; "
               f"cut at {MAX_TEXT_LINES}: {sum(n > MAX_TEXT_LINES for n in lines)}")
    out.append(f"characters added to the critic's message: median {statistics.median(chars):.0f}, max {max(chars)}")

    out.append("\n## 6. Critic small-text complaints (judge each against the warnings listed)")
    for name, which, issue in critic_complaints():
        found = [(new, ref) for (n, _), (new, ref) in by_name.items() if n == name]
        out.append(f"* {name} ({which}, {issue['severity']}): {issue['problem']}")
        for new, ref in found:
            out.append(f"    reference warnings: {[w['detail'] for w in ref['warnings']] if ref else None}")
            out.append(f"    new warnings:       {[w['detail'] for w in new['warnings']] if new else None}")

    text = "\n".join(out)
    print(text)
    (HERE / "compare.txt").write_text(text + "\n")
    if args.pages:
        review_pages(rows, new_groups)
    return 0


# --------------------------------------------------------------------------- review sheets (measures 7 and 8)


def keyframe_at(report: dict, t: float) -> dict:
    """The keyframe showing time T: the last one at or before it (a repeated frame was merged into the one before)."""
    return [k for k in report["keyframes"] if k["t"] <= t + 1e-6][-1]


def review_pages(rows, new_groups) -> None:
    from PIL import Image

    review = HERE / "review"
    review.mkdir(exist_ok=True)

    # 7: each new tiny_text group on its keyframe
    for i, (name, scene, w, _, _) in enumerate(new_groups, 1):
        new = next(new for (n, s, new, _) in rows if n == name and s == scene)
        group_sheet(new, HERE / name / "render" / scene, w, f"G{i:02d} {name}/{scene}").save(
            review / f"G{i:02d}.jpg", quality=90)

    # 8: 12 keyframes at random, with the texts the timeline lists at their time
    pool = [(n, s, new, k) for n, s, new, _ in rows if new and new["status"] == "ok" for k in new["keyframes"]]
    for j, (name, scene, new, kf) in enumerate(random.Random(SPOT_SEED).sample(pool, SPOT_N), 1):
        img = Image.open(HERE / name / "render" / scene / kf["file"]).convert("RGB")
        listed = [e["text"] for e in new["text_timeline"] if any(a <= kf["t"] <= b for a, b in e["seen"])]
        notes = [f"listed at t={kf['t']}: {len(listed)}"] + [f"  {t!r}" for t in listed]
        sheet([f"S{j:02d} {name}/{scene} keyframe t={kf['t']} ({kf['file']})"], [img], notes).save(
            review / f"S{j:02d}.jpg", quality=90)


def sheet(head: list[str], tiles: list, notes: list[str]):
    """Tiles one above the other, so the frame is shown at 854x480, as a viewer sees it."""
    from PIL import Image, ImageDraw, ImageFont

    font = ImageFont.load_default(size=14)
    w = max(t.width for t in tiles) + 16
    h = 18 * len(head) + sum(t.height + 6 for t in tiles) + 18 * len(notes) + 18
    page = Image.new("RGB", (w, h), (30, 30, 30))
    draw = ImageDraw.Draw(page)
    y = 6
    for line in head:
        draw.text((8, y), line, fill=(240, 240, 240), font=font)
        y += 18
    for t in tiles:
        page.paste(t, (8, y))
        y += t.height + 6
    for line in notes:
        draw.text((8, y), line, fill=(200, 220, 255), font=font)
        y += 18
    return page


def group_sheet(report: dict, scene_dir: Path, w: dict, title: str):
    """A tiny_text warning on its keyframe at 480p, its boxes outlined, above a crop of them at up to x3."""
    from PIL import Image, ImageDraw

    kf = keyframe_at(report, w["worst_t"])
    img = Image.open(scene_dir / kf["file"]).convert("RGB")
    cls = group(w["detail"])[0]
    px = [to_px(b["box"], kf["bounds"], img.size) for b in kf["boxes"] if b["desc"].startswith(cls + "(")]
    tiles = [img]
    if px:
        x0, y0 = max(0, min(p[0] for p in px) - 6), max(0, min(p[1] for p in px) - 6)
        x1, y1 = min(img.width, max(p[2] for p in px) + 6), min(img.height, max(p[3] for p in px) + 6)
        crop = img.crop((x0, y0, x1, y1))
        zoom = min(3, img.width / crop.width, 300 / crop.height)
        tiles.append(crop.resize((round(crop.width * zoom), round(crop.height * zoom)), Image.LANCZOS))
        draw = ImageDraw.Draw(img)
        for p in px:  # outlined 3 px outside the box, so the glyphs being judged stay clear
            draw.rectangle((p[0] - 3, p[1] - 3, p[2] + 3, p[3] + 3), outline=(255, 60, 60), width=1)
    return sheet(textwrap.wrap(f"{title} keyframe t={kf['t']}: {w['detail']}", 100), tiles, [])


def posthoc(root: Path, pages: bool) -> int:
    """The two fixes made after this run (background rectangles, and the 3D frame bounds; see REPORT.md), against this
    run: defects and text timelines that differ, by render, and tiny_text groups that differ. A group is (class,
    size); one that exists in both but covers a different number of texts is listed too."""
    out, rows, changed = ["## Post hoc: the checker with both fixes, against this run"], [], []
    for name, scene, reg, fix in renders(root):
        if not reg or not fix or reg["status"] != fix["status"]:
            changed.append(f"  STATUS {name}/{scene}")
            continue
        d_reg, d_fix = {defect_key(d) for d in reg["defects"]}, {defect_key(d) for d in fix["defects"]}
        t_reg = {e["text"]: e["seen"] for e in reg.get("text_timeline", [])}
        t_fix = {e["text"]: e["seen"] for e in fix.get("text_timeline", [])}
        t_diff = sorted(t for t in set(t_reg) | set(t_fix) if t_reg.get(t) != t_fix.get(t))
        if d_reg != d_fix or t_diff:
            changed.append(f"  {name}/{scene}: defects -{len(d_reg - d_fix)} +{len(d_fix - d_reg)}; "
                           f"timeline texts changed {len(t_diff)} of {len(set(t_reg) | set(t_fix))}")
            changed += [f"    {t[:60]!r}: {t_reg.get(t)} -> {t_fix.get(t)}" for t in t_diff]
        g_reg = {group(w["detail"])[:2]: (group(w["detail"])[2], w) for w in reg["warnings"]}
        g_fix = {group(w["detail"])[:2]: (group(w["detail"])[2], w) for w in fix["warnings"]}
        for g in sorted(set(g_reg) | set(g_fix)):
            n_reg, n_fix = g_reg.get(g, (0, None))[0], g_fix.get(g, (0, None))[0]
            if n_reg != n_fix:
                rows.append((name, scene, fix, g_fix.get(g, (0, None))[1] or g_reg[g][1], n_reg, n_fix))
    out.append(f"scene reports whose defects or timeline differ: {sum(not c.startswith('    ') for c in changed)}")
    out += changed
    out.append(f"groups added or changed: {len(rows)} in {len({r[0] for r in rows})} renders")
    for i, (name, scene, _, w, n_reg, n_fix) in enumerate(rows, 1):
        out.append(f"  P{i:02d} {name}/{scene}: {n_reg} -> {n_fix} texts: {w['detail']}")
    text = "\n".join(out)
    print(text)
    (HERE / "posthoc.txt").write_text(text + "\n")
    if pages:
        (HERE / "review").mkdir(exist_ok=True)
        for i, (name, scene, fix, w, _, n_fix) in enumerate(rows, 1):
            if n_fix:
                group_sheet(fix, root / name / "render" / scene, w, f"P{i:02d} {name}/{scene}").save(
                    HERE / "review" / f"P{i:02d}.jpg", quality=90)
    return 0


def to_px(box: list[float], bounds: list[float], size: tuple[int, int]) -> tuple[float, float, float, float]:
    x0, y0, x1, y1 = bounds
    sx, sy = size[0] / (x1 - x0), size[1] / (y1 - y0)
    return (box[0] - x0) * sx, (y1 - box[3]) * sy, (box[2] - x0) * sx, (y1 - box[1]) * sy


if __name__ == "__main__":
    sys.exit(main())
