"""EVAL TOOLING: the images PLAN.md's grading is done from, for one finished job.

  python evals/runs/2026-12-26-e2e-pipeline/grading/sheets.py JOB_DIR OUT_DIR

Writes, as JPEG:
  keys_PartK_NN.jpg   the final render's keyframes (the frame after each play), 16 to a sheet at
                      half size, each labelled with its scene, number and time
  strip_NN.jpg        the assembled video at 1 fps (t = 0.5, 1.5, ...), 30 to a sheet at 3/8 size
  ends.txt            for each scene, the mean brightness of its last frame (0 = black)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import av
import numpy as np
from PIL import Image, ImageDraw


def sheet(tiles: list[tuple[Image.Image, str]], cols: int, size: tuple[int, int]) -> Image.Image:
    rows = (len(tiles) + cols - 1) // cols
    out = Image.new("RGB", (cols * size[0], rows * (size[1] + 16)), "white")
    draw = ImageDraw.Draw(out)
    for i, (img, label) in enumerate(tiles):
        x, y = (i % cols) * size[0], (i // cols) * (size[1] + 16)
        out.paste(img.convert("RGB").resize(size), (x, y + 16))
        draw.text((x + 3, y + 2), label, fill="black")
    return out


def frames(video: Path, times: list[float]) -> list[Image.Image]:
    out = []
    with av.open(str(video)) as c:
        stream = c.streams.video[0]
        want = iter(times)
        t = next(want, None)
        for f in c.decode(stream):
            while t is not None and f.time >= t:
                out.append(f.to_image())
                t = next(want, None)
            if t is None:
                break
    return out


def main(job: Path, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    result = json.loads((job / "result.json").read_text())
    ends = []
    for s in result["scenes"]:
        final = next(r for r in s["renders"] if r["index"] == s["final_render"])
        rdir = Path(final["dir"]) / "render" / s["name"]
        report = json.loads((rdir / "report.json").read_text())
        tiles = [(Image.open(rdir / k["file"]), f"{s['name']} #{n} t={k['t']:.1f}")
                 for n, k in enumerate(report["keyframes"], 1)]
        for i in range(0, len(tiles), 16):
            sheet(tiles[i:i + 16], 4, (427, 240)).save(out / f"keys_{s['name']}_{i // 16 + 1:02d}.jpg", quality=85)
        with av.open(str(rdir / report["video"])) as c:
            last = None
            for frame in c.decode(c.streams.video[0]):
                last = frame
        ends.append(f"{s['name']}: last frame mean brightness {np.asarray(last.to_image()).mean():.1f}"
                    if last is not None else f"{s['name']}: no frames")
    video = job / "video.mp4"
    with av.open(str(video)) as c:
        length = float(c.duration / av.time_base)
    times = [t + 0.5 for t in range(int(length))]
    strip = frames(video, times)
    tiles = [(img, f"t={t:.1f}") for img, t in zip(strip, times, strict=False)]
    for i in range(0, len(tiles), 30):
        sheet(tiles[i:i + 30], 6, (320, 180)).save(out / f"strip_{i // 30 + 1:02d}.jpg", quality=80)
    (out / "ends.txt").write_text("\n".join(ends) + "\n")
    print(f"{job.name}: {len(list(out.glob('keys_*')))} keyframe sheets, {len(list(out.glob('strip_*')))} strip sheets")
    print("\n".join(ends))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
