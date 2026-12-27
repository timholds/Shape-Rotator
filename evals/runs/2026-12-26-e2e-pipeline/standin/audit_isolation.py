"""EVAL TOOLING: check every stand-in's transcript against the rules in standin/PROMPTS.md.

  python evals/runs/2026-12-26-e2e-pipeline/standin/audit_isolation.py AGENTS_TSV TRANSCRIPT_DIR JOBS_DIR

AGENTS_TSV has one row per stand-in: job, channel, agent id. A stand-in may:
  - Read its own channel's system.md, tools.md, schema.json, and anything under its inbox/ or work/;
  - Write or Edit files under its own work/;
  - run Bash only as `<its channel>/tool ...` (authors) or `<its channel>/answer ...` (planners and reviewers);
  - end its turn with the harness's SubagentHandback report.
Anything else is a breach. Every breach is printed with the call that made it. The script also checks that every
channel folder under JOBS_DIR/*/bridge has a stand-in, so no request was answered by anyone else.
"""

from __future__ import annotations

import json
import shlex
import sys
from collections import Counter
from pathlib import Path

READABLE = ("system.md", "tools.md", "schema.json")


def calls(transcript: Path):
    for line in transcript.read_text().splitlines():
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        msg = ev.get("message") or {}
        if msg.get("role") != "assistant" or not isinstance(msg.get("content"), list):
            continue
        for c in msg["content"]:
            if c.get("type") == "tool_use":
                yield c["name"], c.get("input", {})


def breach(name: str, inp: dict, chan: Path) -> str | None:
    if name == "SubagentHandback":  # the harness's own end-of-turn report to the orchestrator; carries no file access
        return None
    if name == "Read":
        p = Path(inp.get("file_path", ""))
        ok = p.parent == chan and p.name in READABLE or chan / "inbox" in p.parents or chan / "work" in p.parents
        return None if ok else f"Read {p}"
    if name in ("Write", "Edit"):
        p = Path(inp.get("file_path", ""))
        return None if chan / "work" in p.parents else f"{name} {p}"
    if name == "Bash":
        cmd = inp.get("command", "")
        try:
            argv = shlex.split(cmd)
        except ValueError:
            return f"Bash {cmd}"
        allowed = {str(chan / "tool"), str(chan / "answer")}
        shell_ops = any(tok in cmd for tok in (";", "&&", "||", "|", "`", "$(", ">", "<"))
        return None if argv and argv[0] in allowed and not shell_ops else f"Bash {cmd}"
    return f"{name} {json.dumps(inp)[:200]}"


def main(agents_tsv: Path, tx_dir: Path, jobs: Path) -> int:
    rows = [line.split("\t")[:3] for line in agents_tsv.read_text().splitlines() if line.strip()]
    seen = set()
    totals, n_breach = Counter(), 0
    for job, channel, agent in rows:
        chan = jobs / job / "bridge" / channel
        seen.add(chan)
        tx = tx_dir / f"agent-{agent}.jsonl"
        if not tx.exists():
            print(f"MISSING TRANSCRIPT {job}/{channel}")
            n_breach += 1
            continue
        for name, inp in calls(tx):
            totals[name] += 1
            b = breach(name, inp, chan)
            if b:
                n_breach += 1
                print(f"BREACH {job}/{channel}: {b[:300]}")
    channels = {p for p in jobs.glob("*/bridge/*") if p.is_dir()}
    for p in sorted(channels - seen):
        print(f"UNSTAFFED CHANNEL {p.relative_to(jobs)}")
        n_breach += 1
    print(f"{len(rows)} stand-ins, {len(channels)} channels, tool calls {dict(totals)}, breaches {n_breach}")
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])))
