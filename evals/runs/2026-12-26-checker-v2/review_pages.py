"""Build the review evidence for PLAN.md: one page per render, one row per v2 finding.

Each row shows the frames at the finding's first and last time, with its region outlined in red,
and a zoomed crop of that region when the finding has one: the boxes the keyframe recorded, or the
"around x=.., y=.." point of a crossing. A jump shows the frames before and after the move.

    python evals/runs/2026-12-26-checker-v2/review_pages.py [--only <prompt>/<version> ...]

Writes review/<prompt>__<version>.jpg under the renders' directory (--dir, default: this one).
"""

import argparse
import re
import sys
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1]))
from collect import findings, renders  # noqa: E402

FPS = 15
THUMB = (427, 240)
ZOOM = 3
MAX_CROP = 720  # px, either side of a zoomed crop
AROUND = re.compile(r"around x=(-?\d+\.\d+), y=(-?\d+\.\d+)")


def to_px(x: float, y: float, bounds: list[float], size: tuple[int, int]) -> tuple[float, float]:
    x0, y0, x1, y1 = bounds
    return (x - x0) / (x1 - x0) * size[0], (y1 - y) / (y1 - y0) * size[1]


def region(d: dict, report: dict) -> tuple[list[float], list[float]] | None:
    """The scene-unit box the finding is about, and the frame bounds it was measured in."""
    kf = min(report["keyframes"], key=lambda k: abs(k["t"] - d.get("worst_t", d["first_t"])))
    m = AROUND.search(d["detail"])
    if m:
        x, y = float(m.group(1)), float(m.group(2))
        return [x - 0.6, y - 0.35, x + 0.6, y + 0.35], kf["bounds"]
    if d.get("when", "after") == "after":
        boxes = [b["box"] for b in kf["boxes"] if b["desc"] in d["detail"]]
        if boxes:
            pad = 0.15
            return [min(b[0] for b in boxes) - pad, min(b[1] for b in boxes) - pad,
                    max(b[2] for b in boxes) + pad, max(b[3] for b in boxes) + pad], kf["bounds"]
    return None


def frames_at(video: Path, wanted: set[float]) -> dict[float, tuple[float, Image.Image]]:
    """For each wanted time, the decoded frame nearest to it, with its own time. Keeps only those."""
    import av

    best: dict[float, tuple[float, Image.Image]] = {}
    with av.open(str(video)) as container:
        stream = container.streams.video[0]
        for frame in container.decode(stream):
            t = float(frame.pts * stream.time_base)
            for w in wanted:
                if w not in best or abs(t - w) < abs(best[w][0] - w):
                    best[w] = (t, frame.to_image())
    return best


def times(d: dict) -> list[float]:
    """First, worst (where the detail's place is, when the report has it) and last."""
    t0, t1, tw = d["first_t"], d["last_t"], d.get("worst_t", d["first_t"])
    if d["kind"] == "jump":
        return [t0 - 1 / FPS, t0]
    if d.get("when", "after") == "after":  # a keyframe is the last frame of its play
        return sorted({t0 - 1 / FPS, tw - 1 / FPS, t1 - 1 / FPS})
    return sorted({t0, tw, t1})


def page(name: str, report: dict, base: Path, rows_dir: Path | None = None) -> Image.Image | None:
    fs = findings(report)
    if not fs:
        return None
    video = next((base / name / "render").glob("*/*.mp4"))
    frames = frames_at(video, {t for d in fs for t in times(d)})
    font = ImageFont.load_default(size=13)
    rows = []
    for i, d in enumerate(fs, 1):
        where = region(d, report)
        tiles = []
        for t in times(d):
            ft, img = frames[t]
            thumb = img.copy()
            draw = ImageDraw.Draw(thumb)
            crop = None
            if where:
                box, bounds = where
                (px0, py0), (px1, py1) = to_px(box[0], box[3], bounds, img.size), to_px(box[2], box[1], bounds, img.size)
                cx0, cy0 = max(0, round(px0)), max(0, round(py0))
                cx1, cy1 = min(img.width, round(px1)), min(img.height, round(py1))
                if cx1 - cx0 >= 4 and cy1 - cy0 >= 4:
                    crop = img.crop((cx0, cy0, cx1, cy1))
                    zoom = min(ZOOM, MAX_CROP / crop.width, MAX_CROP / crop.height)
                    crop = crop.resize((round(crop.width * zoom), round(crop.height * zoom)), Image.LANCZOS)
                draw.rectangle((px0, py0, px1, py1), outline=(255, 40, 40), width=2)
            tiles.append((f"t={ft:.2f}", thumb.resize(THUMB, Image.LANCZOS)))
            if crop is not None:
                tiles.append((f"t={ft:.2f} x{ZOOM}", crop))
        head = textwrap.wrap(f"{name}#{i} [{d['kind']}] ({d.get('when', 'after')}) {d['detail']}", 150)
        rows.append((head, tiles))

    width = max(sum(t.width + 6 for _, t in tiles) for _, tiles in rows) + 6
    height = sum(16 * len(head) + 18 + max(t.height for _, t in tiles) + 10 for head, tiles in rows) + 6
    sheet = Image.new("RGB", (max(width, 900), height), (30, 30, 30))
    draw = ImageDraw.Draw(sheet)
    y = 6
    for i, (head, tiles) in enumerate(rows, 1):
        top = y
        for line in head:
            draw.text((6, y), line, fill=(240, 240, 240), font=font)
            y += 16
        x = 6
        for label, tile in tiles:
            draw.text((x, y), label, fill=(180, 180, 180), font=font)
            sheet.paste(tile, (x, y + 16))
            x += tile.width + 6
        y += 18 + max(t.height for _, t in tiles) + 10
        if rows_dir is not None:
            right = min(sheet.width, 12 + sum(t.width + 6 for _, t in tiles))
            sheet.crop((0, top - 6, max(right, 900), y)).save(rows_dir / f"{name.replace('/', '__')}#{i}.png")
    return sheet


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", nargs="*", default=None)
    parser.add_argument("--rows", type=Path, default=None, help="also save each finding's row here")
    parser.add_argument("--dir", default=".", help="the renders' directory, relative to this file's")
    args = parser.parse_args()
    base = (HERE / args.dir).resolve()
    out = base / "review"
    out.mkdir(exist_ok=True)
    if args.rows:
        args.rows.mkdir(parents=True, exist_ok=True)
    for name, report, _, _ in renders(base):
        if args.only and name not in args.only:
            continue
        sheet = page(name, report, base, args.rows)
        if sheet is not None:
            path = out / f"{name.replace('/', '__')}.jpg"
            sheet.save(path, quality=90)  # JPEG keeps the committed evidence small; thin lines survive at 90
            print(path.relative_to(HERE), sheet.size)


if __name__ == "__main__":
    main()
