"""The vision critic: looks at frames of a finished render and says what a viewer would get wrong.

The layout checker measures geometry; it cannot tell whether a label names the right thing, a
curve has the right shape, a number is right, or a beat reads at all. The critic looks at the
frames for that. It sees the storyboard's plan for the scene and the checker's report, never the
code, so it judges what is on screen rather than what the code meant to draw.
"""

from __future__ import annotations

import base64
import io
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import numpy as np
from PIL import Image
from pydantic import BaseModel, ConfigDict, Field

from .config import PipelineConfig
from .llm import LLM, last_text
from .render import RenderResult
from .storyboard import PROMPTS, Storyboard, output_schema

MID_PLAY_MIN_GAP_S = 2.0   # a play at least this long gets a frame from its middle too
STATIC_CHANGED = 0.002     # a middle frame that differs from both neighbours by less is a wait: dropped
CHANGED_PIXEL_DELTA = 16
MAX_TEXT_LINES = 120       # lines of the text timeline in the message; a longer one is cut, and says so


class Issue(BaseModel):
    model_config = ConfigDict(extra="forbid")
    image: int = Field(description="The number of the image where the problem shows best.")
    severity: Literal["blocker", "major", "minor"]
    category: Literal["wrong_content", "missing_beat", "misleading_visual", "unreadable",
                      "drawing_artifact", "layout", "pacing", "other"]
    problem: str = Field(description="What is wrong, as a viewer would see it.")
    fix: str = Field(description="A concrete change that would fix it.")


class Critique(BaseModel):
    model_config = ConfigDict(extra="forbid")
    summary: str = Field(description="Two or three sentences: does the scene do its job?")
    issues: list[Issue]

    @property
    def needs_revision(self) -> bool:
        return any(i.severity in ("blocker", "major") for i in self.issues)


CRITIQUE_SCHEMA = output_schema(Critique)


@dataclass
class Frame:
    t: float
    label: str        # where it falls, in the author's terms: "after the play at construct:41"
    image: Image.Image


def select_frames(result: RenderResult, max_images: int) -> list[Frame]:
    """Keyframes (the state after each play), plus a frame from the middle of each long stretch
    between two keyframes, and of the stretch from the last keyframe to the end of the video, if
    it differs from the keyframes at its ends. render_check drops repeated keyframes, so a stretch
    can span several plays and waits; and a last play that ends where it began (a full turn, say)
    leaves no keyframe after it, so without the stretch to the end the critic would never see it."""
    report, scene_dir = result.report, result.scene_dir
    keyframes = [Frame(k["t"], f"after the play at {k['at']}", Image.open(scene_dir / k["file"]).convert("RGB"))
                 for k in report["keyframes"]]
    # (start, label for the end, keyframes at the ends) of each stretch, then its end time
    stretches = [(a.t if a else 0.0, f"t={b.t:.1f}s", [k for k in (a, b) if k], b.t)
                 for a, b in zip([None, *keyframes[:-1]], keyframes, strict=True)]
    if result.duration_s:
        last = keyframes[-1].t if keyframes else 0.0
        stretches.append((last, f"the end (t={result.duration_s:.1f}s)", keyframes[-1:], result.duration_s))
    stretches = [s for s in stretches if s[3] - s[0] >= MID_PLAY_MIN_GAP_S]
    middles = []
    if result.video is not None and stretches:
        images = frames_at(result.video, [(t0 + t1) / 2 for t0, _, _, t1 in stretches])
        # frames_at returns fewer frames than asked for if the video ends early: zip stops there
        for (t, image), (t0, end, ends, _) in zip(images, stretches, strict=False):
            if not ends or min(changed(image, k.image) for k in ends) >= STATIC_CHANGED:
                middles.append(Frame(t, f"mid-way between t={t0:.1f}s and {end}", image))
    frames = sorted(keyframes + middles, key=lambda f: f.t)
    if len(frames) > max_images:
        keep = sorted(set(np.linspace(0, len(frames) - 1, max_images).round().astype(int)))
        frames = [frames[i] for i in keep]
    return frames


def frames_at(video: Path, times: list[float]) -> list[tuple[float, Image.Image]]:
    """The first frame at or after each time (times ascending)."""
    import av

    out, pending = [], list(times)
    if not pending:
        return out
    with av.open(str(video)) as container:
        stream = container.streams.video[0]
        for frame in container.decode(stream):
            t = float(frame.pts * stream.time_base)
            while pending and t + 1e-6 >= pending[0]:
                out.append((pending.pop(0), frame.to_image().convert("RGB")))
            if not pending:
                break
    return out


