"""Generate a Manim video by letting the model render its code, read the error, and look at frames.

The whole method is one conversation: render failures and rendered frames are fed back to the
model as ordinary user turns, and it either returns a revised file or replies LGTM.
"""
import base64
import os
import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

import anthropic

MODEL = os.getenv("SHAPE_MODEL", "claude-opus-5-5")
LOCAL_URL = os.getenv("SHAPE_BASE_URL")  # e.g. http://localhost:11434 for Ollama's Anthropic-compatible API

SYSTEM = """You write Manim Community v0.19 code (`from manim import *`), not manimgl / 3b1b manimlib.
Exactly one Scene subclass per file. Return the complete file in a single ```python block.
After each render you will see either the error or frames from the video. Fix errors, then fix anything
that overlaps, runs off-screen, is illegible, or does not explain the idea. When the video already explains
the idea cleanly, reply LGTM with no code."""

REVIEW = ("Above are evenly spaced frames from your render, ending on the last frame. "
          "Return the full revised file, or reply LGTM if it is good as is.")

# Appended to scene.py at render time. After each play/wait it notes objects cut off by the frame edge,
# and at the end objects that were never on screen. Objects parked off-screen that later come into view
# (slide-ins, camera pans) are not flagged.
OFFSCREEN_CHECK = '''

def _check_frame(self):
    frame = getattr(self.camera, "frame", None)
    cx, cy = (frame.get_x(), frame.get_y()) if frame else (0, 0)
    w, h = (frame.width, frame.height) if frame else (config.frame_width, config.frame_height)
    seen = self.__dict__.setdefault("_seen", {})
    for m in self.mobjects:
        if m is frame or m.has_no_points() and not m.submobjects:
            continue
        l, r, b, t = m.get_left()[0] - cx, m.get_right()[0] - cx, m.get_bottom()[1] - cy, m.get_top()[1] - cy
        name = getattr(m, "original_text", None) or getattr(m, "tex_string", None) or type(m).__name__
        visible = l < w / 2 and r > -w / 2 and b < h / 2 and t > -h / 2
        entry = seen.setdefault(id(m), [name[:60], self.renderer.time, False])
        entry[2] |= visible
        if visible and (l < -w / 2 - .05 or r > w / 2 + .05 or b < -h / 2 - .05 or t > h / 2 + .05):
            _note(f"t={self.renderer.time:.1f}s: {entry[0]!r} is cut off by the frame edge")

def _note(line):
    with open("offscreen.txt", "a") as f:
        f.write(line + "\\n")

def _wrap(orig, after):
    def run(self, *a, **k):
        out = orig(self, *a, **k)
        if not isinstance(self, ThreeDScene):
            after(self)
        return out
    return run

def _report_unseen(self):
    for name, t, visible in self.__dict__.get("_seen", {}).values():
        if not visible:
            _note(f"t={t:.1f}s: {name!r} is entirely off-screen and never comes into view")

Scene.play = _wrap(Scene.play, _check_frame)
Scene.wait = _wrap(Scene.wait, _check_frame)
Scene.tear_down = _wrap(Scene.tear_down, _report_unseen)
'''

client = anthropic.Anthropic(base_url=LOCAL_URL, api_key="ollama") if LOCAL_URL else anthropic.Anthropic()
CLAUDE_ONLY = {} if LOCAL_URL else dict(
    thinking={"type": "adaptive"},
    output_config={"effort": "high"},
    betas=["server-side-fallback-2026-07-01"],
    fallbacks="default",
)
USAGE: list[dict] = []  # token counts of each llm() call, read by evals/run.py


@dataclass
class Render:
    ok: bool
    log: str
    code: str
    video: Path | None = None
    frames: list[bytes] = field(default_factory=list)
    offscreen: str = ""


def llm(msgs: list[dict], system: str = SYSTEM, model: str = MODEL):
    with client.beta.messages.stream(
        model=model,
        max_tokens=64000,
        system=system,
        messages=msgs,
        **CLAUDE_ONLY,
    ) as stream:
        resp = stream.get_final_message()
    USAGE.append({"input": resp.usage.input_tokens, "output": resp.usage.output_tokens})
    if resp.stop_reason == "refusal":
        raise RuntimeError(f"Model declined the request: {resp.stop_details}")
    return resp


def extract_code(text: str) -> str | None:
    blocks = re.findall(r"```(?:python|py)?[ \t]*\n(.*?)```", text, re.S)
    return blocks[-1] if blocks else None


