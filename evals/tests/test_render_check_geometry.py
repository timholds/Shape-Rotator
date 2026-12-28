"""End-to-end tests for render_check's geometry checks: stroke_text, shape_offframe, text_gap,
plane_gap and jump. Renders the scenes in fixtures/geometry_cases.py once (well under a minute).

Run from the repo root:  python -m pytest evals/tests -q
"""

import re
from pathlib import Path

import pytest

from test_render_check import HERE, run_tool

FIXTURE = HERE / "fixtures" / "geometry_cases.py"
GEOMETRY_KINDS = ("stroke_text", "shape_offframe", "text_gap", "plane_gap", "jump")


@pytest.fixture(scope="module")
def geometry(tmp_path_factory):
    out = tmp_path_factory.mktemp("geometry")
    code, stdout, reports = run_tool(FIXTURE, out)
    assert code == 0, stdout
    for r in reports.values():
        assert r["checker_errors"] == [], r["checker_errors"]
    return stdout, reports


def counts(reports, scene):
    c = reports[scene]["counts"]
    return {k: c[k] for k in GEOMETRY_KINDS + ("text_offframe", "text_overlap") if c[k]}


def only(reports, scene, kind):
    found = [d for d in reports[scene]["defects"] if d["kind"] == kind]
    assert len(found) == 1, found
    return found[0]


def line_of(text: str) -> int:
    return next(i for i, s in enumerate(Path(FIXTURE).read_text().splitlines(), 1) if text in s)


@pytest.mark.parametrize("scene,expected", [
    ("PlaneOverCaption", {"stroke_text": 1}),
    ("PlaneUnderCaption", {}),
    ("CircleThroughLabel", {"stroke_text": 1}),
    ("CircleBesideLabel", {}),
    ("CaptionHidesAxis", {"stroke_text": 1}),
    ("ShapeOffFrame", {"shape_offframe": 1}),
    ("OffFrameMidPlay", {"shape_offframe": 1}),
    ("ArcExcursion", {"shape_offframe": 1, "text_offframe": 1}),
    ("BallThroughLabel", {}),
    ("TeleportOnUpdater", {"jump": 1}),
    ("SmoothMoves", {}),
    ("MovedBetweenPlays", {"jump": 1}),
    ("FlushText", {"text_gap": 1}),
    ("SideBySideLabels", {"text_gap": 1}),
    ("FormulaInParts", {}),
    ("PlaneSheared", {"plane_gap": 1}),
    ("PlaneShearedBig", {}),
    ("BackedStack", {}),
    ("LongLineThroughLabel", {"stroke_text": 1}),
    ("UThroughLabel", {"stroke_text": 1}),
])
def test_each_planted_defect_is_found_and_nothing_else(geometry, scene, expected):
    assert counts(geometry[1], scene) == expected


def test_a_grid_drawn_after_a_caption_is_drawn_over_it(geometry):
    d = only(geometry[1], "PlaneOverCaption", "stroke_text")
    assert d["detail"].startswith("NumberPlane (made at construct:")
    assert "is drawn over Tex('A title with a backing')" in d["detail"] and "later in the draw order" in d["detail"]


def test_a_line_through_a_bare_label_names_both_and_where_they_were_made(geometry):
    d = only(geometry[1], "CircleThroughLabel", "stroke_text")
    assert f"Circle (made at construct:{line_of('circle = Circle(radius=2)')})" in d["detail"]
    assert f"MathTex('r') (made at construct:{line_of('on_edge = MathTex')})" in d["detail"]
    assert "runs through" in d["detail"] and "no background box" in d["detail"]


def test_content_hidden_under_a_background_box(geometry):
    d = only(geometry[1], "CaptionHidesAxis", "stroke_text")
    assert d["detail"].startswith("the background box of Tex('a caption over the axis')")
    assert "hides" in d["detail"] and "of Axes (made at construct:" in d["detail"]


def test_shape_past_the_frame_names_the_edge(geometry):
    d = only(geometry[1], "ShapeOffFrame", "shape_offframe")
    assert "Circle (made at construct:" in d["detail"] and "past the bottom edge by 0.6" in d["detail"]


