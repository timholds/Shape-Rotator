"""Renders through the sandbox job protocol and checks what comes back.

Starts the renderer worker (sandbox.py) in a subprocess against a temp jobs dir, then renders
through agent.render() with RENDER_JOBS_DIR set, exactly as the backend does in production.
Needs manim, ffmpeg and root (the worker drops each render to an unprivileged user), so it runs
inside the backend image:  docker compose run --rm -u root backend python -m pytest tests -v
"""
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND))

pytestmark = pytest.mark.skipif(os.geteuid() != 0, reason="the renderer worker must run as root")


@pytest.fixture(scope="module")
def sandbox(tmp_path_factory):
    jobs = tmp_path_factory.mktemp("jobs")
    env = {**os.environ, "RENDER_JOBS_DIR": str(jobs), "RENDER_WORKERS": "2"}
    worker = subprocess.Popen([sys.executable, "sandbox.py"], cwd=BACKEND, env=env)
    time.sleep(2)
    os.environ["RENDER_JOBS_DIR"] = str(jobs)
    os.environ["RENDER_QUEUE_TIMEOUT"] = "240"
    import agent
    yield agent, jobs
    worker.terminate()
    worker.wait()
    del os.environ["RENDER_JOBS_DIR"]


SCENE = "from manim import *\nclass A(Scene):\n    def construct(self):\n{body}\n"


def render(agent, tmp_path, body, **kw):
    return agent.render(SCENE.format(body=body), tmp_path / "out", **kw)


def test_renders_video_and_frames(sandbox, tmp_path):
    agent, jobs = sandbox
    r = render(agent, tmp_path, "        self.play(Create(Circle()))")
    assert r.ok, r.log
    assert r.video.exists() and r.video.is_relative_to(tmp_path)
    assert len(r.frames) == 6
    assert r.offscreen == ""
    assert list(jobs.iterdir()) == []  # job dir cleaned up


def test_offscreen_report_comes_back(sandbox, tmp_path):
    agent, _ = sandbox
    r = render(agent, tmp_path, "        self.play(FadeIn(Square().shift(RIGHT * 7)))\n"
                                "        self.add(Circle().shift(UP * 20)); self.wait(0.2)")
    assert r.ok, r.log
    assert "'Square' is cut off by the frame edge" in r.offscreen
    assert "'Circle' is entirely off-screen" in r.offscreen


def test_generated_code_cannot_see_jobs_or_write_outside(sandbox, tmp_path):
    agent, jobs = sandbox
    r = render(agent, tmp_path, f"        import os; os.listdir({str(jobs)!r})")
    assert not r.ok and "PermissionError" in r.log
    r = render(agent, tmp_path, f"        open({str(BACKEND / 'pwned')!r}, 'w')")
    assert not r.ok and "PermissionError" in r.log


def test_memory_cap_and_timeout(sandbox, tmp_path):
    agent, _ = sandbox
    r = render(agent, tmp_path, "        x = bytearray(8 << 30)")
    assert not r.ok and "MemoryError" in r.log
    r = render(agent, tmp_path, "        while True: pass", timeout=5)
    assert not r.ok and "timed out" in r.log


def test_lgtm_rejected_while_layout_problems_remain(sandbox, tmp_path, monkeypatch):
    """make_video() must see the sandbox's off-frame report, or it would accept a cut-off video."""
    agent, _ = sandbox
    from types import SimpleNamespace
    offscreen = SCENE.format(body="        self.play(FadeIn(Square().shift(RIGHT * 7)))")
    fixed = SCENE.format(body="        self.play(FadeIn(Square()))")
    replies = iter([f"```python\n{offscreen}```", "LGTM", f"```python\n{fixed}```", "LGTM"])
    monkeypatch.setattr(agent, "llm", lambda msgs: SimpleNamespace(
        content=[SimpleNamespace(type="text", text=next(replies))]))

    best, msgs = agent.make_video("a square", tmp_path)

    texts = [m["content"] for m in msgs if m["role"] == "user" and isinstance(m["content"], str)]
    assert any(t.startswith("Not accepted") and "'Square' is cut off" in t for t in texts)
    assert best.ok and best.code == fixed and best.offscreen == ""
    assert next(replies, None) is None  # stopped at the second LGTM
