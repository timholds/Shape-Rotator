"""EVAL HARNESS, not production: the real pipeline, with each model call answered by a stand-in.

`pipeline.run.make_video` runs unchanged at the frozen commit; only the Anthropic client is
replaced. Each request is written to a channel folder as files a stand-in agent reads, and the
stand-in's reply (a tool call, the end of its turn, or a JSON answer) is handed back to the pipeline
as the assistant message. Copied from the first e2e run's standin/bridge.py; see ../PLAN.md.

Restarting a job (../DEVIATION.md). The pipeline's own resume keeps the storyboard and every scene
that finished, and starts the others over. Their requests come again in the same order, so a request
already sent (inbox/NN.md) is answered from outbox/NN.json without the stand-in, once its text and
images are checked against the recorded ones (a mismatch holds the job: REPLAY-MISMATCH in the log;
images may differ by the critic's CHANGED_PIXEL_DELTA, as a re-encoded video does).
The first request a replayed channel has no reply for is announced with "after-restart". STANDIN_CODE
names the checkout whose pipeline the job runs.

Channels, under JOB/bridge/:
  planner/            the storyboard request (and the retry, if the first storyboard breaks the limits)
  PartK/              scene K's author: one conversation, from the brief to its last turn
  review-PartK-N/     the Nth critic call on scene K (round 1, then the audit)

Each holds system.md (the system prompt); tools.md (authors) or schema.json (planner, reviews);
inbox/NN.md, what the pipeline sent at step NN, with images as inbox/NN-img-KK.png; outbox/NN.json,
the reply; and work/, the stand-in's own files. Stand-ins reply through ./tool or ./answer.

  bridge.py run JOB_ID [--jobs DIR]   run the pipeline on one prompt of ../prompts.yaml
  bridge.py act DIR VERB [ARG]        an author's tool call (render FILE, lookup NAME), done FILE, wait
  bridge.py answer DIR FILE           a planner's or reviewer's JSON reply
  bridge.py status [--jobs DIR]       what each channel is waiting for
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import re
import sys
import threading
import time
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
RUN = HERE.parent
REPO = RUN.parents[2]
JOBS = RUN / "jobs"
PYTHON = sys.executable
WAIT_S = 100  # an act call returns before the caller's 2-minute command timeout; `wait` resumes it

# The pipeline code a job runs: this checkout, or the one STANDIN_CODE names. A run resumed after this
# checkout has moved on uses a checkout of the commit it started on (see ../DEVIATION.md).
CODE = Path(os.environ.get("STANDIN_CODE", str(REPO))).resolve()
sys.path.insert(0, str(CODE))
WALL = re.compile(r"\(\d+(?:\.\d+)?s wall\)")  # the only part of a request that differs between runs


def now() -> str:
    return time.strftime("%H:%M:%S")


def write_atomic(path: Path, text: str) -> None:
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text)
    os.replace(tmp, path)


def seqs(folder: Path, suffix: str) -> set[int]:
    return {int(p.name[:2]) for p in folder.glob(f"[0-9][0-9]{suffix}")} if folder.exists() else set()


def pending(d: Path) -> int | None:
    """The inbox step still waiting for the stand-in's reply, if any."""
    waiting = seqs(d / "inbox", ".md") - seqs(d / "outbox", ".json")
    return max(waiting) if waiting else None


def last_reply(d: Path) -> dict | None:
    done = seqs(d / "outbox", ".json")
    return json.loads((d / "outbox" / f"{max(done):02d}.json").read_text()) if done else None


# --------------------------------------------------------------------------- pipeline side

def _pixel_delta(a: bytes, b: bytes) -> int:
    """The largest difference of any pixel between two PNGs, in levels of 255 (256: other sizes).
    A frame the critic takes from the video differs by a few levels when the video is encoded again."""
    import io

    import numpy as np
    from PIL import Image

    if a == b:
        return 0
    x, y = (np.asarray(Image.open(io.BytesIO(v)).convert("RGB"), dtype=np.int16) for v in (a, b))
    return int(np.abs(x - y).max()) if x.shape == y.shape else 256


def _get(block: Any, key: str) -> Any:
    return block.get(key) if isinstance(block, dict) else getattr(block, key, None)