def test_an_updater_driven_exit_is_caught_between_keyframes_and_animated_text_is_not(geometry):
    stdout, reports = geometry
    d = only(reports, "OffFrameMidPlay", "shape_offframe")
    assert d["when"] == "during" and d["n_samples"] >= 1 and "n_keyframes" not in d
    assert "Dot (made at construct:" in d["detail"]
    assert reports["OffFrameMidPlay"]["n_samples"] >= 5
    assert f"during the play at construct:{line_of('tracker.animate.set_value(np.pi)')}" in stdout
    # charged to the keyframe of the play it happened in, so flagged_share sees it
    assert any("shape_offframe" in kf["findings"] for kf in reports["OffFrameMidPlay"]["keyframes"])


def test_an_animated_arc_out_of_the_frame_and_back(geometry):
    reports = geometry[1]
    shape = only(reports, "ArcExcursion", "shape_offframe")
    text = only(reports, "ArcExcursion", "text_offframe")
    for d in (shape, text):
        assert d["when"] == "during" and "inside the frame when this play starts and when it ends" in d["detail"]
    assert "Dot (made at construct:" in shape["detail"] and "is entirely outside the frame" in shape["detail"]
    # the worst sample is kept: near the peak the label's top is about 1.8 above the frame
    assert text["detail"].startswith("MathTex('q') extends past the top edge by 1.")
    assert float(text["detail"].split("past the top edge by ")[1].split()[0]) >= 1.5


def test_jump_on_the_first_frame_of_a_play(geometry):
    d = only(geometry[1], "TeleportOnUpdater", "jump")
    assert d["when"] == "during" and d["first_at"] == f"construct:{line_of('self.play(tracker.animate.set_value(1))')}"
    assert "updater" in d["detail"] and "Dot (made at construct:" in d["detail"] and "by 6.00 units" in d["detail"]


def test_jump_between_plays(geometry):
    d = only(geometry[1], "MovedBetweenPlays", "jump")
    assert d["when"] == "before" and "Square (made at construct:" in d["detail"] and "by 4.00 units" in d["detail"]


def test_flush_text_reads_as_one_block(geometry):
    d = only(geometry[1], "FlushText", "text_gap")
    assert "Text('lower line') and Text('upper line') touch" in d["detail"]


def test_small_labels_side_by_side_read_as_one(geometry):
    d = only(geometry[1], "SideBySideLabels", "text_gap")
    # the boxes overlap by 0.20 and share a 0.28 edge: the glyphs' boxes, a little tighter
    assert re.search(r"Text\('plain GD'\) and Text\('tuned momentum'\) overlap by 0\.(1[5-9]|2[0-2]) along 0\.2", d["detail"])


def test_plane_gap_reports_the_worst_moment(geometry):
    d = only(geometry[1], "PlaneSheared", "plane_gap")
    assert d["detail"].startswith("NumberPlane (made at construct:")
    assert d["n_keyframes"] == 1 and d.get("n_samples", 0) >= 1  # seen mid-shear and after it
    share = int(d["detail"].split("leaves ")[1].split("%")[0])
    assert 5 <= share <= 10  # about 7% for this shear (see test_layout_checks)


def test_the_detail_says_when_it_was_measured(geometry):
    stdout, reports = geometry
    d = only(reports, "ArcExcursion", "text_offframe")
    assert d["first_t"] < d["worst_t"] <= d["last_t"]  # it first leaves on the way up; the worst is at the peak
    assert f"(as at t={d['worst_t']}s)" in stdout
    plain = only(reports, "ShapeOffFrame", "shape_offframe")
    assert plain["worst_t"] == plain["first_t"]


def test_a_long_line_runs_through_a_bare_label_but_may_pass_under_a_backing(geometry):
    d = only(geometry[1], "LongLineThroughLabel", "stroke_text")
    assert d["detail"].startswith("Line (made at construct:") and "runs through MathTex('L')" in d["detail"]
    assert "around x=-2.6, y=0.0" in d["detail"]  # at the label, though the line is sampled in 2-unit pieces


def test_a_crossing_is_located_where_it_is_not_between_two(geometry):
    d = only(geometry[1], "UThroughLabel", "stroke_text")
    x = float(d["detail"].split("around x=")[1].split(",")[0])
    assert abs(abs(x) - 3) < 0.15, d["detail"]  # an arm of the u, not the centroid at x = 0
