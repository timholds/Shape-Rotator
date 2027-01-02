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
VISION = os.getenv("SHAPE_VISION", "1") != "0"  # 0 for text-only models: reviews get the checks but no frames

SYSTEM = """You write Manim Community v0.19 code (`from manim import *`), not manimgl / 3b1b manimlib.
Exactly one Scene subclass per file. Return the complete file in a single ```python block.
Build the video as a sequence of steps with `slide(self, "step title", *mobjects)`: it clears the screen, shows
the title, stacks the mobjects below it and scales them to fit the frame. Keep each slide to 1-4 items.
Use MathTex for anything with math symbols and Text only for plain words; never put $, ^, _ or \\ in Text.
After each render you will see either the error or frames from the video. Fix errors, then fix anything
that overlaps, runs off-screen, is illegible, or does not explain the idea. When the video already explains
the idea cleanly, reply LGTM with no code."""

REVIEW = ("Above are evenly spaced frames from your render, ending on the last frame. " if VISION else
          "The render succeeded. ") + (
          "Return the full revised file, or reply LGTM if it is good as is.")

CHECK_SYSTEM = """You check the mathematics in a Manim scene before it is published. You are given the scene's
code. Write a plain top-level Python script (no manim, no classes, no functions you do not call) that checks
every mathematical claim the video shows or states: equations, numeric values, matrices and their products,
and statements in words. Start with `from sympy import *` and use exact arithmetic. Use concrete numbers only,
never symbols: test a general statement on a few specific examples (small matrices, numbers, functions).
Call `check(condition, "the claim, as the video states it")` once per claim, where condition is a plain
True/False; `check` is already defined. Recompute every value from its definition: never copy a value the
video claims into the computation that checks it, and check the video's own numbers directly (multiply its
matrices, substitute its values) instead of comparing them with a library routine whose conventions may
differ (do not call decomposition routines such as cholesky, LU or QR). Ignore layout, colours and wording. sympy notes: M.T, M.is_upper, M.is_lower, M.is_symmetric(),
M.is_positive_definite, M.det(), M.eigenvals() (a dict); compare exact values with ==.
Return only the script in one ```python block."""

# Runs a check script through render(), so through the sandbox in production. Each top-level statement runs
# on its own: one that errors (e.g. an undecidable comparison) is skipped instead of losing every check.
# A false claim fails the "render"; otherwise a tiny empty scene renders.
MATH_RUNNER = """import ast
from sympy import *
_fails = []
def check(ok, claim):
    if not ok: _fails.append(claim)
for _node in ast.parse({script!r}).body:
    try: exec(compile(ast.Module([_node], []), "check", "exec"))
    except Exception: pass
if _fails: raise AssertionError("MATH CHECK FAILED" + "".join(f"\\n- {{c}}" for c in _fails))
from manim import *
class MathCheckDone(Scene):
    def construct(self):
        self.wait(0.1)
"""

# Put in front of scene code that calls slide() without defining it, so the scene file stands alone.
SLIDE = '''
def slide(scene, title, *items, wait=2):
    items = [s for m in items for s in (m.submobjects if type(m) is VGroup else [m])]
    if scene.mobjects:
        scene.play(*[FadeOut(m) for m in scene.mobjects])
    head = Text(title, font_size=40).to_edge(UP, buff=0.4)
    head.scale(min(1, (config.frame_width - 1) / head.width))
    body = VGroup(*items).arrange(DOWN, buff=0.4)
    if items:
        body.scale(min(1, (config.frame_width - 1) / body.width,
                       (config.frame_height - head.height - 1.4) / body.height))
        body.next_to(head, DOWN, buff=0.5)
    scene.play(Write(head))
    for m in items:
        scene.play(FadeIn(m))
    scene.wait(wait)
    return body
'''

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


