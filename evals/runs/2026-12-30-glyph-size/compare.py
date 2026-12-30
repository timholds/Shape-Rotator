"""EVAL TOOLING: the re-check in PLAN.md. This run's warm reports (this directory) against the reference checker's and
the cold run's, for measures 1 to 6, and the review sheets for 7. Run with the project's Python, from anywhere:

    python evals/runs/2026-12-30-glyph-size/compare.py --ref REF --cold COLD            # the measures
    python evals/runs/2026-12-30-glyph-size/compare.py --ref REF --cold COLD --pages    # also review/*.jpg

REF and COLD are the output roots of the reference and cold runs: jobs.txt's output paths, with this run's directory
replaced by them.
"""

import argparse
import ast
import json
import re
import statistics
import sys
import textwrap
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNS = HERE.parent
LAST = RUNS / "2026-12-30-text-timeline-tex-size"
sys.path.insert(0, str(RUNS.parent))
from render_check import _is_number_text  # noqa: E402

LIKE = (r"(?:, which draws? like Text at (?P<like>[0-9.]+)|; (?:its|their) smallest glyphs, which TeX set at "
        r"(?P<pt>[0-9.]+) pt of 10 \([^)]*\), draw like Text at (?P<glyph>[0-9.]+))?")
LIMIT = r" \(< (?P<limit>\d+)(?:, for a number on its own)?\)"
ONE = re.compile(rf"^(?P<cls>\w+)\((?P<text>.*)\) has font size (?P<size>[0-9.]+|None){LIKE}{LIMIT}$")
MANY = re.compile(rf"^(?P<n>\d+) (?P<cls>\w+) mobjects have font size (?P<size>[0-9.]+|None){LIKE}{LIMIT}: (?P<names>.*)$")
DESC = re.compile(r"(\w+)\(('(?:[^'\\]|\\.)*'|\"(?:[^\"\\]|\\.)*\"|[^()]*)\)")
SMALL = re.compile(r"\b(small|tiny|font size|too thin|px tall|hard to read|squint)", re.I)
NUMBER_CLASSES = {"DecimalNumber", "Integer"}
# The last review's judgements (2026-12-30-text-timeline-tex-size/REPORT.md): G from compare.txt, P from posthoc.txt
LAST_JUDGED = {
    "small": "G01 G02 G05 G07 G09 G10 G11 G12 G13 G14 G15 G23 G33 G34 G35 G39 G42 G50 G52 G59 G61 G62 P01 P02",
    "mixed": "G26 G28 G30 G47 P06 P07 P08",
    "fine": "G03 G04 G06 G08 G16 G17 G18 G19 G20 G21 G22 G24 G25 G27 G29 G31 G32 G36 G37 G38 G40 G41 G43 G44 G45 "
            "G46 G48 G49 G51 G53 G54 G55 G56 G57 G58 G60 P03 P04 P05 P09 P10",
}


@dataclass
class Group:
    """A tiny_text warning: its class, nominal size, count, size Text would draw its smallest glyph at, the TeX size
    of that glyph (None if not TeX or not known), and the texts it names (cut at 3)."""

    cls: str
    size: float | None
    n: int
    draws_as: float
    pt: float | None
    names: list[tuple[str, str]]
    descs: list[str]  # the names as the report writes them, as in keyframe boxes
    cut: bool
    detail: str

    @property
    def script(self) -> bool:
        return self.pt is not None and self.pt < 10


def parse(detail: str) -> Group:
    m = ONE.match(detail) or MANY.match(detail)
    if m is None:
        raise ValueError(f"unparsed tiny_text detail: {detail}")
    d = m.groupdict()
    size = None if d["size"] == "None" else float(d["size"])
    draws_as = float(d["glyph"] or d["like"] or d["size"])
    found = [(m.group(0), m.group(1), m.group(2)) for m in DESC.finditer(d["names"] if "names" in d else
                                                                         f"{d['cls']}({d['text']})")]
    cut = "names" in d and d["names"].endswith(", ...")
    return Group(d["cls"], size, int(d.get("n") or 1), draws_as, float(d["pt"]) if d["pt"] else None,
                 [(c, text(v)) for _, c, v in found], [desc for desc, _, _ in found], cut, detail)


def text(value: str) -> str:
    return ast.literal_eval(value) if value[:1] in "'\"" else value


def is_lone_number(g: Group, name: tuple[str, str]) -> bool:
    return g.cls in NUMBER_CLASSES or (name[0] != "SingleStringMathTex" and _is_number_text(name[1]))


