"""The planner: a question becomes a storyboard of scenes, each concrete enough to write alone."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from .config import PipelineConfig
from .llm import LLM, last_text

PROMPTS = Path(__file__).resolve().parent / "prompts"
MAX_SCENES = 5
SCENE_SECONDS = (10, 90)
TOTAL_SECONDS = (20, 240)
UNSUPPORTED_SCHEMA_KEYS = {"minimum", "maximum", "exclusiveMinimum", "exclusiveMaximum", "multipleOf",
                           "minLength", "maxLength", "pattern", "minItems", "maxItems", "uniqueItems",
                           "nullable", "default"}


class PlanError(RuntimeError):
    pass


class Beat(BaseModel):
    model_config = ConfigDict(extra="forbid")
    visual: str = Field(description="What the viewer sees happen, concretely: objects, positions, motion.")
    on_screen_text: list[str] = Field(description="Every caption, label and formula shown in this beat, "
                                                  "word for word. Formulas in LaTeX.")
    seconds: int = Field(description="About how long the beat runs, reading time included.")


class ScenePlan(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str
    goal: str = Field(description="What the viewer understands after this scene that they did not before.")
    beats: list[Beat]
    must_be_correct: list[str] = Field(description="Every number, formula and factual claim this scene "
                                                   "shows, with its correct value, for checking.")
    hands_off: str = Field(description="The picture the scene ends on and holds (scenes never fade out), "
                                       "and what the next scene picks up from it.")

    @property
    def duration_s(self) -> int:
        return sum(b.seconds for b in self.beats)


class Storyboard(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str
    audience: str = Field(description="Who this is for and what they are assumed to know.")
    big_idea: str = Field(description="The one thing the viewer should take away, in a sentence.")
    style_guide: str = Field(description="Shared by every scene: colour for each recurring object or "
                                         "role (ManimCE colour names or hex), notation, text sizes, and "
                                         "where captions and titles sit on the frame.")
    scenes: list[ScenePlan]

    def problems(self) -> list[str]:
        out = []
        if not 1 <= len(self.scenes) <= MAX_SCENES:
            out.append(f"has {len(self.scenes)} scenes; use 1 to {MAX_SCENES}")
        lo, hi = SCENE_SECONDS
        for i, s in enumerate(self.scenes, 1):
            if not s.beats:
                out.append(f"scene {i} has no beats")
            elif not lo <= s.duration_s <= hi:
                out.append(f"scene {i} runs {s.duration_s}s; each scene must run {lo} to {hi}s")
        total = sum(s.duration_s for s in self.scenes)
        if not TOTAL_SECONDS[0] <= total <= TOTAL_SECONDS[1]:
            out.append(f"the video runs {total}s; it must run {TOTAL_SECONDS[0]} to {TOTAL_SECONDS[1]}s")
        return out

    def to_json(self) -> str:
        return json.dumps(self.model_dump(), indent=1, ensure_ascii=False)


def output_schema(model: type[BaseModel]) -> dict:
    """The model's JSON schema, as structured outputs accept it: no titles, no constraints."""
    def clean(node: Any) -> Any:
        if isinstance(node, dict):
            bad = UNSUPPORTED_SCHEMA_KEYS & node.keys()
            if bad:
                raise ValueError(f"schema uses keywords structured outputs do not support: {sorted(bad)}")
            out = {}
            for k, v in node.items():
                if k in ("properties", "$defs"):  # keys here are names, not keywords: keep them all
                    out[k] = {name: clean(sub) for name, sub in v.items()}
                elif k != "title":  # pydantic's generated annotation
                    out[k] = clean(v)
            return out
        if isinstance(node, list):
            return [clean(v) for v in node]
        return node

    return clean(model.model_json_schema())


STORYBOARD_SCHEMA = output_schema(Storyboard)


def system_prompt() -> str:
    return (PROMPTS / "planner.md").read_text()


def plan(llm: LLM, cfg: PipelineConfig, question: str) -> tuple[Storyboard, list[dict]]:
    """Ask for a storyboard; one more try, with the problems named, if it breaks the limits."""
    system = system_prompt()
    messages: list[dict] = [{"role": "user", "content": f"<question>\n{question.strip()}\n</question>"}]
    for _attempt in range(2):
        message = llm.call(cfg.planner, tag="planner", system=system, messages=messages,
                           output_schema=STORYBOARD_SCHEMA)
        if message.stop_reason != "end_turn":
            raise PlanError(f"the planner stopped with {message.stop_reason}")
        messages.append({"role": "assistant", "content": message.content})
        try:
            board = Storyboard.model_validate_json(last_text(message))
            problems = board.problems()
        except ValidationError as exc:
            board, problems = None, [f"it is not valid against the schema: {exc}"[:2000]]
        if not problems:
            return board, messages
        messages.append({"role": "user", "content": "The storyboard does not meet the limits:\n- "
                         + "\n- ".join(problems) + "\nSend the whole storyboard again, corrected."})
    raise PlanError("the storyboard broke the limits twice: " + "; ".join(problems))
