"""A question in, a video out: plan, write and check each scene in parallel, cut them together.

Everything a job produces goes under its output directory:

  request.json            the question and the configuration
  storyboard.json         the planner's storyboard; planner_transcript.json, its conversation
  scenes/PartK/           one scene: renders/NN/ (each render: scene.py, render_check's output,
                          summary.txt), transcript.json, outcome.json, scene.py (the version kept)
  calls.jsonl             one line per API response: role, model, stop reason, tokens, cost
  video.mp4               the scenes that rendered, in order
  result.json             status, per-scene outcomes, timings, tokens and estimated cost

Running a job again in the same directory reuses its storyboard and every scene that finished
ok; a scene that did not finish starts over.
"""

from __future__ import annotations

import json
import shutil
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from .assemble import AssembleError, assemble, duration_s
from .config import PipelineConfig
from .llm import LLM, CallLog, to_jsonable
from .scene_agent import SceneAgent
from .storyboard import Storyboard, plan


def default_client() -> Any:
    import anthropic

    return anthropic.Anthropic(max_retries=4)


def make_video(question: str, out: Path, cfg: PipelineConfig | None = None, *, client: Any = None,
               resume: bool = True) -> dict:
    cfg = cfg or PipelineConfig()
    out.mkdir(parents=True, exist_ok=True)
    start = time.monotonic()
    log = CallLog(out / "calls.jsonl")
    llm = LLM(client if client is not None else default_client(), log, fallbacks=cfg.fallbacks,
              max_cost_usd=cfg.max_cost_usd)
    request = {"question": question, "config": cfg.to_dict()}
    if resume and (out / "request.json").exists():
        earlier = json.loads((out / "request.json").read_text())
        if earlier["question"] != question:
            raise ValueError(f"{out} holds a job for another question; use a new directory")
    (out / "request.json").write_text(json.dumps(request, indent=1))

    result: dict[str, Any] = {"question": question, "status": "failed", "error": None, "scenes": []}
    try:
        board = _storyboard(llm, cfg, question, out, resume)
        result["title"] = board.title
        with ThreadPoolExecutor(max_workers=cfg.parallel_scenes) as pool:
            scenes = list(pool.map(lambda i: _scene(llm, cfg, board, i, out, resume),
                                   range(1, len(board.scenes) + 1)))
        result["scenes"] = scenes
        videos = [Path(s["video"]) for s in scenes if s["status"] == "ok"]
        if videos:
            video = assemble(videos, out / "video.mp4", crossfade_s=cfg.crossfade_s)
            result["video"] = str(video)
            result["video_s"] = round(duration_s(video), 2)
        result["status"] = "ok" if len(videos) == len(scenes) else ("partial" if videos else "failed")
    except AssembleError as exc:
        result["error"] = f"assembly: {exc}"
    except Exception as exc:  # the planner failed, or the API did: the job has no video
        result["error"] = f"{type(exc).__name__}: {exc}"[:1000]
    result["wall_s"] = round(time.monotonic() - start, 1)
    result["usage"] = {"total": log.total().to_dict(),
                       **{role: log.total(role + ":").to_dict() for role in ("author", "critic", "audit")},
                       "planner": log.total("planner").to_dict()}
    (out / "result.json").write_text(json.dumps(result, indent=1))
    return result


def _storyboard(llm: LLM, cfg: PipelineConfig, question: str, out: Path, resume: bool) -> Storyboard:
    path = out / "storyboard.json"
    if resume and path.exists():
        return Storyboard.model_validate_json(path.read_text())
    board, conversation = plan(llm, cfg, question)
    (out / "planner_transcript.json").write_text(json.dumps(to_jsonable(conversation), indent=1))
    path.write_text(board.model_dump_json(indent=1))
    return board


def _scene(llm: LLM, cfg: PipelineConfig, board: Storyboard, index: int, out: Path, resume: bool) -> dict:
    scene_dir = out / "scenes" / f"Part{index}"
    done = scene_dir / "outcome.json"
    if resume and done.exists():
        outcome = json.loads(done.read_text())
        if outcome["status"] == "ok" and outcome["video"] and Path(outcome["video"]).exists():
            return {**outcome, "resumed": True}
    if scene_dir.exists():
        shutil.rmtree(scene_dir)  # an unfinished or failed attempt: start the scene over
    return SceneAgent(llm, cfg, board, index, scene_dir).run().to_dict()