def renders(ref_root: Path, cold_root: Path):
    """(name, scene, warm, reference, cold report) for each scene of each line of jobs.txt, in order."""
    for line in (HERE / "jobs.txt").read_text().splitlines():
        _, out = line.split()
        warm_dir = RUNS / out
        rel = warm_dir.relative_to(HERE)
        name = str(rel.parent)
        reports = [{p.parent.name: json.loads(p.read_text()) for p in d.glob("*/report.json")}
                   for d in (warm_dir, ref_root / rel, cold_root / rel)]
        for scene in sorted(set().union(*reports), key=lambda s: next(r[s] for r in reports if s in r)["order"]):
            yield (name, scene, *(r.get(scene) for r in reports))


def defect_key(d: dict) -> tuple:
    return d["kind"], d["first_t"], d["first_at"], d["last_t"], d["detail"]


def warning_key(w: dict) -> tuple:
    return w["detail"], w["first_t"], w["first_at"], w["last_t"], w["worst_t"]


def last_review() -> dict[tuple, list[str]]:
    """(render, scene, class, size) -> the last review's ids and judgements of the groups it judged there."""
    judged = {i: j for j, ids in LAST_JUDGED.items() for i in ids.split()}
    found: dict[tuple, list[str]] = {}
    for path, pattern in ((LAST / "compare.txt", r"^  (G\d\d) (\S+)/(\w+) t=[0-9.]+: (.*)$"),
                          (LAST / "posthoc.txt", r"^  (P\d\d) (\S+)/(\w+): \d+ -> \d+ texts: (.*)$")):
        for line in path.read_text().splitlines():
            if m := re.match(pattern, line):
                g = parse(m.group(4))
                found.setdefault((m.group(2), m.group(3), g.cls, g.size), []).append(f"{m.group(1)} {judged[m.group(1)]}")
    return found


