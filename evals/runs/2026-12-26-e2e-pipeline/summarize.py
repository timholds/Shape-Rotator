"""The automatic measures of PLAN.md, from the job directories the pipeline wrote.

Usage:
  python evals/runs/2026-12-26-e2e-pipeline/summarize.py JOBS_DIR [--json OUT.json]

Reads JOBS_DIR/<prompt id>/result.json, scenes/*/outcome.json and calls.jsonl. Prints one table per
job and the pooled measures; the graded measures (rubric, content errors, critic validity, layout)
are not here: they need someone to look at the frames.
"""

from __future__ import annotations

import argparse
import json
import statistics
from pathlib import Path


def scene_measures(s: dict) -> dict:
    renders = s["renders"]
    ran = [r for r in renders if r.get("rendered", True)]
    ok = [r for r in ran if r["ok"]]
    critiques = s.get("critiques") or []
    first_crit = critiques[0] if critiques else None
    # the author's own loop ends at the last ok render before the first critique
    before_critic = [r for r in ok if first_crit is None or r["index"] <= first_crit["render"]]
    serious = lambda c: [i for i in c["issues"] if i["severity"] in ("blocker", "major")]  # noqa: E731
    return {
        "name": s["name"], "status": s["status"], "error": s["error"],
        "renders": len(ran), "render_errors": len(ran) - len(ok), "prechecks_failed": len(renders) - len(ran),
        "first_render_ok": bool(ran) and ran[0]["ok"],
        "findings_first_ok": ok[0]["n_findings"] if ok else None,
        "findings_before_critic": before_critic[-1]["n_findings"] if before_critic else None,
        "findings_final": s["final_findings"],
        "critic_serious": len(serious(first_crit)) if first_crit else None,
        "critic_minor": len(first_crit["issues"]) - len(serious(first_crit)) if first_crit else None,
        "revised_after_critic": bool(first_crit) and s["final_render"] != first_crit["render"],
        "audit_serious": len(serious(s["audit"])) if s.get("audit") else None,
        "duration_s": s["duration_s"], "lookups": s.get("lookups", 0), "wall_s": s["wall_s"],
    }


def job_measures(job: Path) -> dict:
    result = json.loads((job / "result.json").read_text())
    board = json.loads((job / "storyboard.json").read_text()) if (job / "storyboard.json").exists() else None
    calls = [json.loads(x) for x in (job / "calls.jsonl").read_text().splitlines()] if (job / "calls.jsonl").exists() else []
    planned = [sum(b["seconds"] for b in sc["beats"]) for sc in board["scenes"]] if board else []
    scenes = [scene_measures(s) for s in result["scenes"]]
    for m, p in zip(scenes, planned, strict=False):
        m["planned_s"] = p
    return {
        "id": job.name, "status": result["status"], "error": result["error"], "title": result.get("title"),
        "scenes": scenes, "planner_calls": sum(c["tag"] == "planner" and "usage" in c for c in calls),
        "video_s": result.get("video_s"), "planned_s": sum(planned) if planned else None,
        "wall_s": result["wall_s"], "usage": result["usage"],
        "stop_reasons": sorted({c.get("stop_reason") for c in calls if "usage" in c} - {None}),
        "call_errors": sum("error" in c for c in calls),
        "served_by": sorted({c["model"] for c in calls if "model" in c}),
    }


def share(xs: list[bool]) -> str:
    return f"{sum(xs)}/{len(xs)}" if xs else "-"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("jobs", type=Path)
    parser.add_argument("--json", type=Path)
    args = parser.parse_args(argv)
    jobs = [job_measures(p.parent) for p in sorted(args.jobs.glob("*/result.json"))]
    if not jobs:
        raise SystemExit(f"no jobs under {args.jobs}")

    for j in jobs:
        u = j["usage"]["total"]
        print(f"## {j['id']}: {j['status']}" + (f" ({j['error']})" if j["error"] else ""))
        print(f"{j['title']!r}: {len(j['scenes'])} scenes, {j['video_s']}s of video (planned {j['planned_s']}s), "
              f"{j['wall_s'] / 60:.1f} min, {u['calls']} calls, ${u['cost_usd']:.2f}, planner calls {j['planner_calls']}, "
              f"served by {', '.join(j['served_by'])}")
        print("| scene | status | renders (errors) | first ok | findings: first ok / before critic / final "
              "| critic serious (minor) | revised | audit serious | length (planned) | lookups |")
        print("|---|---|---|---|---|---|---|---|---|---|")
        for s in j["scenes"]:
            print(f"| {s['name']} | {s['status']} | {s['renders']} ({s['render_errors']}) | {s['first_render_ok']} "
                  f"| {s['findings_first_ok']} / {s['findings_before_critic']} / {s['findings_final']} "
                  f"| {s['critic_serious']} ({s['critic_minor']}) | {s['revised_after_critic']} | {s['audit_serious']} "
                  f"| {s['duration_s']} ({s.get('planned_s')}) | {s['lookups']} |")
        print()

    scenes = [s for j in jobs for s in j["scenes"]]
    done = [s for s in scenes if s["status"] == "ok"]
    critiqued = [s for s in done if s["critic_serious"] is not None]
    renders = [s["renders"] for s in scenes]
    costs = [j["usage"]["total"]["cost_usd"] for j in jobs]
    walls = [j["wall_s"] / 60 for j in jobs]
    pooled = {
        "jobs_ok": share([j["status"] == "ok" for j in jobs]),
        "scenes_ok": share([s["status"] == "ok" for s in scenes]),
        "first_render_ok": share([s["first_render_ok"] for s in scenes]),
        "renders_per_scene_median_max": (statistics.median(renders), max(renders)) if renders else None,
        "first_ok_render_had_findings": share([s["findings_first_ok"] > 0 for s in done]),
        "zero_findings_before_critic": share([s["findings_before_critic"] == 0 for s in done]),
        "zero_findings_final": share([s["findings_final"] == 0 for s in done]),
        "critic_serious_in_round_1": share([s["critic_serious"] > 0 for s in critiqued]),
        "critic_serious_issues_round_1": sum(s["critic_serious"] for s in critiqued),
        "audit_serious_issues": sum(s["audit_serious"] or 0 for s in done),
        "cost_per_video_usd": [round(c, 2) for c in costs],
        "wall_per_video_min": [round(w, 1) for w in walls],
        "tokens": {k: sum(j["usage"]["total"][k] for j in jobs) for k in
                   ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens", "output_tokens")},
        "cost_by_role_usd": {r: round(sum(j["usage"][r]["cost_usd"] for j in jobs), 2)
                             for r in ("planner", "author", "critic", "audit")},
        "unpriced_calls": sum(j["usage"]["total"]["unpriced_calls"] for j in jobs),
        "call_errors": sum(j["call_errors"] for j in jobs),
    }
    print("## Pooled")
    for k, v in pooled.items():
        print(f"- {k}: {v}")
    if args.json:
        args.json.write_text(json.dumps({"jobs": jobs, "pooled": pooled}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