def grab_frames(video: Path, n: int = 6) -> list[bytes]:
    """n evenly spaced frames ending on the last one (skips the usually-blank first frame)."""
    total = int(subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets",
         "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", str(video)],
        capture_output=True, text=True, check=True).stdout)
    picks = sorted({max(total * k // n - 1, 0) for k in range(1, n + 1)})
    out = video.parent / "frames"
    out.mkdir(exist_ok=True)
    select = "+".join(f"eq(n\\,{i})" for i in picks)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-vf", f"select={select}",
                    "-fps_mode", "vfr", str(out / "%02d.png")], check=True)
    return [p.read_bytes() for p in sorted(out.glob("*.png"))]


def render(code: str, workdir: Path, quality: str = "l", timeout: int = 300) -> Render:
    """Render code in workdir. With RENDER_JOBS_DIR set (production), the render runs in the
    isolated renderer container (see sandbox.py); otherwise it runs here as a subprocess."""
    if os.getenv("RENDER_JOBS_DIR"):
        from sandbox import render_in_sandbox
        return render_in_sandbox(code, workdir, quality, timeout)
    return render_local(code, workdir, quality, timeout)


def render_local(code: str, workdir: Path, quality: str = "l", timeout: int = 300) -> Render:
    """Run manim on code in workdir as a plain subprocess. Not isolated: generated code can read
    this machine's files. Fine for local dev and evals; production goes through sandbox.py."""
    workdir.mkdir(parents=True, exist_ok=True)
    (workdir / "scene.py").write_text(code + OFFSCREEN_CHECK)
    try:
        p = subprocess.run(
            ["manim", f"-q{quality}", "--media_dir", "media", "-o", "out", "scene.py"],
            cwd=workdir, capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL,
            env={"PATH": os.environ["PATH"], "HOME": str(workdir)},  # keep API keys / bucket creds out of generated code
        )
    except subprocess.TimeoutExpired:
        return Render(False, f"Render timed out after {timeout}s.", code)
    videos = sorted((workdir / "media").rglob("out.mp4"))
    if p.returncode or not videos:  # LaTeX's own error lines are in its log, often cut from the tail below
        tex = [l for log in workdir.rglob("*.log") for l in log.read_text(errors="replace").splitlines()
               if re.match(r"!|l\.\d", l)]
        return Render(False, "\n".join(tex + [(p.stdout + p.stderr)[-6000:]]), code)
    warnings = workdir / "offscreen.txt"
    lines = warnings.read_text().splitlines() if warnings.exists() else []
    first = {}
    for line in lines:  # report each object once, at the first time it was cut off
        first.setdefault(line.split(": ", 1)[1], line)
    return Render(True, p.stderr[-2000:], code, videos[0], grab_frames(videos[0]), "\n".join(first.values()))


def image_block(png: bytes) -> dict:
    return {"type": "image", "source": {"type": "base64", "media_type": "image/png",
                                        "data": base64.b64encode(png).decode()}}


def make_video(request: str, workdir: Path, max_turns: int = 5) -> tuple[Render | None, list[dict]]:
    """Returns the last successful render (or None) and the full conversation."""
    msgs = [{"role": "user", "content": request}]
    best = None
    for turn in range(max_turns):
        resp = llm(msgs)
        msgs.append({"role": "assistant", "content": resp.content})  # keep thinking blocks intact
        code = extract_code("".join(b.text for b in resp.content if b.type == "text"))
        if code is None:  # LGTM (or no code at all on the first turn -> best stays None)
            if not (best and best.offscreen):
                break
            msgs.append({"role": "user", "content": f"Not accepted, the layout check still finds:\n{best.offscreen}\n"
                                                    "Return the full revised file."})
            continue
        r = render(code, workdir / f"turn{turn}")
        if r.ok:
            best = r
            review = (f"Layout check found:\n{r.offscreen}\nIf content runs off-screen, clear or replace earlier "
                      f"content before adding more, rather than nudging positions.\n\n{REVIEW}") if r.offscreen else REVIEW
            msgs.append({"role": "user", "content": [*map(image_block, r.frames), {"type": "text", "text": review}]})
        else:
            msgs.append({"role": "user", "content": f"Render failed:\n{r.log}"})
    return best, msgs


def to_jsonable(msgs: list[dict]) -> list[dict]:
    """Conversation for logging: SDK blocks -> dicts, image bytes dropped."""
    out = []
    for m in msgs:
        content = m["content"]
        if not isinstance(content, str):
            content = [b.model_dump(mode="json") if hasattr(b, "model_dump") else b for b in content]
            content = [{"type": "image", "omitted": True} if b.get("type") == "image" else b for b in content]
        out.append({"role": m["role"], "content": content})
    return out
