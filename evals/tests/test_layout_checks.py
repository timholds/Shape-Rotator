"""Unit tests for evals/layout_checks.py (pure geometry, no rendering)."""

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import layout_checks as lc  # noqa: E402


def line_points(a, b):
    """ManimCE-style control points for a straight segment: anchors with handles at thirds."""
    a, b = np.array(a, float), np.array(b, float)
    return np.array([a, a + (b - a) / 3, a + 2 * (b - a) / 3, b])


def circle_points(r=1.0, k=8):
    """Cubic approximation of a circle, k curves, as ManimCE builds it."""
    out = []
    h = 4 / 3 * np.tan(np.pi / (2 * k))
    for i in range(k):
        t0, t1 = 2 * np.pi * i / k, 2 * np.pi * (i + 1) / k
        p0, p3 = r * np.array([np.cos(t0), np.sin(t0)]), r * np.array([np.cos(t1), np.sin(t1)])
        p1 = p0 + h * r * np.array([-np.sin(t0), np.cos(t0)])
        p2 = p3 - h * r * np.array([-np.sin(t1), np.cos(t1)])
        out += [p0, p1, p2, p3]
    return np.array(out)


def test_bezier_segments_follow_the_curve_and_keep_subpaths_apart():
    segs = lc.bezier_segments(circle_points(2.0))
    assert segs.shape == (8 * lc.BEZIER_STEPS, 2, 2)
    radii = np.hypot(*segs.reshape(-1, 2).T)
    assert np.allclose(radii, 2.0, atol=2e-3)
    # two separate dashes: no segment bridges the gap between them
    dashes = np.concatenate([line_points((0, 0), (1, 0)), line_points((2, 0), (3, 0))])
    segs = lc.bezier_segments(dashes)
    assert not np.any((segs[:, 0, 0] < 1.5) & (segs[:, 1, 0] > 1.5))


@pytest.mark.parametrize("seg,box,expected", [
    (((-1, 0.5), (2, 0.5)), (0, 0, 1, 1), 1.0),        # straight through
    (((0.5, 0.5), (0.6, 0.5)), (0, 0, 1, 1), 0.1),     # wholly inside
    (((-1, 2), (2, 2)), (0, 0, 1, 1), 0.0),            # passes above
    (((-1, -1), (2, 2)), (0, 0, 1, 1), np.sqrt(2)),    # diagonal through both corners
    (((0.5, -1), (0.5, 0.2)), (0, 0, 1, 1), 0.2),      # vertical, ends inside
    (((2, 0.5), (2, 0.5)), (0, 0, 1, 1), 0.0),         # a point
])
def test_clipped_length(seg, box, expected):
    got = lc.clipped_lengths(np.array([seg], float), np.array([box], float))
    assert got.shape == (1, 1)
    assert got[0, 0] == pytest.approx(expected, abs=1e-9)


def test_clipped_lengths_broadcast_over_segments_and_boxes():
    segs = np.array([((-1, 0.5), (2, 0.5)), ((0.5, -1), (0.5, 2))], float)
    boxes = np.array([(0, 0, 1, 1), (5, 5, 6, 6)], float)
    assert np.allclose(lc.clipped_lengths(segs, boxes), [[1, 0], [1, 0]])


def test_is_straight():
    assert lc.is_straight(line_points((-3, -1), (4, 2)))
    assert not lc.is_straight(circle_points())
    assert lc.is_straight(np.zeros((4, 3)))  # degenerate: a point


def test_hull_coverage_of_a_frame_sized_grid_before_and_after_a_shear():
    bounds = (-7.1, -4.0, 7.1, 4.0)
    corners = np.array([(-7.1, -4.0), (7.1, -4.0), (7.1, 4.0), (-7.1, 4.0)])
    assert lc.uncovered_fraction(lc.convex_hull(corners), bounds) == 0.0
    sheared = corners @ np.array([[1.0, 0.0], [0.5, 1.0]])  # x' = x + 0.5 y
    # two corner triangles of ~3.4 units^2 each in the 14.0 x 7.8 inset frame
    assert lc.uncovered_fraction(lc.convex_hull(sheared), bounds) == pytest.approx(0.063, abs=0.01)
    big = corners * 3 @ np.array([[1.0, 0.0], [0.5, 1.0]])
    assert lc.uncovered_fraction(lc.convex_hull(big), bounds) == 0.0


def test_convex_hull_is_counter_clockwise_and_drops_interior_points():
    pts = np.array([(0, 0), (2, 0), (2, 2), (0, 2), (1, 1), (0.5, 1.5)])
    hull = lc.convex_hull(pts)
    assert len(hull) == 4
    area = 0.5 * sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(hull, np.roll(hull, -1, axis=0)))
    assert area == pytest.approx(4.0)


@pytest.mark.parametrize("a,b,gap,shared", [
    ((0, 0, 2, 1), (0, 1.0, 2, 2), 0.0, 2.0),     # flush, one on top of the other
    ((0, 0, 2, 1), (1, 1.2, 3, 2), 0.2, 1.0),     # apart vertically, facing for 1 unit
    ((0, 0, 1, 1), (2, 2, 3, 3), 1.0, 0.0),       # corner to corner: not facing
    ((0, 0, 2, 1), (0.5, 0.9, 2.5, 2), -0.1, 1.5),  # slight overlap
])
def test_box_gap(a, b, gap, shared):
    assert lc.box_gap(a, b) == pytest.approx((gap, shared))
    assert lc.box_gap(b, a) == pytest.approx((gap, shared))


@pytest.mark.parametrize("a,b,span", [
    ((0, 0, 2, 1), (0, 1.2, 3, 2), 2.0),          # one above the other: the narrower width
    ((0, 0, 1.6, 0.28), (1.4, 0.02, 4.6, 0.3), 0.28),  # side by side, overlapping in x: the lower height
    ((0, 0, 1, 0.3), (1.02, 0, 2, 0.2), 0.2),     # side by side, apart: the lower height
    ((0, 0, 1, 1), (2, 2, 3, 3), 0.0),            # corner to corner
    ((0, 0, 2, 1), (0.5, 0.9, 2.5, 2), 2.0),      # overlapping more in x than in y: they face along y
])
def test_facing_span(a, b, span):
    assert lc.facing_span(a, b) == pytest.approx(span)
    assert lc.facing_span(b, a) == pytest.approx(span)


def test_boxes_overlap_counts_a_flat_line_box():
    horizontal_line = (-3, 0.5, 3, 0.5)  # zero height
    assert lc.boxes_overlap(horizontal_line, (0, 0, 1, 1))
    assert not lc.boxes_overlap(horizontal_line, (0, 1, 1, 2))


def test_overflow_names_the_edge():
    over = lc.overflow((-1, -4.8, 1, -3), (-7.1, -4, 7.1, 4))
    assert over["bottom"] == pytest.approx(0.8) and max(over["left"], over["right"], over["top"]) < 0


def test_clipped_midpoint_is_the_middle_of_the_part_inside():
    seg = np.array([[[-8.0, 0.0], [8.0, 0.0]]])  # one long piece, as a Line's sampled cubic can be
    mid = lc.clipped_midpoints(seg, np.array([[-2.8, -0.2, -2.4, 0.2]]))
    assert mid.shape == (1, 1, 2) and np.allclose(mid[0, 0], [-2.6, 0.0])
