"""EVAL TOOLING: the re-check in PLAN.md. This run's reports (this directory: the second run) against the committed
reports of 2026-12-30-glyph-size (the reference) and the first run's, and against that run's review. Run with the
project's Python, from anywhere:

    python evals/runs/2026-12-30-script-kinds/compare.py --first FIRST

FIRST is the output root of the first run: jobs.txt's output paths, with this run's directory replaced by it.
"""

import argparse
import importlib.util
import json
import re
import statistics
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNS = HERE.parent
LAST = RUNS / "2026-12-30-glyph-size"
sys.path.insert(0, str(RUNS.parent))
from render_check import (  # noqa: E402
    _KIND_WHY,
    MIN_SCRIPT_SIZE,
    SCRIPT_RATIO,
    TEX_NORMAL_PT,
)

KIND = {why: kind for kind, why in _KIND_WHY.items()}
LIKE = (r"(?:, which draws? like Text at (?P<like>[0-9.]+)|; (?:its|their) glyphs that TeX set at (?P<pt>[0-9.]+) pt "
        r"of 10 \((?P<why>[^)]*)\) draw like Text at (?P<glyph>[0-9.]+))?")
LIMIT = r" \(< (?P<limit>\d+)(?:, for a number on its own|, for a sub- or superscript)?\)"
ONE = re.compile(rf"^(?P<cls>\w+)\((?P<text>.*)\) has font size (?P<size>[0-9.]+|None){LIKE}{LIMIT}$")
MANY = re.compile(rf"^(?P<n>\d+) (?P<cls>\w+) mobjects have font size (?P<size>[0-9.]+|None){LIKE}{LIMIT}: (?P<names>.*)$")
# PLAN.md: the judged groups predicted to stay warned
PREDICTED_KEPT = set(
    "G04 G26 G28 G46 G47 G57 G62 G63 G64 G70 G74 G94 G101 G102 G103 G104 G105 G106 G107 G110 G111 G117 G120 G128 G131 "
    "G132 G138 G140 G141 G144 G145 G147 G149 G164 G166 G167 G169 G170 G172 G173 G175 G176".split())


@dataclass
class Group:
    """A tiny_text warning of the changed checker: its class, nominal size, count, the size Text would draw its
    glyphs at, their TeX size and kind (None if not TeX, or at the normal size), and its limit."""

    cls: str
    size: float | None
    n: int
    draws_as: float
    pt: float | None
    kind: str | None
    limit: int
    detail: str


def parse(detail: str) -> Group:
    m = ONE.match(detail) or MANY.match(detail)
    if m is None:
        raise ValueError(f"unparsed tiny_text detail: {detail}")
    d = m.groupdict()
    return Group(d["cls"], None if d["size"] == "None" else float(d["size"]), int(d.get("n") or 1),
                 float(d["glyph"] or d["like"] or d["size"]), float(d["pt"]) if d["pt"] else None,
                 KIND[d["why"]] if d["why"] else None, int(d["limit"]), detail)


def load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


last = load(LAST / "compare.py", "glyph_size_compare")  # the reference's warning format, and the critic complaints


def same(a, b) -> bool:
    """Whether two groups, of either checker, are of one class, nominal size and drawn size."""
    return (a.cls, a.size) == (b.cls, b.size) and abs(a.draws_as - b.draws_as) <= 0.05


def renders(first_root: Path):
    """(name, scene, second, reference, first report) for each scene of each line of jobs.txt, in order."""
    for line in (HERE / "jobs.txt").read_text().splitlines():
        _, out = line.split()
        second_dir = RUNS / out
        rel = second_dir.relative_to(HERE)
        reports = [{p.parent.name: json.loads(p.read_text()) for p in d.glob("*/report.json")}
                   for d in (second_dir, LAST / rel, first_root / rel)]
        for scene in sorted(set().union(*reports), key=lambda s: next(r[s] for r in reports if s in r)["order"]):
            yield (str(rel.parent), scene, *(r.get(scene) for r in reports))


def judged():
    """The last run's review: {G: (the G it was judged with, render, scene, its group)} for all its script groups, and
    {G: (verdict, note)} for the distinct ones."""
    groups, verdicts = {}, {}
    for line in (LAST / "compare.txt").read_text().split("\n## 7.")[1].splitlines():
        if m := re.match(r"^  (G\d+)(?: \[same as (G\d+)\])? (\S+)/(\w+) t=[0-9.]+: (.*)$", line):
            groups[m[1]] = (m[2] or m[1], m[3], m[4], last.parse(m[5]))
    for line in (LAST / "review" / "verdicts.tsv").read_text().splitlines():
        if line.startswith("G"):
            gid, verdict, _, note = line.split("\t")
            verdicts[gid] = (verdict, note)
    assert {twin for twin, *_ in groups.values()} == set(verdicts)
    return groups, verdicts