def changed(a: Image.Image, b: Image.Image) -> float:
    """The fraction of pixels that differ visibly between two same-size images."""
    x, y = np.asarray(a, dtype=np.int16), np.asarray(b, dtype=np.int16)
    if x.shape != y.shape:
        return 1.0
    return float((np.abs(x - y).max(axis=-1) > CHANGED_PIXEL_DELTA).mean())


def text_on_screen(report: dict | None) -> str:
    """render_check's text timeline, one line per text: the times it was fully shown, from the end of its fade
    or write-on to the start of its fade-out. The frames are a sample, so a caption can come and go between two
    of them; this says it was there, and when."""
    entries = (report or {}).get("text_timeline") or []
    lines = []
    for entry in entries[:MAX_TEXT_LINES]:
        spans = ", ".join(f"t={a:.1f}s" if b == a else f"t={a:.1f}-{b:.1f}s" for a, b in entry["seen"])
        lines.append(f'"{entry["text"]}": {spans}')  # one line already; TeX stays as written, not JSON-escaped
    if len(entries) > MAX_TEXT_LINES:
        lines.append(f"(and {len(entries) - MAX_TEXT_LINES} more)")
    return "\n".join(lines)


def _png_b64(image: Image.Image) -> str:
    buf = io.BytesIO()
    image.save(buf, format="PNG", optimize=True)
    return base64.standard_b64encode(buf.getvalue()).decode("ascii")


def system_prompt() -> str:
    return (PROMPTS / "critic.md").read_text()


def review(llm: LLM, cfg: PipelineConfig, board: Storyboard, index: int, result: RenderResult,
           *, tag: str) -> tuple[Critique, list[Frame]]:
    frames = select_frames(result, cfg.max_critic_images)
    plan = board.scenes[index - 1]
    texts = text_on_screen(result.report)
    content: list[dict] = [{"type": "text", "text": (
        f"<video>\ntitle: {board.title}\naudience: {board.audience}\nbig idea: {board.big_idea}\n"
        f"style guide: {board.style_guide}\n</video>\n\n"
        f"<scene number=\"{index}\" of=\"{len(board.scenes)}\">\n{plan.model_dump_json(indent=1)}\n</scene>\n\n"
        f"<layout_checker_report>\n{result.summary}\n</layout_checker_report>\n\n"
        + (f"<text_on_screen>\n{texts}\n</text_on_screen>\n\n" if texts else "")
        + f"The render is {result.duration_s:.1f}s long. {len(frames)} frames follow, in order.")}]
    for n, frame in enumerate(frames, 1):
        content.append({"type": "text", "text": f"Image {n}: t={frame.t:.1f}s, {frame.label}"})
        content.append({"type": "image", "source": {"type": "base64", "media_type": "image/png",
                                                    "data": _png_b64(frame.image)}})
    content.append({"type": "text", "text": "Review the scene."})
    message = llm.call(cfg.critic, tag=tag, system=system_prompt(),
                       messages=[{"role": "user", "content": content}], output_schema=CRITIQUE_SCHEMA)
    if message.stop_reason != "end_turn":
        raise RuntimeError(f"the critic stopped with {message.stop_reason}")
    critique = Critique.model_validate_json(last_text(message))
    for issue in critique.issues:  # a number outside the range is the model's slip: point at no image
        if not 1 <= issue.image <= len(frames):
            issue.image = 0
    return critique, frames


def notes_for_author(critique: Critique, frames: list[Frame], render_index: int, renders_left: int) -> str:
    def where(issue: Issue) -> str:
        if issue.image == 0:
            return "(no frame given)"
        f = frames[issue.image - 1]
        return f"at t={f.t:.1f}s, {f.label}"

    lines = [f"A reviewer looked at {len(frames)} frames of render {render_index} (they did not see the code).",
             critique.summary, ""]
    order = {"blocker": 0, "major": 1, "minor": 2}
    for n, issue in enumerate(sorted(critique.issues, key=lambda i: order[i.severity]), 1):
        lines.append(f"{n}. [{issue.severity}, {issue.category}] {where(issue)}: {issue.problem} "
                     f"Suggested fix: {issue.fix}")
    lines += ["", "Fix every blocker and major note. Fix a minor note too if the change is small and safe. "
              f"Then render again (renders left: {renders_left}) and end your turn with a short summary."]
    return "\n".join(lines)