def critic_complaints():
    """The critic and audit issues of the last review's measure 6: category unreadable, saying text is too small."""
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
    ap.add_argument("--ref", type=Path, required=True)
    ap.add_argument("--cold", type=Path, required=True)
    ap.add_argument("--pages", action="store_true")
    args = ap.parse_args()
    rows = list(renders(args.ref, args.cold))
    out = []

    out.append("## 1. Parity with the reference; checker errors and tex_unread")
    n_diff = 0
    for name, scene, warm, ref, cold in rows:
        if not warm or not ref or not cold or not warm["status"] == ref["status"] == cold["status"]:
            n_diff += 1
            out.append(f"STATUS {name}/{scene}: " + ", ".join(f"{k} {r and r['status']}" for k, r in
                                                              (("warm", warm), ("reference", ref), ("cold", cold))))
            continue
        a, b = {defect_key(d) for d in warm["defects"]}, {defect_key(d) for d in ref["defects"]}
        diffs = [f"NEW defect {d}" for d in sorted(a - b)] + [f"GONE defect {d}" for d in sorted(b - a)]
        if warm["text_timeline"] != ref["text_timeline"]:
            diffs.append("text timeline differs")
        if warm["n_keyframes"] != ref["n_keyframes"]:
            diffs.append(f"keyframes {ref['n_keyframes']} -> {warm['n_keyframes']}")
        n_diff += len(diffs)
        out += [f"  {name}/{scene}: {d}" for d in diffs]
    runs = {"warm": [x[2] for x in rows], "reference": [x[3] for x in rows], "cold": [x[4] for x in rows]}
    errors = {k: sum(len(r["checker_errors"]) for r in rs if r) for k, rs in runs.items()}
    unread = {k: sum(r.get("tex_unread", 0) for r in runs[k] if r) for k in ("warm", "cold")}
    out.append(f"scene reports: {len(rows)}; differences: {n_diff}; checker errors: {errors}; tex_unread: {unread}")
    for name, scene, warm, _, cold in rows:
        for which, r in (("warm", warm), ("cold", cold)):
            for e in (r or {}).get("checker_errors", []):
                out.append(f"  ERROR {which} {name}/{scene}: {e['summary']}")

    out.append("\n## 2. Overhead")
    ok = [(w, r, c) for _, _, w, r, c in rows if w and r and c and w["status"] == "ok" and w["render_wall_s"]]
    for i, k in ((0, "warm"), (2, "cold"), (1, "reference")):
        share = statistics.median(100 * x[i]["check_overhead_s"] / x[i]["render_wall_s"] for x in ok)
        out.append(f"median overhead, {k}: {share:.1f}%; total check {sum(x[i]['check_overhead_s'] for x in ok):.0f} s,"
                   f" render {sum(x[i]['render_wall_s'] for x in ok):.0f} s")
    out.append(f"cold run's excess over warm: {sum(c['check_overhead_s'] - w['check_overhead_s'] for w, _, c in ok):.0f} s")

    out.append("\n## 3. Cold warnings against warm")
    cold_diff = [(n, s) for n, s, w, _, c in rows if w and c and
                 sorted(map(warning_key, w["warnings"])) != sorted(map(warning_key, c["warnings"]))]
    out.append(f"scene reports whose warnings differ: {len(cold_diff)}")
    out += [f"  {n}/{s}" for n, s in cold_diff]

    out.append("\n## 4. Groups, classed")
    judged = last_review()
    script, unmatched, dropped, changed = [], [], [], []
    warned_ref, warned_warm = set(), set()
    for name, scene, warm, ref, _ in rows:
        if not warm or not ref:
            continue
        gw = [(parse(w["detail"]), w) for w in warm["warnings"]]
        gr = [parse(w["detail"]) for w in ref["warnings"]]
        warned_warm |= {name} if gw else set()
        warned_ref |= {name} if gr else set()
        base = [g for g, _ in gw if not g.script]
        script += [(name, scene, g, w, warm) for g, w in gw if g.script]
        for g in base:
            match = [r for r in gr if (r.cls, r.size) == (g.cls, g.size) and abs(r.draws_as - g.draws_as) <= 0.1]
            if not match:
                unmatched.append((name, scene, g))
            elif match[0].n != g.n:
                changed.append((name, scene, match[0], g))
        for r in gr:
            if any((g.cls, g.size) == (r.cls, r.size) and abs(r.draws_as - g.draws_as) <= 0.1 for g in base):
                continue
            into = [g for g, _ in gw if g.script and (g.cls, g.size) == (r.cls, r.size)]
            moved = {t for g in into for t in g.names}
            why = []
            for t in r.names:
                if is_lone_number(r, t) and 17 <= r.draws_as < 18:
                    why.append("number")
                elif t in moved:
                    why.append("scripts")
                elif any(g.cut for g in into):
                    why.append("scripts? (a script group's names are cut)")
                else:
                    why.append("UNEXPLAINED")
            dropped.append((name, scene, r, why, judged.get((name, scene, r.cls, r.size), ["not judged"])))
    out.append(f"script groups: {len(script)} in {len({s[0] for s in script})} renders")
    out.append(f"base groups with no reference group within 0.1: {len(unmatched)}")
    out += [f"  UNMATCHED {n}/{s}: {g.detail}" for n, s, g in unmatched]
    out.append(f"base groups matched, with a different count: {len(changed)}")
    out += [f"  {n}/{s}: {r.n} -> {g.n}: {g.detail}" for n, s, r, g in changed]
    unexplained = [d for d in dropped if "UNEXPLAINED" in d[3]]
    out.append(f"dropped reference groups: {len(dropped)}; with a text not explained: {len(unexplained)}")
    for name, scene, r, why, last in dropped:
        cut = " (names cut)" if r.cut else ""
        out.append(f"  DROPPED {name}/{scene} [{'; '.join(last)}] {why}{cut}: {r.detail}")
    out.append("\n## 5. Critic small-text complaints (judge each against the warnings listed)")
    by_name: dict[str, list] = {}
    for name, scene, warm, ref, _ in rows:
        by_name.setdefault(name, []).append((scene, warm, ref))
    for name, which, issue in critic_complaints():
        out.append(f"* {name} ({which}, {issue['severity']}): {issue['problem']}")
        for _scene, warm, ref in by_name.get(name, []):
            out.append(f"    reference: {[w['detail'] for w in ref['warnings']] if ref else None}")
            out.append(f"    warm:      {[w['detail'] for w in warm['warnings']] if warm else None}")

    out.append("\n## 6. Renders with a tiny_text warning: reference "
               f"{len(warned_ref)}, warm {len(warned_warm)} of {len({n for n, *_ in rows})}")

    out.append("\n## 7. Script groups for review (G); [same as ...]: the same group in another render of the scene")
    first: dict[tuple, str] = {}
    for i, (name, scene, g, w, _) in enumerate(script, 1):
        twin = first.setdefault(sibling(name, scene, g), f"G{i:02d}")
        same = "" if twin == f"G{i:02d}" else f" [same as {twin}]"
        out.append(f"  G{i:02d}{same} {name}/{scene} t={w['worst_t']}: {g.detail}")

    report = "\n".join(out)
    print(report)
    (HERE / "compare.txt").write_text(report + "\n")
    if args.pages:
        review = HERE / "review"
        review.mkdir(exist_ok=True)
        distinct = [(f"G{i:02d}", *s) for i, s in enumerate(script, 1) if first[sibling(s[0], s[1], s[2])] == f"G{i:02d}"]
        tiles = [group_tile(warm, HERE / name / "render" / scene, g, w, f"{gid} {name}/{scene}")
                 for gid, name, scene, g, w, warm in distinct]
        pages: list[list] = [[]]
        for t in tiles:  # pages short enough to be viewed unscaled, so a 1x crop is seen at its size
            if pages[-1] and sum(x.height for x in pages[-1]) + t.height > PAGE_HEIGHT:
                pages.append([])
            pages[-1].append(t)
        for p, page in enumerate(pages, 1):
            stack(page).save(review / f"R{p:02d}.jpg", quality=90)
    return 0