def number(gid: str) -> int:
    return int(gid[1:])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--first", type=Path, required=True)
    args = ap.parse_args()
    rows = list(renders(args.first))
    out = []

    out.append("## 1. Parity with the reference; checker errors and tex_unread")
    n_diff = 0
    for name, scene, second, ref, first in rows:
        if not second or not ref or not first or not second["status"] == ref["status"] == first["status"]:
            n_diff += 1
            out.append(f"STATUS {name}/{scene}: " + ", ".join(f"{k} {r and r['status']}" for k, r in
                                                              (("second", second), ("reference", ref), ("first", first))))
            continue
        a, b = {last.defect_key(d) for d in second["defects"]}, {last.defect_key(d) for d in ref["defects"]}
        diffs = [f"NEW defect {d}" for d in sorted(a - b)] + [f"GONE defect {d}" for d in sorted(b - a)]
        if second["text_timeline"] != ref["text_timeline"]:
            diffs.append("text timeline differs")
        if second["n_keyframes"] != ref["n_keyframes"]:
            diffs.append(f"keyframes {ref['n_keyframes']} -> {second['n_keyframes']}")
        n_diff += len(diffs)
        out += [f"  {name}/{scene}: {d}" for d in diffs]
    runs = {"second": [x[2] for x in rows], "reference": [x[3] for x in rows], "first": [x[4] for x in rows]}
    errors = {k: sum(len(r["checker_errors"]) for r in rs if r) for k, rs in runs.items()}
    unread = {k: sum(r.get("tex_unread", 0) for r in rs if r) for k, rs in runs.items()}
    out.append(f"scene reports: {len(rows)}; differences: {n_diff}; checker errors: {errors}; tex_unread: {unread}")
    for name, scene, second, _, first in rows:
        for which, r in (("second", second), ("first", first)):
            for e in (r or {}).get("checker_errors", []):
                out.append(f"  ERROR {which} {name}/{scene}: {e['summary']}")

    out.append("\n## 2. Overhead (the reference's is as its reports recorded it, in an earlier session)")
    ok = [(s, r, f) for _, _, s, r, f in rows if s and r and f and s["status"] == "ok" and s["render_wall_s"]]
    for i, k in ((0, "second"), (2, "first"), (1, "reference")):
        share = statistics.median(100 * x[i]["check_overhead_s"] / x[i]["render_wall_s"] for x in ok)
        out.append(f"median overhead, {k}: {share:.1f}%; total check {sum(x[i]['check_overhead_s'] for x in ok):.0f} s,"
                   f" render {sum(x[i]['render_wall_s'] for x in ok):.0f} s")
    out.append(f"first run's excess over the second: {sum(f['check_overhead_s'] - s['check_overhead_s'] for s, _, f in ok):.0f} s")

    out.append("\n## 3. First-run warnings against the second run's")
    differ = [(n, s) for n, s, second, _, first in rows if second and first and
              sorted(map(last.warning_key, second["warnings"])) != sorted(map(last.warning_key, first["warnings"]))]
    out.append(f"scene reports whose warnings differ: {len(differ)}")
    out += [f"  {n}/{s}" for n, s in differ]

    out.append("\n## 4. Groups against the reference's")
    now_by_scene: dict[tuple, list[Group]] = {}
    unmatched, base_changed, dropped, unexplained, fewer, by_kind = [], [], [], [], [], Counter()
    warned_ref, warned_now, with_base = set(), set(), set()
    for name, scene, second, ref, _ in rows:
        if not second or not ref:
            continue
        now = now_by_scene[name, scene] = [parse(w["detail"]) for w in second["warnings"]]
        was = [last.parse(w["detail"]) for w in ref["warnings"]]
        warned_now |= {name} if now else set()
        warned_ref |= {name} if was else set()
        with_base |= {name} if any(g.kind is None for g in now) else set()
        by_kind.update(g.kind or "normal size, or not TeX" for g in now)
        unmatched += [(name, scene, g) for g in now if not any(same(g, r) for r in was)]
        for r in was:
            kept = [g for g in now if same(g, r)]
            n_now = sum(g.n for g in kept)
            if not r.script:
                if n_now != r.n or any(g.kind for g in kept):
                    base_changed.append((name, scene, r, kept))
            elif not kept:
                dropped.append((name, scene, r))
                plain = SCRIPT_RATIO[0] <= r.pt / TEX_NORMAL_PT <= SCRIPT_RATIO[1]
                if not (plain and r.draws_as >= MIN_SCRIPT_SIZE):
                    unexplained.append((name, scene, r))
            elif n_now != r.n:
                fewer.append((name, scene, r, kept))
    out.append(f"warnings now, by kind: {dict(by_kind)}")
    out.append(f"warnings with no reference group of the same class, nominal size and drawn size: {len(unmatched)}")
    out += [f"  UNMATCHED {n}/{s}: {g.detail}" for n, s, g in unmatched]
    out.append(f"reference base groups (normal size, or not TeX) changed: {len(base_changed)}")
    out += [f"  CHANGED {n}/{s}: {r.detail} -> {[g.detail for g in kept]}" for n, s, r, kept in base_changed]
    out.append(f"reference script groups dropped: {len(dropped)}; not explained (script size, drawn at "
               f"{MIN_SCRIPT_SIZE} or more): {len(unexplained)}")
    out += [f"  UNEXPLAINED {n}/{s}: {r.detail}" for n, s, r in unexplained]
    out.append(f"reference script groups kept with another count: {len(fewer)}")
    out += [f"  {n}/{s}: {r.n} -> {[(g.kind, g.n) for g in kept]}: {r.detail}" for n, s, r, kept in fewer]

    out.append("\n## 5. The last run's review, joined")
    groups, verdicts = judged()
    kept_as: dict[str, list[Group]] = {}
    for gid, (_, name, scene, r) in groups.items():
        kept_as[gid] = [g for g in now_by_scene.get((name, scene), []) if same(g, r)]
    for gid, (twin, *_) in groups.items():
        if bool(kept_as[gid]) != bool(kept_as[twin]) or {g.kind for g in kept_as[gid]} != {g.kind for g in kept_as[twin]}:
            out.append(f"  SIBLINGS DIFFER: {gid} and {twin}")
    table: dict[tuple, list[str]] = {}
    for gid in sorted(verdicts, key=number):
        kinds = "+".join(sorted({g.kind or "normal" for g in kept_as[gid]})) or "dropped"
        table.setdefault((verdicts[gid][0], kinds), []).append(f"{gid}({groups[gid][3].draws_as:g})")
    for (verdict, kinds), ids in sorted(table.items()):
        out.append(f"  {verdict:6} {kinds:16} {len(ids):3}: {' '.join(ids)}")
    kept = {gid for gid in verdicts if kept_as[gid]}
    out.append(f"distinct groups: {len(verdicts)}; kept {len(kept)}, dropped {len(verdicts) - len(kept)}")
    out.append(f"kept, not predicted: {sorted(kept - PREDICTED_KEPT, key=number)}; "
               f"predicted kept, dropped: {sorted(PREDICTED_KEPT - kept, key=number)}")
    for gid in sorted(kept ^ PREDICTED_KEPT, key=number):
        out.append(f"    {gid} [{verdicts[gid][0]}: {verdicts[gid][1]}] was: {groups[gid][3].detail}")
        out += [f"        now: {g.detail}" for g in kept_as[gid]]
    count = Counter(verdicts[gid][0] for gid in kept)
    judged_kept = count["small"] + count["mixed"] + count["fine"]
    out.append(f"of the kept: {dict(count)}; judged small {count['small']} of {judged_kept} "
               f"({count['small'] / judged_kept:.2f}; {(count['small'] + count['mixed']) / judged_kept:.2f} with mixed)")
    lost = [gid for gid in verdicts if verdicts[gid][0] in ("small", "mixed") and gid not in kept]
    out.append(f"judged small or mixed and dropped: {sorted(lost, key=number)}")
    out.append("kept groups, as now warned:")
    for gid in sorted(kept, key=number):
        out += [f"  {gid} [{verdicts[gid][0]}] {groups[gid][1]}/{groups[gid][2]}: {g.detail}" for g in kept_as[gid]]

    out.append("\n## 6. Critic small-text complaints (judge each against the warnings listed)")
    by_name: dict[str, list] = {}
    for name, scene, second, ref, _ in rows:
        by_name.setdefault(name, []).append((scene, second, ref))
    for name, which, issue in last.critic_complaints():
        out.append(f"* {name} ({which}, {issue['severity']}): {issue['problem']}")
        for _scene, second, ref in by_name.get(name, []):
            was, now = [w["detail"] for w in ref["warnings"]] if ref else None, [w["detail"] for w in second["warnings"]] if second else None
            out.append(f"    reference: {was}")
            out.append(f"    now:       {now}")

    out.append(f"\n## 7. Renders with a tiny_text warning: reference {len(warned_ref)}, now {len(warned_now)} "
               f"of {len({n for n, *_ in rows})}")
    out.append(f"no longer warned: {sorted(warned_ref - warned_now)}; newly warned: {sorted(warned_now - warned_ref)}")
    script_only = sorted(warned_now - with_base)
    by_render: dict[str, set] = {}
    for gid, (twin, name, _, _) in groups.items():
        if kept_as[gid]:
            by_render.setdefault(name, set()).add(verdicts[twin][0])
    weak = [n for n in script_only if not by_render.get(n, set()) & {"small", "mixed"}]
    out.append(f"warned now: with a group at normal size or not TeX {len(with_base)}; with script groups only "
               f"{len(script_only)}, of which none judged small or mixed: {weak}")

    report = "\n".join(out)
    print(report)
    (HERE / "compare.txt").write_text(report + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
