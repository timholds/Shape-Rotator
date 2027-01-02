"""Command line.

  python -m pipeline make "QUESTION" --out DIR [--set KEY=VALUE ...] [--fresh]
  python -m pipeline batch PROMPTS.yaml --out DIR [--only ID ...] [--set KEY=VALUE ...] [--fresh]
  python -m pipeline render SCENE.py --scene NAME --out DIR     the author's render tool, by hand
  python -m pipeline lookup NAME                                the author's lookup tool, by hand

--set takes PipelineConfig fields (max_renders=3, critic_rounds=0, quality=medium) and role fields
prefixed with the role (scene_effort=medium, critic_model=claude-sonnet-5-6). PROMPTS.yaml holds
`prompts: [{id: ..., prompt: ...}, ...]`; each prompt's job goes in DIR/ID.
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import sys
from pathlib import Path

from .config import PipelineConfig, RoleConfig


def parse_overrides(pairs: list[str]) -> dict:
    fields = {f.name: f for f in dataclasses.fields(PipelineConfig)}
    role_fields = {f.name: f for f in dataclasses.fields(RoleConfig)}
    out = {}
    for pair in pairs:
        key, sep, raw = pair.partition("=")
        if not sep:
            raise SystemExit(f"--set wants KEY=VALUE, not {pair!r}")
        role, _, sub = key.partition("_")
        if role in ("planner", "scene", "critic") and sub in role_fields:
            kind = role_fields[sub].type
        elif key in fields and key not in ("planner", "scene", "critic"):
            kind = fields[key].type
        else:
            raise SystemExit(f"unknown setting {key!r}")
        out[key] = _coerce(raw, kind, key)
    return out


def _coerce(raw: str, kind: str, key: str):
    try:
        if kind == "bool":
            if raw.lower() not in ("true", "false", "1", "0", "yes", "no"):
                raise ValueError
            return raw.lower() in ("true", "1", "yes")
        if kind == "int":
            return int(raw)
        if kind == "float":
            return float(raw)
        return raw
    except ValueError:
        raise SystemExit(f"{key} wants a {kind}, not {raw!r}") from None


def _print_result(result: dict) -> None:
    u = result["usage"]["total"]
    print(f"{result['status']}: {result.get('video', '(no video)')} "
          f"[{result['wall_s']}s, {u['calls']} calls, ~${u['cost_usd']:.2f}]")
    if result["error"]:
        print("  error:", result["error"])
    for s in result["scenes"]:
        note = s["error"] or f"{len(s['renders'])} renders, {s['final_findings']} layout findings at the end"
        print(f"  {s['name']}: {s['status']} ({note})")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m pipeline", description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    make = sub.add_parser("make", help="make one video")
    make.add_argument("question")
    batch = sub.add_parser("batch", help="make a video for each prompt in a YAML file")
    batch.add_argument("prompts", type=Path)
    batch.add_argument("--only", action="append", default=[], help="run only this prompt id (repeatable)")
    for p in (make, batch):
        p.add_argument("--out", type=Path, required=True)
        p.add_argument("--set", action="append", default=[], metavar="KEY=VALUE")
        p.add_argument("--fresh", action="store_true", help="do not reuse earlier work in --out")
    rend = sub.add_parser("render", help="render a scene file with the layout checker, as the author does")
    rend.add_argument("scene_file", type=Path)
    rend.add_argument("--scene", required=True)
    rend.add_argument("--out", type=Path, required=True)
    rend.add_argument("--quality", default="low")
    look = sub.add_parser("lookup", help="look up a ManimCE name, as the author does")
    look.add_argument("name")
    args = parser.parse_args(argv)

    if args.command == "render":
        from .render import render, tool_report

        res = render(args.scene_file.read_text(), args.scene, args.out, index=1, quality=args.quality)
        print(tool_report(res, renders_left=0, target_s=res.duration_s or 0))
        return 0 if res.ok else 1
    if args.command == "lookup":
        from .render import lookup

        print(lookup(args.name))
        return 0

    from .run import make_video

    cfg = PipelineConfig().with_overrides(**parse_overrides(args.set))
    if args.command == "make":
        result = make_video(args.question, args.out, cfg, resume=not args.fresh)
        _print_result(result)
        return 0 if result["status"] == "ok" else 1

    import yaml

    prompts = yaml.safe_load(args.prompts.read_text())["prompts"]
    if args.only:
        unknown = set(args.only) - {p["id"] for p in prompts}
        if unknown:
            raise SystemExit(f"no prompt with id {sorted(unknown)}")
        prompts = [p for p in prompts if p["id"] in args.only]
    summary = []
    for p in prompts:
        print(f"== {p['id']}", flush=True)
        result = make_video(p["prompt"], args.out / p["id"], cfg, resume=not args.fresh)
        _print_result(result)
        summary.append({"id": p["id"], "status": result["status"], "wall_s": result["wall_s"],
                        "cost_usd": result["usage"]["total"]["cost_usd"], "video_s": result.get("video_s")})
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "batch.json").write_text(json.dumps(summary, indent=1))
    return 0 if all(s["status"] == "ok" for s in summary) else 1


if __name__ == "__main__":
    sys.exit(main())
