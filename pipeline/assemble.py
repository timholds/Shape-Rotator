"""Join the scenes, in order, into one video."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from fractions import Fraction
from pathlib import Path


class AssembleError(RuntimeError):
    pass


def assemble(videos: list[Path], out: Path, *, crossfade_s: float = 0.5, timeout_s: float = 600.0) -> Path:
    """Join VIDEOS into OUT, each crossfading into the next over CROSSFADE_S seconds.

    Every scene ends by holding its last picture (scene.md), so the crossfade is the transition:
    into an empty frame it reads as a fade to black, and into a scene that redraws the same
    picture it cannot be seen. The video is CROSSFADE_S shorter per join. With CROSSFADE_S = 0
    the scenes are cut together end to end.
    """
    if not videos:
        raise AssembleError("no videos to assemble")
    if crossfade_s < 0:
        raise AssembleError("crossfade_s must not be negative")
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        raise AssembleError("ffmpeg is not on PATH")
    out.parent.mkdir(parents=True, exist_ok=True)
    if len(videos) == 1:
        shutil.copyfile(videos[0], out)
        return out
    if crossfade_s > 0:
        _crossfade(ffmpeg, videos, out, crossfade_s, timeout_s)
    else:
        _concat(ffmpeg, videos, out, timeout_s)
    return out


ENCODE = ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart"]


def _crossfade(ffmpeg: str, videos: list[Path], out: Path, crossfade_s: float, timeout_s: float) -> None:
    lengths = [duration_s(v) for v in videos]
    fade = min(crossfade_s, 0.5 * min(lengths))  # never more than half of the shortest scene
    rate = frame_rate(videos[0])
    # xfade wants inputs with one time base and frame rate; render_check renders every scene alike,
    # and this makes sure of it.
    graph = [f"[{i}:v]settb=AVTB,fps={rate},format=yuv420p[s{i}]" for i in range(len(videos))]
    prev, elapsed = "s0", 0.0
    for i in range(1, len(videos)):
        elapsed += lengths[i - 1] - fade  # where the joined video so far starts to fade out
        label = f"x{i}"
        graph.append(f"[{prev}][s{i}]xfade=transition=fade:duration={fade:.3f}:offset={elapsed:.3f}[{label}]")
        prev = label
    cmd = [ffmpeg, "-y", "-v", "error"]
    for v in videos:
        cmd += ["-i", str(v)]
    cmd += ["-filter_complex", ";".join(graph), "-map", f"[{prev}]", *ENCODE, str(out)]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout_s)
    if proc.returncode != 0 or not out.exists() or out.stat().st_size == 0:
        raise AssembleError("ffmpeg could not crossfade the scenes: " + proc.stderr.strip()[-500:])


def _concat(ffmpeg: str, videos: list[Path], out: Path, timeout_s: float) -> None:
    """End to end. Stream copy when the inputs match (render_check renders every scene at the same
    size, frame rate and codec), re-encoding only if that fails."""
    with tempfile.TemporaryDirectory() as tmp:
        listing = Path(tmp) / "inputs.txt"
        # the concat demuxer's quoting: single quotes, with ' written as '\''
        listing.write_text("".join("file '" + str(v.resolve()).replace("'", "'\\''") + "'\n" for v in videos))
        base = [ffmpeg, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(listing)]
        attempts = [base + ["-c", "copy", "-movflags", "+faststart", str(out)], base + [*ENCODE, str(out)]]
        errors = []
        for cmd in attempts:
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout_s)
            if proc.returncode == 0 and out.exists() and out.stat().st_size > 0:
                return
            errors.append(proc.stderr.strip()[-500:])
    raise AssembleError("ffmpeg could not join the scenes: " + " | ".join(errors))


def _probe(video: Path, entries: str, stream: bool) -> str:
    ffprobe = shutil.which("ffprobe")
    if ffprobe is None:
        raise AssembleError("ffprobe is not on PATH")
    select = ["-select_streams", "v:0"] if stream else []
    proc = subprocess.run([ffprobe, "-v", "error", *select, "-show_entries", entries, "-of", "csv=p=0", str(video)],
                          capture_output=True, text=True, timeout=60)
    value = proc.stdout.strip().splitlines()[0] if proc.stdout.strip() else ""
    if proc.returncode != 0 or not value:
        raise AssembleError(f"ffprobe could not read {video.name}: {proc.stderr.strip()[-300:]}")
    return value


def duration_s(video: Path) -> float:
    """The container's duration, from ffprobe."""
    return float(_probe(video, "format=duration", stream=False))


def frame_rate(video: Path) -> str:
    """The first video stream's frame rate, as ffprobe gives it (e.g. "15/1")."""
    rate = _probe(video, "stream=r_frame_rate", stream=True)
    try:
        if Fraction(rate) <= 0:
            raise ValueError(rate)
    except (ValueError, ZeroDivisionError) as exc:
        raise AssembleError(f"{video.name} has no usable frame rate ({rate!r})") from exc
    return rate
