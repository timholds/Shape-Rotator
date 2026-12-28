"""The scene author's tools: render a scene file with the layout checker, and look up ManimCE's API.

Scene code is written by a model and is untrusted. It runs only inside render_check's child
process, with a timeout, its own working directory, and an environment stripped to what ManimCE
needs (so an API key in this process's environment is not visible to it). That limits accidents; it
is NOT a sandbox. Deploy the pipeline where the render process has no network access and has CPU,
memory and disk limits (a container or VM per job).
"""

from __future__ import annotations

import ast
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
RENDER_CHECK = REPO / "evals" / "render_check.py"

# What a ManimCE render needs from the environment: tools on PATH (latex, dvisvgm, ffmpeg), a
# home for caches, and the locale. Nothing else is passed on, credentials included.
ENV_KEEP = ("PATH", "HOME", "LANG", "LC_ALL", "LC_CTYPE", "TMPDIR", "XDG_CACHE_HOME",
            "TEXMFHOME", "TEXMFVAR", "TEXMFCONFIG")
MAX_TRACEBACK_CHARS = 4000
LOOKUP_TIMEOUT_S = 60.0
NAME_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*(\.[A-Za-z_][A-Za-z0-9_]*){0,3}$")


@dataclass
class RenderResult:
    index: int
    dir: Path              # holds scene.py, render/ (render_check's output) and summary.txt
    ok: bool
    summary: str           # render_check's plain-text summary, or why the file was not rendered
    traceback: str | None
    report: dict | None    # the scene's report.json
    n_findings: int        # layout defects (warnings such as tiny_text not included)
    duration_s: float | None
    wall_s: float | None
    rendered: bool = True  # False when the file failed the pre-check and was not run
    ends_empty: bool | None = None  # the last frame shows nothing (None: not rendered, or could not be read)

    @property
    def video(self) -> Path | None:
        if self.ok and self.report and self.report.get("video"):
            return self.dir / "render" / self.report["scene"] / self.report["video"]
        return None

    @property
    def scene_dir(self) -> Path | None:
        return self.dir / "render" / self.report["scene"] if self.report else None

    def to_dict(self) -> dict:
        return {"index": self.index, "dir": str(self.dir), "ok": self.ok, "rendered": self.rendered,
                "n_findings": self.n_findings, "ends_empty": self.ends_empty,
                "duration_s": self.duration_s, "wall_s": self.wall_s,
                "counts": (self.report or {}).get("counts"),
                "error": None if self.ok else (self.summary.splitlines() or [""])[-1][:300]}


def precheck(code: str, scene_name: str) -> str | None:
    """Why the file cannot be rendered as it stands (None if it can be tried)."""
    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        return f"SyntaxError: {exc.msg} (line {exc.lineno})"
    names = [n.name for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]
    if scene_name not in names:
        return f"the file defines no class named {scene_name}; the scene class must have that name"
    return None


def render(code: str, scene_name: str, out_dir: Path, *, index: int, quality: str = "low",
           timeout_s: float = 600.0) -> RenderResult:
    """Write the code to OUT_DIR/scene.py and render SCENE_NAME from it with render_check."""
    out_dir.mkdir(parents=True, exist_ok=True)
    scene_file = out_dir / "scene.py"
    scene_file.write_text(code)
    problem = precheck(code, scene_name)
    if problem is not None:
        result = RenderResult(index, out_dir, False, f"scene.py was not rendered: {problem}", None, None, 0, None,
                              None, rendered=False)
        (out_dir / "summary.txt").write_text(result.summary + "\n")
        return result

    work = out_dir / "work"  # the scene's working directory: anything it writes lands here
    work.mkdir(exist_ok=True)
    cmd = [sys.executable, "-I", str(RENDER_CHECK), str(scene_file), "--out", str(out_dir / "render"),
           "--scene", scene_name, "--quality", quality, "--timeout", str(timeout_s)]
    env = {k: os.environ[k] for k in ENV_KEEP if k in os.environ}
    try:
        proc = subprocess.run(cmd, cwd=work, env=env, capture_output=True, text=True, timeout=timeout_s + 120)
        summary = proc.stdout.strip() or proc.stderr.strip()[-2000:] or f"render_check exited with {proc.returncode}"
    except subprocess.TimeoutExpired:
        summary = f"scene.py: timeout (no result after {timeout_s + 120:.0f}s)"

    run = _read_json(out_dir / "render" / "run.json")
    report = _read_json(out_dir / "render" / scene_name / "report.json")
    ok = bool(run and run.get("status") == "ok" and report and report.get("status") == "ok")
    tb = None
    if report and report.get("error"):
        tb = report["error"].get("traceback")
    elif run and run.get("error") and run["error"] not in summary:
        tb = run["error"]  # the file failed before any scene ran (an import-time error)
    if tb:
        tb = tb.replace(str(scene_file), "scene.py")
    result = RenderResult(
        index=index, dir=out_dir, ok=ok, summary=summary, traceback=tb, report=report,
        n_findings=len(report["defects"]) if report else 0,
        duration_s=report.get("duration_s") if ok else None,
        wall_s=run.get("wall_s") if run else None,
    )
    if result.video is not None:
        try:
            result.ends_empty = last_frame_is_empty(result.video)
        except Exception:  # noqa: BLE001 - an unreadable video is not a reason to fail a render that worked
            result.ends_empty = None
    (out_dir / "summary.txt").write_text(summary + ("\n\n" + tb if tb else "") + "\n")
    return result


