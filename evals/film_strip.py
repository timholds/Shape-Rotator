"""Tile a video's frames at a fixed rate into one timestamped image.

render_check's contact sheet shows the state at the end of each play. This shows what happens
*during* plays (an object leaving the frame mid-move, a label that jumps), which is where the
contact sheet is blind. It is what a grader, or a vision critic, reads alongside the contact sheet.

Usage:
  python evals/film_strip.py VIDEO --out STRIP.png [--fps 1] [--width 192] [--columns 10]
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from PIL import Image


def sample_frames(video: Path, fps: float = 1.0) -> list[tuple[float, Image.Image]]:
    """The first frame at or after each multiple of 1/fps seconds, with its time, full size."""
    import av

    frames = []
    with av.open(str(video)) as container:
        stream = container.streams.video[0]
        next_t = 0.0
        for frame in container.decode(stream):
            t = float(frame.pts * stream.time_base)
            if t + 1e-6 < next_t:
                continue
            frames.append((t, frame.to_image()))
            next_t += 1.0 / fps
    if not frames:
        raise ValueError(f"no frames decoded from {video}")
    return frames


def film_strip(video: Path, out: Path, fps: float = 1.0, width: int = 192, columns: int = 10) -> int:
    """Write the strip to `out` and return the number of frames in it."""
    from PIL import Image, ImageDraw, ImageFont

    thumbs = [(t, img.resize((width, round(img.height * width / img.width)))) for t, img in sample_frames(video, fps)]

    tw, th = thumbs[0][1].size
    label_h, gap = 14, 3
    rows = -(-len(thumbs) // columns)
    sheet = Image.new("RGB", (columns * (tw + gap) + gap, rows * (th + label_h + gap) + gap), (40, 40, 40))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(size=11)
    for i, (t, img) in enumerate(thumbs):
        x = gap + (i % columns) * (tw + gap)
        y = gap + (i // columns) * (th + label_h + gap)
        sheet.paste(img, (x, y))
        draw.text((x + 2, y + th + 1), f"{t:.0f}s", fill=(220, 220, 220), font=font)
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    return len(thumbs)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("video", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--fps", type=float, default=1.0)
    parser.add_argument("--width", type=int, default=192)
    parser.add_argument("--columns", type=int, default=10)
    args = parser.parse_args(argv)
    n = film_strip(args.video, args.out, args.fps, args.width, args.columns)
    print(f"{args.out}: {n} frames")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