class Responder:
    """`FakeClient`'s respond(params): writes the request to its channel, waits for the reply."""

    def __init__(self, job: Path, events: Path):
        self.job, self.root, self.events = job, job / "bridge", events
        self.lock = threading.Lock()
        self.reviews: dict[int, int] = {}
        self.calls: dict[str, int] = {}   # requests made on each channel by this process
        self.replayed: set[str] = set()   # channels answered from their outbox since this process began

    def emit(self, line: str) -> None:
        with self.lock, self.events.open("a") as f:
            f.write(f"{now()} {line}\n")

    def __call__(self, params: dict):
        from pipeline.tests.fakes import role_of
        role, first = role_of(params), params["messages"][0]["content"]
        if role == "planner":
            channel, kind = "planner", "planner"
        elif role == "scene":
            channel, kind = re.search(r"Name the scene class `(Part\d+)`", first).group(1), "author"
        else:
            k = int(re.search(r'<scene number="(\d+)"', first[0]["text"]).group(1))
            with self.lock:
                n = self.reviews[k] = self.reviews.get(k, 0) + 1
            channel, kind = f"review-Part{k}-{n}", "review"
        d = self.root / channel
        if not d.exists():
            self._open(d, kind, params)
        with self.lock:
            seq = self.calls[channel] = self.calls.get(channel, 0) + 1
        reply_path = d / "outbox" / f"{seq:02d}.json"
        if (d / "inbox" / f"{seq:02d}.md").exists():
            # Sent before the job was restarted. Replay the reply given then, if the request is the same.
            delta = self._check_replay(d, seq, params["messages"], channel)
            if reply_path.exists():
                self.replayed.add(channel)
                self.emit(f"REPLAY {self.job.name} {channel} {seq:02d}" + (f" pixels within {delta}" if delta else ""))
                return self._message(json.loads(reply_path.read_text()), seq)
            restarted = True  # asked but never answered: whoever stood in must be told again
        else:
            self._write_inbox(d, seq, params["messages"])
            restarted = channel in self.replayed
        self.replayed.discard(channel)
        before = last_reply(d)
        if restarted or kind != "author" or before is None or before["type"] == "end_turn":
            self.emit(f"NEEDS {'start' if seq == 1 else 'resume'} {kind} {self.job.name} {channel} inbox/{seq:02d}.md"
                      + (" after-restart" if restarted else ""))
        while not reply_path.exists():
            time.sleep(0.5)
        return self._message(json.loads(reply_path.read_text()), seq)

    def _open(self, d: Path, kind: str, params: dict) -> None:
        for sub in ("inbox", "outbox", "work"):
            (d / sub).mkdir(parents=True, exist_ok=True)
        (d / "system.md").write_text(params["system"])
        if kind == "author":
            (d / "tools.md").write_text("\n\n".join(
                f"## {t['name']}\n\n{t['description']}\n\nInput schema:\n```json\n{json.dumps(t['input_schema'], indent=1)}\n```"
                for t in params["tools"]) + "\n")
            script, verb = d / "tool", "act"
        else:
            (d / "schema.json").write_text(json.dumps(params["output_config"]["format"]["schema"], indent=1))
            script, verb = d / "answer", "answer"
        script.write_text(f'#!/bin/sh\nexec "{PYTHON}" "{Path(__file__).resolve()}" {verb} "{d}" "$@"\n')
        script.chmod(0o755)

    def _write_inbox(self, d: Path, seq: int, messages: list[dict]) -> None:
        text, images = self._inbox(d, seq, messages)
        for name, data in images.items():
            (d / "inbox" / name).write_bytes(data)
        write_atomic(d / "inbox" / f"{seq:02d}.md", text)

    def _check_replay(self, d: Path, seq: int, messages: list[dict], channel: str) -> int:
        """Hold the job, and say so in the events log, if a request differs from the one recorded
        before the restart: a reply given to one request must not be replayed to another. Text must
        match but for wall times; images, to within the critic's CHANGED_PIXEL_DELTA. Returns the
        largest pixel difference found."""
        text, images = self._inbox(d, seq, messages)
        diffs = []
        if WALL.sub("(wall)", text) != WALL.sub("(wall)", (d / "inbox" / f"{seq:02d}.md").read_text()):
            diffs.append("text")
            write_atomic(d / "inbox" / f"{seq:02d}.replay.md", text)
        # the critic's own "visibly changed"
        from pipeline.critic import CHANGED_PIXEL_DELTA

        worst = 0
        for name, data in images.items():
            path = d / "inbox" / name
            delta = _pixel_delta(path.read_bytes(), data) if path.exists() else 256
            worst = max(worst, delta)
            if delta > CHANGED_PIXEL_DELTA:
                diffs.append(f"{name} by {delta}")
        if diffs:
            self.emit(f"REPLAY-MISMATCH {self.job.name} {channel} {seq:02d}: {', '.join(diffs)}")
            while True:  # stop the job by hand; nothing more of it may run on a different request
                time.sleep(3600)
        return worst

    @staticmethod
    def _inbox(d: Path, seq: int, messages: list[dict]) -> tuple[str, dict[str, bytes]]:
        """The request as the stand-in reads it: text, and images by file name."""
        last_assistant = max((i for i, m in enumerate(messages) if m["role"] == "assistant"), default=-1)
        names = {}
        if last_assistant >= 0:
            names = {_get(b, "id"): _get(b, "name") for b in messages[last_assistant]["content"]
                     if _get(b, "type") == "tool_use"}
        parts, img, images = [], 0, {}
        for m in messages[last_assistant + 1:]:
            content = m["content"]
            if isinstance(content, str):
                parts.append(content)
                continue
            for b in content:
                if b["type"] == "text":
                    parts.append(b["text"])
                elif b["type"] == "image":
                    img += 1
                    name = f"{seq:02d}-img-{img:02d}.png"
                    images[name] = base64.b64decode(b["source"]["data"])
                    parts.append(f"[image: {d / 'inbox' / name}  (open it with the Read tool now)]")
                elif b["type"] == "tool_result":
                    flag = ", is_error" if b.get("is_error") else ""
                    parts.append(f"[tool_result for {names.get(b['tool_use_id'], '?')}{flag}]\n{b['content']}")
                else:
                    raise ValueError(f"unexpected block type {b['type']}")
        return "\n\n".join(parts) + "\n", images

    @staticmethod
    def _message(reply: dict, seq: int):
        from pipeline.tests.fakes import message
        if reply["type"] == "error":  # the orchestrator's way to fail a call, as an API error would
            raise RuntimeError(f"stand-in call failed: {reply['message']}")
        if reply["type"] == "tool_use":
            block = {"type": "tool_use", "id": f"toolu_standin_{seq:02d}", "name": reply["name"], "input": reply["input"]}
            return message([block], "tool_use", model="standin", input_tokens=0, output_tokens=0)
        return message([{"type": "text", "text": reply["text"]}], "end_turn", model="standin",
                       input_tokens=0, output_tokens=0)