def sibling(name: str, scene: str, g: Group) -> tuple:
    """A group's identity across the renders of one scene, which are judged once: renders 01 and 02 of a part, or the
    arms of a v2set prompt (v2set/<prompt>/<arm>)."""
    kind, job, *_ = name.split("/")
    base = f"{kind}/{job}" if kind == "v2set" else re.sub(r"/\d\d$", "", name)
    return base, scene, g.cls, g.size, g.draws_as, tuple(g.names)


# --------------------------------------------------------------------------- review sheets (measure 7)

PAGE_HEIGHT = 1400  # px: a review page this tall or less is viewed without scaling


def group_tile(report: dict, scene_dir: Path, g: Group, w: dict, title: str):
    """One group for review: its first named text at 1x, as a viewer at 854x480 sees it (with a margin of the frame
    around it), above the same at up to x2 to find its smallest glyphs. The judgement is made on the 1x view."""
    from PIL import Image

    kf = [k for k in report["keyframes"] if k["t"] <= w["worst_t"] + 1e-6][-1]
    img = Image.open(scene_dir / kf["file"]).convert("RGB")
    box = next(b for b in kf["boxes"] if b["desc"] == g.descs[0])
    x0, y0, x1, y1 = to_px(box["box"], kf["bounds"], img.size)
    crop = img.crop((max(0, int(x0) - 24), max(0, int(y0) - 12), min(img.width, int(x1) + 24), min(img.height, int(y1) + 12)))
    zoom = min(2, 1000 / crop.width)
    big = crop.resize((round(crop.width * zoom), round(crop.height * zoom)), Image.LANCZOS)
    more = f" (+{g.n - 1} more)" if g.n > 1 else ""
    return sheet(textwrap.wrap(f"{title} t={kf['t']}: {g.cls} at {g.size}, smallest glyphs {g.pt:g} pt, like Text at "
                               f"{g.draws_as}: {g.descs[0]}{more}", 120), [crop, big])


def stack(tiles: list):
    from PIL import Image

    page = Image.new("RGB", (max(t.width for t in tiles), sum(t.height for t in tiles)), (30, 30, 30))
    y = 0
    for t in tiles:
        page.paste(t, (0, y))
        y += t.height
    return page


def sheet(head: list[str], tiles: list):
    """Tiles one above the other at their own size, under a heading as wide as it needs."""
    from PIL import Image, ImageDraw, ImageFont

    font = ImageFont.load_default(size=14)
    w = max([t.width for t in tiles] + [round(font.getlength(line)) for line in head]) + 16
    page = Image.new("RGB", (w, 18 * len(head) + sum(t.height + 6 for t in tiles) + 18), (30, 30, 30))
    draw = ImageDraw.Draw(page)
    y = 6
    for line in head:
        draw.text((8, y), line, fill=(240, 240, 240), font=font)
        y += 18
    for t in tiles:
        page.paste(t, (8, y))
        y += t.height + 6
    return page


def to_px(box: list[float], bounds: list[float], size: tuple[int, int]) -> tuple[float, float, float, float]:
    x0, y0, x1, y1 = bounds
    sx, sy = size[0] / (x1 - x0), size[1] / (y1 - y0)
    return (box[0] - x0) * sx, (y1 - box[3]) * sy, (box[2] - x0) * sx, (y1 - box[1]) * sy


if __name__ == "__main__":
    sys.exit(main())
