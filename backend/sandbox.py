"""Isolated rendering of model-written Manim code.

Two halves that share one directory, RENDER_JOBS_DIR:

* render_in_sandbox() runs in the backend. It drops a job (the code) into the directory and waits
  for the result. agent.render() calls it when RENDER_JOBS_DIR is set.
* main() runs in the separate renderer container (`python sandbox.py`). That container has no
  network, no secrets and a read-only filesystem (see docker-compose files). For each job it forks
  a child that drops to an unprivileged user, sets resource limits, and runs agent.render_local in
  a private temp dir it cannot see the job directory from. Only the video, frames and log come back.

The job protocol is files: <job>/request.json appears atomically; the worker claims it by renaming
it to claimed.json; it writes out.mp4, frame_NN.png, then result.json last (atomically).
"""
import json
import logging
import multiprocessing as mp
import os
import resource
import shutil
import tempfile
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

logger = logging.getLogger(__name__)

JOBS_DIR = Path(os.getenv("RENDER_JOBS_DIR", "/jobs"))
QUEUE_TIMEOUT = int(os.getenv("RENDER_QUEUE_TIMEOUT", "900"))  # seconds a job may wait + run
SANDBOX_UID = int(os.getenv("RENDER_UID", "65534"))  # "nobody"
MEM_MB = int(os.getenv("RENDER_MEM_MB", "2048"))  # address-space cap per render process
WORKERS = int(os.getenv("RENDER_WORKERS", str(os.cpu_count() or 1)))  # manim uses ~1 core


def _write_atomic(path: Path, text: str) -> None:
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text)
    os.rename(tmp, path)


# --- backend side ---------------------------------------------------------------------------

def render_in_sandbox(code: str, workdir: Path, quality: str = "l", timeout: int = 300):
    from agent import Render

    job = JOBS_DIR / uuid.uuid4().hex
    job.mkdir()
    try:
        _write_atomic(job / "request.json", json.dumps({"code": code, "quality": quality, "timeout": timeout}))
        deadline = time.monotonic() + QUEUE_TIMEOUT
        while not (job / "result.json").exists():
            if time.monotonic() > deadline:
                return Render(False, "The renderer did not finish in time (it may be overloaded or down).", code)
            time.sleep(0.5)
        result = json.loads((job / "result.json").read_text())
        if not result["ok"]:
            return Render(False, result["log"], code)
        workdir.mkdir(parents=True, exist_ok=True)
        video = workdir / "out.mp4"
        shutil.copyfile(job / "out.mp4", video)
        frames = [p.read_bytes() for p in sorted(job.glob("frame_*.png"))]
        return Render(True, result["log"], code, video, frames, result.get("offscreen", ""))
    finally:
        shutil.rmtree(job, ignore_errors=True)


# --- renderer container side ----------------------------------------------------------------

def _child(code: str, quality: str, timeout: int, private: str, conn) -> None:
    """Runs in a forked process: drop privileges, then render. Never returns to the worker loop."""
    try:
        resource.setrlimit(resource.RLIMIT_AS, (MEM_MB << 20, MEM_MB << 20))
        resource.setrlimit(resource.RLIMIT_FSIZE, (1 << 30, 1 << 30))  # no file over 1 GB
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
        os.setgroups([])
        os.setgid(SANDBOX_UID)
        os.setuid(SANDBOX_UID)  # loses every capability; cannot read the 0700 jobs dir
        os.chdir(private)
        from agent import render_local
        r = render_local(code, Path(private) / "w", quality, timeout)
        conn.send({"ok": r.ok, "log": r.log, "video": str(r.video) if r.video else None, "frames": r.frames,
                   "offscreen": r.offscreen})
    except BaseException as e:  # report anything, including MemoryError, as a failed render
        conn.send({"ok": False, "log": f"Renderer error: {type(e).__name__}: {e}", "video": None, "frames": []})
    finally:
        conn.close()


def _run_job(job: Path) -> None:
    private = Path(tempfile.mkdtemp(prefix="render-"))
    try:
        req = json.loads((job / "claimed.json").read_text())
        os.chown(private, SANDBOX_UID, SANDBOX_UID)
        recv, send = mp.Pipe(duplex=False)
        p = mp.get_context("fork").Process(
            target=_child, args=(req["code"], req["quality"], req["timeout"], str(private), send))
        p.start()
        send.close()
        # render_local enforces req["timeout"] on manim; the margin covers frame extraction.
        if recv.poll(req["timeout"] + 60):
            result = recv.recv()
        else:
            result = {"ok": False, "log": "Render timed out.", "video": None, "frames": []}
        p.kill()
        p.join()
        if not job.exists():  # backend gave up waiting
            return
        if result["ok"]:
            shutil.copyfile(result["video"], job / "out.mp4")
            for i, png in enumerate(result["frames"]):
                (job / f"frame_{i:02d}.png").write_bytes(png)
        _write_atomic(job / "result.json", json.dumps(
            {"ok": result["ok"], "log": result["log"], "offscreen": result.get("offscreen", "")}))
    except Exception as e:
        logger.exception(f"Job {job.name} failed")
        if job.exists():
            _write_atomic(job / "result.json", json.dumps({"ok": False, "log": f"Renderer error: {e}"}))
    finally:
        shutil.rmtree(private, ignore_errors=True)


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    import agent  # noqa: F401  import before forking so children only look it up
    JOBS_DIR.mkdir(parents=True, exist_ok=True)
    os.chmod(JOBS_DIR, 0o700)  # the sandboxed child must not see other jobs
    logger.info(f"Renderer watching {JOBS_DIR} with {WORKERS} workers")
    with ThreadPoolExecutor(WORKERS) as pool:
        while True:
            for job in JOBS_DIR.iterdir():
                try:
                    os.rename(job / "request.json", job / "claimed.json")  # atomic claim
                except (FileNotFoundError, NotADirectoryError):
                    continue
                pool.submit(_run_job, job)
            time.sleep(0.25)


if __name__ == "__main__":
    main()
