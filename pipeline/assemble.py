"""Cut the scenes together, in order, into one video."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path


class AssembleError(RuntimeError):
    pass


def assemble(videos: list[Path], out: Path, *, timeout_s: float = 600.0) -> Path:
    """Concatenate VIDEOS into OUT. Stream copy when the inputs match (render_check renders every
    scene at the same size, frame rate and codec), re-encoding only if that fails."""
    if not videos:
        raise AssembleError("no videos to assemble")
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        raise AssembleError("ffmpeg is not on PATH")
    out.parent.mkdir(parents=True, exist_ok=True)
    if len(videos) == 1:
        shutil.copyfile(videos[0], out)
        return out
    with tempfile.TemporaryDirectory() as tmp:
        listing = Path(tmp) / "inputs.txt"
        # the concat demuxer's quoting: single quotes, with ' written as '\''
        listing.write_text("".join("file '" + str(v.resolve()).replace("'", "'\\''") + "'\n" for v in videos))
        base = [ffmpeg, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(listing)]
        attempts = [base + ["-c", "copy", "-movflags", "+faststart", str(out)],
                    base + ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart", str(out)]]
        errors = []
        for cmd in attempts:
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout_s)
            if proc.returncode == 0 and out.exists() and out.stat().st_size > 0:
                return out
            errors.append(proc.stderr.strip()[-500:])
    raise AssembleError("ffmpeg could not join the scenes: " + " | ".join(errors))


def duration_s(video: Path) -> float:
    """The container's duration, from ffprobe."""
    ffprobe = shutil.which("ffprobe")
    if ffprobe is None:
        raise AssembleError("ffprobe is not on PATH")
    proc = subprocess.run([ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)],
                          capture_output=True, text=True, timeout=60)
    return float(proc.stdout.strip())