_text_init = Text.__init__
def _checked_text_init(self, text, *a, **k):
    if any(c in text for c in "$^\\\\") or "_{" in text:
        _note(f"note: Text({text[:50]!r}) shows LaTeX characters literally; use MathTex for math")
    _text_init(self, text, *a, **k)
Text.__init__ = _checked_text_init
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
    checks: str = ""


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
        tex = []
        for log in workdir.rglob("*.log"):
            errors = [l for l in log.read_text(errors="replace").splitlines() if re.match(r"!|l\.\d", l)]
            source = log.with_suffix(".tex")
            if errors and source.exists():  # name the string that failed, not just LaTeX's complaint
                body = source.read_text().split("\\begin{document}")[-1].split("\\end{document}")[0]
                tex += [f"LaTeX failed on: {body.strip()!r}", *errors,
                        "(Tex is text mode: math such as \\cdot, ^ or _ needs MathTex or $...$.)"]
        return Render(False, "\n".join(tex + [(p.stdout + p.stderr)[-6000:]]), code)
    warnings = workdir / "offscreen.txt"
    lines = warnings.read_text().splitlines() if warnings.exists() else []
    first = {}
    for line in lines:  # report each object once, at the first time it was cut off
        first.setdefault(line.split(": ", 1)[1], line)
    return Render(True, p.stderr[-2000:], code, videos[0], grab_frames(videos[0]), "\n".join(first.values()))


def math_check(code: str, workdir: Path) -> str:
    """Claims in the scene that a model-written sympy script finds false; "" if none were found."""
    resp = llm([{"role": "user", "content": f"```python\n{code}```"}], CHECK_SYSTEM)
    script = extract_code("".join(b.text for b in resp.content if b.type == "text"))
    if not script:
        return ""
    r = render(MATH_RUNNER.format(script=script), workdir)
    if r.ok or "MATH CHECK FAILED" not in r.log:
        return ""
    found = r.log[r.log.rindex("MATH CHECK FAILED") + 18:].strip()
    return f"A sympy check of the scene's math found these claims false:\n{found}\nFix the math."


def image_block(png: bytes) -> dict:
    return {"type": "image", "source": {"type": "base64", "media_type": "image/png",
                                        "data": base64.b64encode(png).decode()}}


def problems(r: Render) -> str:
    out = []
    if r.offscreen:
        out.append(f"Render checks found:\n{r.offscreen}\nIf content runs off-screen, clear or replace earlier "
                   "content before adding more (slide() does this), rather than nudging positions.")
    if r.checks:
        out.append(r.checks)
    return "\n\n".join(out)


def make_video(request: str, workdir: Path, max_turns: int = 5,
               check=math_check) -> tuple[Render | None, list[dict]]:
    """Returns the last successful render (or None) and the full conversation.
    check(code, dir) runs after each successful render and returns problems to send back, or "" if none."""
    msgs = [{"role": "user", "content": request}]
    best = None
    for turn in range(max_turns):
        resp = llm(msgs)
        msgs.append({"role": "assistant", "content": resp.content})  # keep thinking blocks intact
        code = extract_code("".join(b.text for b in resp.content if b.type == "text"))
        if code is None:  # LGTM (or no code at all on the first turn -> best stays None)
            if not (best and (best.offscreen or best.checks)):
                break
            msgs.append({"role": "user", "content": f"Not accepted, the checks still find:\n{problems(best)}\n"
                                                    "Return the full revised file."})
            continue
        if "slide(" in code and "def slide(" not in code:
            code = f"from manim import *\n{SLIDE}\n{code}"
        r = render(code, workdir / f"turn{turn}")
        if r.ok:
            r.checks = check(code, workdir / f"turn{turn}" / "check")
            best = r
            review = f"{problems(r)}\n\n{REVIEW}" if r.offscreen or r.checks else REVIEW
            frames = [*map(image_block, r.frames)] if VISION else []
            msgs.append({"role": "user", "content": [*frames, {"type": "text", "text": review}]})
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