EMPTY_MAX_LEVEL = 24  # of 255: a frame whose brightest pixel is darker than this shows nothing


def last_frame_is_empty(video: Path) -> bool | None:
    """Whether the video's last frame is blank: every pixel near black, as after a fade-out."""
    import av

    last = None
    with av.open(str(video)) as container:
        stream = container.streams.video[0]
        if container.duration:  # from a keyframe shortly before the end, decode to the end
            container.seek(max(0, container.duration - 2 * av.time_base), backward=True)
        for frame in container.decode(stream):
            last = frame
    if last is None:
        return None
    return last.to_image().convert("L").getextrema()[1] < EMPTY_MAX_LEVEL


def _read_json(path: Path) -> dict | None:
    try:
        return json.loads(path.read_text())
    except (OSError, json.JSONDecodeError):
        return None


def tool_report(result: RenderResult, *, renders_left: int, target_s: float) -> str:
    """What the scene author reads after a render."""
    lines = [f"Render {result.index}: {'ok' if result.ok else 'failed'}. Renders left: {renders_left}.", "",
             result.summary]
    if result.traceback:
        lines += ["", "Traceback (from the first line in scene.py):", result.traceback[-MAX_TRACEBACK_CHARS:].rstrip()]
    if result.ok:
        lines += ["", f"Video length {result.duration_s:.1f}s; the storyboard asks for about {target_s:.0f}s."]
        if result.n_findings:
            lines.append(f"The layout checker reported {result.n_findings} defect(s) above.")
        else:
            lines.append("The layout checker reported no defects.")
        if result.ends_empty:
            lines.append("The last frame is empty: the scene fades out or clears the frame at the end. End on the "
                         "picture the plan's `hands_off` describes and hold it; the scenes are joined with a "
                         "crossfade, which makes the transition.")
    return "\n".join(lines)


# --------------------------------------------------------------------------- lookup

_LOOKUP_SCRIPT = r'''
import difflib, inspect, json, sys
import manim

def first_paragraphs(doc, limit=2500):
    doc = inspect.cleandoc(doc or "")
    return doc[:limit] + (" ..." if len(doc) > limit else "")

name = sys.argv[1]
obj, path = manim, []
for part in name.split("."):
    if not hasattr(obj, part):
        pool = [n for n in dir(obj) if not n.startswith("_")]
        close = difflib.get_close_matches(part, pool, n=8, cutoff=0.5)
        where = "manim" + "".join("." + p for p in path)
        print(json.dumps({"found": False, "missing": part, "where": where, "close": close}))
        sys.exit(0)
    obj, path = getattr(obj, part), path + [part]

out = {"found": True, "name": name, "kind": type(obj).__name__}
try:
    out["module"] = inspect.getmodule(obj).__name__
except AttributeError:
    pass
if inspect.isclass(obj):
    out["bases"] = [c.__name__ for c in obj.__mro__[1:6]]
    try:
        out["signature"] = f"{obj.__name__}{inspect.signature(obj.__init__)}".replace("(self, ", "(", 1)
    except (TypeError, ValueError):
        pass
    out["methods"] = sorted(n for n, v in vars(obj).items() if not n.startswith("_") and callable(v))[:80]
elif callable(obj):
    try:
        out["signature"] = f"{path[-1]}{inspect.signature(obj)}"
    except (TypeError, ValueError):
        pass
else:
    out["value"] = repr(obj)[:300]
out["doc"] = first_paragraphs(getattr(obj, "__doc__", None)) if not isinstance(obj, (int, float, str, tuple)) else ""
print(json.dumps(out))
'''


def lookup(name: str) -> str:
    """Signature, bases, methods and docstring of a name in the installed ManimCE, as text."""
    name = name.strip().removeprefix("manim.")
    if not NAME_RE.match(name):
        return "Give a name such as `Axes`, `Axes.plot` or `always_redraw` (letters, digits, dots)."
    env = {k: os.environ[k] for k in ENV_KEEP if k in os.environ}
    try:
        proc = subprocess.run([sys.executable, "-I", "-c", _LOOKUP_SCRIPT, name], env=env,
                              capture_output=True, text=True, timeout=LOOKUP_TIMEOUT_S)
        info = json.loads(proc.stdout.strip().splitlines()[-1])
    except (subprocess.TimeoutExpired, json.JSONDecodeError, IndexError):
        return f"lookup of {name} failed; rely on the render's traceback instead"
    if not info["found"]:
        close = ", ".join(info["close"]) or "none"
        return (f"{info['where']} has no attribute {info['missing']!r} in ManimCE 0.19. Close names: {close}."
                + (" (`manim` here is ManimCE, not manimgl.)" if info["where"] == "manim" else ""))
    lines = [f"{info['name']} ({info['kind']}, in {info.get('module', '?')})"]
    if "signature" in info:
        lines.append(info["signature"])
    if info.get("bases"):
        lines.append("bases: " + ", ".join(info["bases"]))
    if info.get("methods"):
        lines.append("methods: " + ", ".join(info["methods"]))
    if "value" in info:
        lines.append("value: " + info["value"])
    if info.get("doc"):
        lines += ["", info["doc"]]
    return "\n".join(lines)
