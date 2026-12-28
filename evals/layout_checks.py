"""Geometry behind render_check's v2 checks: plain numpy, no manim, so it is testable without a render.

Everything is in scene units (the default frame is 14.2 x 8, about 60 px per unit at 480p).
A box is (x0, y0, x1, y1). A segment array has shape (n, 2, 2): segment i runs from [i, 0] to [i, 1].
"""

from __future__ import annotations

import numpy as np

BEZIER_STEPS = 8


def bezier_segments(points, steps: int = BEZIER_STEPS) -> np.ndarray:
    """Line segments approximating a VMobject's cubic Bezier curves.

    `points` is ManimCE's (4k, d) array of control points, four per curve. Each curve is sampled on
    its own, so the jump between two subpaths (a glyph's holes, a dashed line's dashes) never
    becomes a segment.
    """
    pts = np.asarray(points, dtype=float)
    n = len(pts) // 4 * 4
    if n == 0:
        return np.zeros((0, 2, 2))
    ctrl = pts[:n, :2].reshape(-1, 4, 2)
    t = np.linspace(0.0, 1.0, steps + 1)
    basis = np.stack([(1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t ** 2, t ** 3], axis=1)
    curve = np.einsum("sj,kjd->ksd", basis, ctrl)  # (k, steps + 1, 2)
    return np.stack([curve[:, :-1], curve[:, 1:]], axis=2).reshape(-1, 2, 2)


def clipped_lengths(segs: np.ndarray, boxes: np.ndarray) -> np.ndarray:
    """Length of each segment's part inside each box, (n_segs, n_boxes), by Liang-Barsky clipping."""
    _, d, t0, t1 = _clip(segs, boxes)
    return np.clip(t1 - t0, 0.0, None) * np.hypot(d[..., 0], d[..., 1])


def clipped_midpoints(segs: np.ndarray, boxes: np.ndarray) -> np.ndarray:
    """Midpoint of each segment's part inside each box, (n_segs, n_boxes, 2); meaningless where that part is empty."""
    segs, d, t0, t1 = _clip(segs, boxes)
    return segs[:, None, 0, :] + ((t0 + t1) / 2)[..., None] * d


def _clip(segs, boxes):
    """Segments, their directions (n, 1, 2), and the parameters (n, m) where each enters and leaves each box."""
    segs = np.asarray(segs, dtype=float).reshape(-1, 2, 2)
    boxes = np.asarray(boxes, dtype=float).reshape(-1, 4)
    p0 = segs[:, None, 0, :]                      # (n, 1, 2)
    d = (segs[:, 1, :] - segs[:, 0, :])[:, None]  # (n, 1, 2)
    lo, hi = boxes[None, :, :2], boxes[None, :, 2:]  # (1, m, 2)
    t0 = np.zeros((len(segs), len(boxes)))
    t1 = np.ones_like(t0)
    for axis in (0, 1):
        # inside the slab lo <= p0 + t d <= hi, written as p t <= q for each side
        for p, q in ((-d[..., axis], p0[..., axis] - lo[..., axis]), (d[..., axis], hi[..., axis] - p0[..., axis])):
            p = np.broadcast_to(p, t0.shape)
            parallel = np.abs(p) < 1e-12
            with np.errstate(divide="ignore", invalid="ignore"):
                r = np.where(parallel, 0.0, q / np.where(parallel, 1.0, p))
            t0 = np.where(~parallel & (p < 0), np.maximum(t0, r), t0)
            t1 = np.where(~parallel & (p > 0), np.minimum(t1, r), t1)
            t1 = np.where(parallel & (np.broadcast_to(q, t0.shape) < 0), -1.0, t1)
    return segs, d, t0, t1


def points_box(points) -> tuple[float, float, float, float]:
    pts = np.asarray(points, dtype=float)[:, :2]
    (x0, y0), (x1, y1) = pts.min(axis=0), pts.max(axis=0)
    return float(x0), float(y0), float(x1), float(y1)


def boxes_overlap(a, b) -> bool:
    """Whether two boxes intersect or touch; a horizontal or vertical line's box has zero height or width."""
    return a[0] <= b[2] and b[0] <= a[2] and a[1] <= b[3] and b[1] <= a[3]


def is_straight(points, tol: float = 0.01) -> bool:
    """Whether every point lies within `tol` of the line through the two points farthest apart."""
    pts = np.asarray(points, dtype=float)[:, :2]
    if len(pts) < 2:
        return True
    a = pts[0]
    b = pts[np.argmax(np.hypot(*(pts - a).T))]
    d = b - a
    length = float(np.hypot(*d))
    if length < 1e-9:
        return True
    dist = np.abs(d[0] * (pts[:, 1] - a[1]) - d[1] * (pts[:, 0] - a[0])) / length
    return bool(dist.max() <= tol)


def overflow(box, bounds) -> dict[str, float]:
    """How far the box extends past each edge of the frame (positive = past it)."""
    fx0, fy0, fx1, fy1 = bounds
    x0, y0, x1, y1 = box
    return {"left": fx0 - x0, "bottom": fy0 - y0, "right": x1 - fx1, "top": y1 - fy1}


def convex_hull(points) -> np.ndarray:
    """Counter-clockwise convex hull (Andrew's monotone chain), without repeating the first point."""
    pts = np.unique(np.round(np.asarray(points, dtype=float)[:, :2], 9), axis=0)
    if len(pts) < 3:
        return pts

    def half(seq):
        out = []
        for p in seq:
            while len(out) >= 2 and _cross(out[-2], out[-1], p) <= 0:
                out.pop()
            out.append(p)
        return out[:-1]

    return np.array(half(pts) + half(pts[::-1]))


def _cross(o, a, b) -> float:
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def uncovered_fraction(hull: np.ndarray, bounds, inset: float = 0.1, grid: tuple[int, int] = (64, 36)) -> float:
    """Share of the frame (inset slightly) that lies outside a convex polygon."""
    fx0, fy0, fx1, fy1 = bounds
    xs = np.linspace(fx0 + inset, fx1 - inset, grid[0])
    ys = np.linspace(fy0 + inset, fy1 - inset, grid[1])
    px, py = (a.ravel() for a in np.meshgrid(xs, ys))
    if len(hull) < 3:
        return 1.0
    inside = np.ones(px.shape, dtype=bool)
    for a, b in zip(hull, np.roll(hull, -1, axis=0)):
        inside &= (b[0] - a[0]) * (py - a[1]) - (b[1] - a[1]) * (px - a[0]) >= -1e-9
    return float(1.0 - inside.mean())


def box_gap(a, b) -> tuple[float, float]:
    """(gap, shared) between two boxes that face each other along one axis.

    gap is the distance between the facing edges (negative if the boxes overlap), shared the length
    over which they face. Boxes that only meet at a corner, or not at all along either axis, have
    shared = 0.
    """
    dx = max(a[0], b[0]) - min(a[2], b[2])  # > 0: apart along x
    dy = max(a[1], b[1]) - min(a[3], b[3])
    if dx >= 0 and dy >= 0:
        return max(dx, dy), 0.0
    if dx >= 0:
        return dx, -dy
    if dy >= 0:
        return dy, -dx
    return max(dx, dy), -min(dx, dy)


def facing_span(a, b) -> float:
    """The shorter of the two edges that face each other in box_gap: the boxes' heights when they sit
    side by side along x, their widths when one is above the other. 0 when they meet only at a corner,
    or not at all along either axis."""
    dx = max(a[0], b[0]) - min(a[2], b[2])
    dy = max(a[1], b[1]) - min(a[3], b[3])
    if dx >= 0 and dy >= 0:
        return 0.0
    if dy < 0 and (dx >= 0 or dx >= dy):  # box_gap measures the gap along x
        return min(a[3] - a[1], b[3] - b[1])
    return min(a[2] - a[0], b[2] - b[0])
