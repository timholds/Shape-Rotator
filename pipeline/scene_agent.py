"""The scene author: writes one scene, renders it, and revises from text until it is right.

The author never sees pixels. It sees render_check's report (render errors with a traceback, the
video length, and layout defects with the line that caused each), which earlier runs found enough
to fix layout. After its own loop, the vision critic looks at frames of the final render, and its
notes come back to the author as text for one more round.

The conversation is append-only (thinking blocks stay valid), and the scene that counts is always
the last one that rendered.
"""

from __future__ import annotations

import json
import shutil
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict, ValidationError

from . import critic
from . import render as rendering
from .config import PipelineConfig
from .llm import LLM, last_text, to_jsonable
from .storyboard import PROMPTS, Storyboard


class RenderInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    code: str


class LookupInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str


RENDER_TOOL = {
    "name": "render_scene",
    "description": (
        "Render the complete scene file and run the layout checker on the render. Call it with the "
        "whole file each time you write or change the scene: only a file that has rendered counts, "
        "and the last one that rendered is the one kept. Returns the render's status, a traceback if "
        "it failed, the video length, and each layout defect with the scene.py line that caused it."),
    "input_schema": {
        "type": "object",
        "properties": {"code": {"type": "string", "description": "The complete scene.py."}},
        "required": ["code"],
        "additionalProperties": False,
    },
    "strict": True,
}
LOOKUP_TOOL = {
    "name": "lookup_manim",
    "description": (
        "Look up a name in the installed ManimCE 0.19 (for example `Axes`, `Axes.plot`, "
        "`always_redraw`): its signature, base classes, methods and docstring, or the closest names if "
        "it does not exist. Call it when you are not sure that a class, method or argument exists in "
        "ManimCE, as opposed to manimgl, before you rely on it. It does not count as a render."),
    "input_schema": {
        "type": "object",
        "properties": {"name": {"type": "string", "description": "A name in the manim package."}},
        "required": ["name"],
        "additionalProperties": False,
    },
    "strict": True,
}


def tools(cfg: PipelineConfig) -> list[dict]:
    if not cfg.eager_input_streaming:
        return [RENDER_TOOL, LOOKUP_TOOL]
    return [{**t, "eager_input_streaming": True} for t in (RENDER_TOOL, LOOKUP_TOOL)]


def system_prompt() -> str:
    return (PROMPTS / "scene.md").read_text()


class SceneError(RuntimeError):
    pass


@dataclass
class SceneOutcome:
    index: int
    name: str
    status: str = "running"            # ok | failed
    error: str | None = None
    final: rendering.RenderResult | None = None
    renders: list[rendering.RenderResult] = field(default_factory=list)
    critiques: list[dict] = field(default_factory=list)   # one per round fed back to the author
    audit: dict | None = None          # critique of the final render, not fed back
    author_note: str = ""              # the author's closing summary
    lookups: int = 0
    wall_s: float = 0.0

    @property
    def video(self) -> Path | None:
        return self.final.video if self.final else None

    def to_dict(self) -> dict:
        return {
            "index": self.index, "name": self.name, "status": self.status, "error": self.error,
            "video": str(self.video) if self.video else None,
            "final_render": self.final.index if self.final else None,
            "final_findings": self.final.n_findings if self.final else None,
            "final_ends_empty": self.final.ends_empty if self.final else None,
            "final_counts": (self.final.report or {}).get("counts") if self.final else None,
            "duration_s": self.final.duration_s if self.final else None,
            "renders": [r.to_dict() for r in self.renders],
            "critiques": self.critiques, "audit": self.audit,
            "author_note": self.author_note, "lookups": self.lookups, "wall_s": round(self.wall_s, 1),
        }