def run(job_id: str, jobs: Path) -> int:
    import yaml

    from pipeline.config import PipelineConfig
    from pipeline.run import make_video
    from pipeline.tests.fakes import FakeClient

    prompts = {p["id"]: p["prompt"] for p in yaml.safe_load((RUN / "prompts.yaml").read_text())["prompts"]}
    cfg = PipelineConfig().with_overrides(audit_final=True)   # PLAN.md's configuration
    jobs.mkdir(parents=True, exist_ok=True)
    responder = Responder(jobs / job_id, jobs / "events.log")
    responder.emit(f"START {job_id}")
    import subprocess
    commit = subprocess.run(["git", "-C", str(CODE), "rev-parse", "--short", "HEAD"],
                            capture_output=True, text=True).stdout.strip()
    responder.emit(f"CODE {job_id} {CODE} {commit or '?'}")
    try:
        result = make_video(prompts[job_id], jobs / job_id, cfg, client=FakeClient(responder))
    except BaseException as exc:
        responder.emit(f"CRASH {job_id} {type(exc).__name__}: {exc}"[:300])
        raise
    responder.emit(f"DONE {job_id} {result['status']} {result.get('error') or ''}".rstrip())
    return 0


# --------------------------------------------------------------------------- stand-in side

def wait_for(d: Path, seq: int, limit_s: float = WAIT_S) -> int:
    path = d / "inbox" / f"{seq:02d}.md"
    deadline = time.monotonic() + limit_s
    while not path.exists():
        if time.monotonic() > deadline:
            print(f"Still running. Run `{d / 'tool'} wait` to keep waiting for the result.")
            return 0
        time.sleep(0.5)
    print(path.read_text(), end="")
    return 0


