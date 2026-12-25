"""Compare versions of a video with a reference, side by side, wherever any of them differs.

Each row of the output is one sampled time: the reference, then each version, in the order given.
A version tile that differs from the reference at that time is outlined in orange. Rows where
every version matches the reference are left out: their frames carry the reference's defects,
already graded. Pages hold `rows` rows each.

The versions are aligned with the reference by time, so a version that changes the timing differs
from that point on, and every later row is kept.

Differs: more than `min_pixels` pixels whose largest channel difference exceeds `threshold`.
Renders of one scene are not bit-identical: two renders differ in 0.5-1% of pixels in busy
mid-transform frames, with a 99th percentile of at most 15/255. The defaults sit well above that.

Usage:
  python evals/compare_strip.py REFERENCE.mp4 X.mp4 Y.mp4 --labels X Y --out DIR [--fps 1]
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

try:
    from film_strip import sample_frames
except ImportError:  # imported as evals.compare_strip
    from evals.film_strip import sample_frames

THRESHOLD = 48       # out of 255: above the render noise's 99th percentile (15) by a wide margin
MIN_PIXELS = 40      # measured on 480p renders: noise reaches 5 such pixels, a moved label 1500+,
                     # an element starting to fade in ~60


def differs(a, b, threshold: int = THRESHOLD, min_pixels: int = MIN_PIXELS) -> bool:
    """Whether two equal-sized RGB frames differ by more than render noise."""
    a, b = np.asarray(a, dtype=np.int16), np.asarray(b, dtype=np.int16)
    return int((np.abs(a - b).max(axis=2) > threshold).sum()) > min_pixels


def compare(reference: Path, versions: dict[str, Path], out_dir: Path, fps: float = 1.0,
            width: int = 400, rows: int = 8) -> dict:
    """Write the pages and `segments.json` to `out_dir`, and return the segments.

    Returns {"times": [...], "differs": {label: [bool per time]}, "segments": {label: [[t0, t1], ...]},
    "lengths": {"reference": s, label: s}, "pages": [names]}.
    """
    from PIL import Image, ImageDraw, ImageFont

    ref = sample_frames(reference, fps)
    vers = {label: sample_frames(path, fps) for label, path in versions.items()}
    times = [t for t, _ in ref]
    n = max([len(ref)] + [len(v) for v in vers.values()])

    def at(frames, i):
        return frames[i][1] if i < len(frames) else None

    flags: dict[str, list[bool]] = {}
    for label, frames in vers.items():
        flags[label] = []
        for i in range(n):
            a, b = at(ref, i), at(frames, i)
            flags[label].append(a is None or b is None or a.size != b.size or differs(a, b))

    keep = [i for i in range(n) if any(flags[label][i] for label in vers)]
    tile_h = round(ref[0][1].height * width / ref[0][1].width)
    gap, head = 4, 16
    cols = 1 + len(vers)
    font = ImageFont.load_default(size=12)
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("page_*.png"):
        old.unlink()

    pages = []
    for p in range(0, len(keep), rows):
        chunk = keep[p:p + rows]
        page = Image.new("RGB", (cols * (width + gap) + gap, head + len(chunk) * (tile_h + head + gap) + gap), (30, 30, 30))
        draw = ImageDraw.Draw(page)
        for c, name in enumerate(["reference", *vers]):
            draw.text((gap + c * (width + gap) + 2, 2), name, fill=(230, 230, 230), font=font)
        for r, i in enumerate(chunk):
            y = head + r * (tile_h + head + gap)
            t = i / fps
            draw.text((gap + 2, y + 1), f"t = {t:.0f}s", fill=(230, 230, 230), font=font)
            for c, frames in enumerate([ref, *vers.values()]):
                x = gap + c * (width + gap)
                img = at(frames, i)
                if img is None:
                    draw.text((x + 4, y + head + 4), "(ended)", fill=(160, 160, 160), font=font)
                    continue
                page.paste(img.resize((width, tile_h)), (x, y + head))
                if c > 0 and flags[list(vers)[c - 1]][i]:
                    draw.rectangle([x - 2, y + head - 2, x + width + 1, y + head + tile_h + 1], outline=(255, 150, 0), width=2)
        name = f"page_{p // rows + 1:02d}.png"
        page.save(out_dir / name)
        pages.append(name)

    result = {
        "times": [i / fps for i in range(n)],
        "differs": flags,
        "segments": {label: _segments(f, fps) for label, f in flags.items()},
        "lengths": {"reference": times[-1], **{label: v[-1][0] for label, v in vers.items()}},
        "pages": pages,
    }
    (out_dir / "segments.json").write_text(json.dumps(result, indent=1) + "\n")
    return result


def _segments(flags: list[bool], fps: float) -> list[list[float]]:
    """Runs of True as [first time, last time]."""
    out: list[list[float]] = []
    for i, f in enumerate(flags):
        if f and out and out[-1][1] == (i - 1) / fps:
            out[-1][1] = i / fps
        elif f:
            out.append([i / fps, i / fps])
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("reference", type=Path)
    parser.add_argument("versions", type=Path, nargs="+")
    parser.add_argument("--labels", nargs="+", required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--fps", type=float, default=1.0)
    parser.add_argument("--width", type=int, default=400)
    parser.add_argument("--rows", type=int, default=8)
    args = parser.parse_args(argv)
    if len(args.labels) != len(args.versions):
        parser.error("give one label per version")
    result = compare(args.reference, dict(zip(args.labels, args.versions)), args.out, args.fps, args.width, args.rows)
    for label, segs in result["segments"].items():
        spans = ", ".join(f"{a:.0f}-{b:.0f}s" if a != b else f"{a:.0f}s" for a, b in segs) or "none"
        print(f"{label}: differs at {spans}  (length {result['lengths'][label]:.1f}s, reference {result['lengths']['reference']:.1f}s)")
    print(f"{args.out}: {len(result['pages'])} pages")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