class SceneAgent:
    def __init__(self, llm: LLM, cfg: PipelineConfig, board: Storyboard, index: int, out_dir: Path):
        self.llm, self.cfg, self.board, self.index = llm, cfg, board, index
        self.plan = board.scenes[index - 1]
        self.name = f"Part{index}"
        self.dir = out_dir
        self.outcome = SceneOutcome(index, self.name)
        self.budget = 0   # renders allowed so far; each critic round adds to it
        self.used = 0     # renders run (a file that failed the pre-check was not run)
        self.system = system_prompt()
        self.tools = tools(cfg)
        self.messages: list[dict] = [{"role": "user", "content": self._brief()}]

    @property
    def renders_left(self) -> int:
        return self.budget - self.used

    def _brief(self) -> str:
        n = len(self.board.scenes)
        return (f"<storyboard>\n{self.board.to_json()}\n</storyboard>\n\n"
                f"Write scene {self.index} of {n}, \"{self.plan.title}\". Name the scene class `{self.name}`. "
                f"The storyboard gives it about {self.plan.duration_s} seconds. Other authors are writing the "
                f"other scenes from the same storyboard at the same time, and the scenes are joined in order, so "
                f"keep to the style guide. You have {self.cfg.max_renders} renders.")

    def run(self) -> SceneOutcome:
        """Never raises: one scene's failure (API, model, render) must not sink the job. Once a
        version has rendered the scene is usable, so a later failure (in the critic, or in the
        author's revision) is recorded in `error` and the last rendered version is kept."""
        start = time.monotonic()
        out = self.outcome
        try:
            self.budget = self.cfg.max_renders
            self._converse(f"author:{self.name}")
            if out.final is not None:
                self._review()
        except Exception as exc:
            out.error = f"{type(exc).__name__}: {exc}"[:1000]
        finally:
            if out.final is None:
                out.status, out.error = "failed", out.error or "SceneError: no version of the scene rendered"
            else:
                out.status = "ok"
            out.wall_s = time.monotonic() - start
            self._save()
        return out

    def _review(self) -> None:
        """Critic rounds fed back to the author, then (if configured) an audit that is not."""
        out = self.outcome
        critiqued = None
        for _round in range(self.cfg.critic_rounds):
            verdict = self._critique(f"critic:{self.name}")
            if verdict is None:
                break
            critique, frames = verdict
            critiqued = out.final.index
            out.critiques.append({"render": critiqued, **critique.model_dump()})
            if not critique.needs_revision:
                break
            self.budget += self.cfg.renders_per_critic_round
            self.messages.append({"role": "user", "content": critic.notes_for_author(
                critique, frames, out.final.index, self.renders_left)})
            self._converse(f"author:{self.name}")
        if self.cfg.audit_final and out.final.index != critiqued:
            verdict = self._critique(f"audit:{self.name}")
            if verdict is not None:
                out.audit = {"render": out.final.index, **verdict[0].model_dump()}

    def _critique(self, tag: str):
        if not (self.outcome.final.report or {}).get("keyframes"):
            return None  # nothing was drawn: no frames to look at
        return critic.review(self.llm, self.cfg, self.board, self.index, self.outcome.final, tag=tag)

    def _converse(self, tag: str) -> None:
        """Model turns until it ends its turn (or the turn backstop is reached)."""
        nudged = False
        for _turn in range(self.cfg.max_turns):
            message = self.llm.call(self.cfg.scene, tag=tag, system=self.system, messages=self.messages,
                                    tools=self.tools)
            self.messages.append({"role": "assistant", "content": message.content})
            if message.stop_reason == "tool_use":
                calls = [b for b in message.content if b.type == "tool_use"]
                self.messages.append({"role": "user", "content": [self._run_tool(b) for b in calls]})
                self._save()
                continue
            if message.stop_reason != "end_turn":
                raise SceneError(f"the author stopped with {message.stop_reason}")
            self.outcome.author_note = last_text(message)
            if self.outcome.final is None and self.renders_left > 0 and not nudged:
                nudged = True  # auto tool choice cannot force a call; ask once
                self.messages.append({"role": "user", "content": (
                    "No version of the scene has rendered yet, so there is nothing to keep. Call "
                    f"render_scene with the complete file (renders left: {self.renders_left}).")})
                continue
            return

    def _run_tool(self, block: Any) -> dict:
        def result(text: str, error: bool = False) -> dict:
            r = {"type": "tool_result", "tool_use_id": block.id, "content": text}
            return {**r, "is_error": True} if error else r

        model = {"render_scene": RenderInput, "lookup_manim": LookupInput}.get(block.name)
        if model is None:
            return result(f"there is no tool named {block.name}", error=True)
        try:
            args = model.model_validate(block.input)
        except ValidationError:
            # with eager input streaming the API does not validate the input: hand it back as is
            return result(json.dumps({"INVALID_JSON": json.dumps(block.input)[:2000]}), error=True)
        if block.name == "lookup_manim":
            self.outcome.lookups += 1
            return result(rendering.lookup(args.name))
        if self.renders_left <= 0:
            return result("No renders left. End your turn with a short summary of the scene; the last "
                          "version that rendered is the one kept.", error=True)
        n = len(self.outcome.renders) + 1
        res = rendering.render(args.code, self.name, self.dir / "renders" / f"{n:02d}", index=n,
                               quality=self.cfg.quality, timeout_s=self.cfg.render_timeout_s)
        self.outcome.renders.append(res)
        self.used += res.rendered
        if res.ok:
            self.outcome.final = res
        return result(rendering.tool_report(res, renders_left=self.renders_left, target_s=self.plan.duration_s),
                      error=not res.ok)

    def _save(self) -> None:
        self.dir.mkdir(parents=True, exist_ok=True)
        (self.dir / "transcript.json").write_text(json.dumps(to_jsonable(self.messages), indent=1))
        (self.dir / "outcome.json").write_text(json.dumps(self.outcome.to_dict(), indent=1))
        if self.outcome.final is not None:
            shutil.copyfile(self.outcome.final.dir / "scene.py", self.dir / "scene.py")