def act(d: Path, verb: str, arg: str | None) -> int:
    if verb == "wait":
        before = last_reply(d)
        if before is None or before["type"] != "tool_use" or pending(d) is not None:
            print("No tool call is running. Read the newest file in inbox/ and go on.")
            return 1
        return wait_for(d, max(seqs(d / "outbox", ".json")) + 1)
    seq = pending(d)
    if seq is None:
        print("Nothing is waiting for a reply from you: the pipeline is still working on your last call.")
        return 1
    if verb in ("render", "done") and (arg is None or not Path(arg).is_file()):
        print(f"Give the path of a file you wrote (got {arg!r}). Nothing was sent.")
        return 1
    if verb == "render":
        reply = {"type": "tool_use", "name": "render_scene", "input": {"code": Path(arg).read_text()}}
    elif verb == "lookup" and arg:
        reply = {"type": "tool_use", "name": "lookup_manim", "input": {"name": arg}}
    elif verb == "done":
        reply = {"type": "end_turn", "text": Path(arg).read_text().strip()}
    else:
        print("Usage: tool render FILE | tool lookup NAME | tool done FILE | tool wait")
        return 1
    write_atomic(d / "outbox" / f"{seq:02d}.json", json.dumps(reply))
    if verb == "done":
        print("Your turn has ended. Stop now and reply with one line. If there is more to do, you will get a message.")
        return 0
    return wait_for(d, seq + 1)


def answer(d: Path, file: str) -> int:
    from pydantic import ValidationError

    from pipeline.critic import Critique
    from pipeline.storyboard import Storyboard

    seq = pending(d)
    if seq is None:
        print("Nothing is waiting for a reply from you.")
        return 1
    model = Storyboard if d.name == "planner" else Critique
    text = Path(file).read_text()
    try:
        model.model_validate_json(text)  # structured output: the API only returns JSON that fits
    except ValidationError as exc:
        print(f"Not sent: the JSON does not match the schema.\n{exc}"[:4000])
        return 1
    write_atomic(d / "outbox" / f"{seq:02d}.json", json.dumps({"type": "end_turn", "text": json.dumps(json.loads(text))}))
    print("Sent. Stop now and reply with one line.")
    return 0


def status(jobs: Path) -> int:
    for job in sorted(p for p in jobs.iterdir() if (p / "bridge").exists()):
        result = json.loads((job / "result.json").read_text())["status"] if (job / "result.json").exists() else "running"
        cells = []
        for d in sorted((job / "bridge").iterdir()):
            reply = last_reply(d)
            state = ("STANDIN" if pending(d) is not None else
                     "pipeline" if reply and reply["type"] == "tool_use" else "idle")
            cells.append(f"{d.name}={state}:{len(seqs(d / 'outbox', '.json'))}")
        print(f"{job.name} [{result}] " + " ".join(cells))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("run")
    p.add_argument("job_id")
    p.add_argument("--jobs", type=Path, default=JOBS)
    p = sub.add_parser("act")
    p.add_argument("dir", type=Path)
    p.add_argument("verb")
    p.add_argument("arg", nargs="?")
    p = sub.add_parser("answer")
    p.add_argument("dir", type=Path)
    p.add_argument("file")
    p = sub.add_parser("status")
    p.add_argument("--jobs", type=Path, default=JOBS)
    args = parser.parse_args(argv)
    if args.cmd == "run":
        return run(args.job_id, args.jobs)
    if args.cmd == "act":
        return act(args.dir, args.verb, args.arg)
    if args.cmd == "answer":
        return answer(args.dir, args.file)
    return status(args.jobs)


if __name__ == "__main__":
    raise SystemExit(main())
