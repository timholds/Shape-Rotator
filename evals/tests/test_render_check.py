"""End-to-end tests for evals/render_check.py. These render real scenes (about a minute in total).

Run from the repo root:  python -m pytest evals/tests -q
"""

import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import pytest

HERE = Path(__file__).parent
TOOL = HERE.parent / "render_check.py"


def run_tool(scene_file: Path, out: Path, *extra: str) -> tuple[int, str, dict[str, dict]]:
    proc = subprocess.run([sys.executable, str(TOOL), str(scene_file), "--out", str(out), *extra],
                          capture_output=True, text=True, timeout=600)
    reports = {p.parent.name: json.loads(p.read_text()) for p in out.glob("*/report.json")}
    return proc.returncode, proc.stdout, reports


@pytest.fixture(scope="module")
def layout(tmp_path_factory):
    out = tmp_path_factory.mktemp("layout")
    code, stdout, reports = run_tool(HERE / "fixtures" / "layout_cases.py", out)
    assert code == 0, stdout
    return out, stdout, reports


def test_every_scene_renders_in_source_order(layout):
    _, _, reports = layout
    assert [r["scene"] for r in sorted(reports.values(), key=lambda r: r["order"])] == [
        "Clean", "Overlap", "OffFrame", "Tiny", "TinyTex", "TinyNumbers", "TinyBehindBackground", "TinyScripts",
        "TinyAfterTransform", "LoneNumbers", "Captions", "CaptionTimes", "ZoomedOut", "ThreeD", "ThreeDMovedCentre",
        "ThreeDCentreMovedLater"]
    for r in reports.values():
        assert r["checker_errors"] == [] and r["tex_unread"] == 0
    for r in reports.values():
        assert r["status"] == "ok" and r["video"] and r["n_keyframes"] >= 1


def test_clean_layout_has_no_findings(layout):
    out, _, reports = layout
    clean = reports["Clean"]
    assert clean["defects"] == [] and clean["warnings"] == []
    assert clean["max_visible_text"] > 10  # axis numbers, matrix entries, title, equation were all seen
    assert (out / "Clean" / "contact_sheet.png").exists()


@pytest.mark.parametrize("scene,kind", [("Overlap", "text_overlap"), ("OffFrame", "text_offframe"),
                                        ("Tiny", "tiny_text"), ("TinyTex", "tiny_text"),
                                        ("TinyNumbers", "tiny_text"), ("TinyBehindBackground", "tiny_text"),
                                        ("ThreeD", "text_offframe"),
                                        ("ThreeDMovedCentre", "text_offframe")])
def test_planted_defect_is_found(layout, scene, kind):
    counts = layout[2][scene]["counts"]
    assert counts[kind] == 1
    assert sum(counts[k] for k in ("text_offframe", "text_overlap", "tiny_text")) == 1


def test_tex_is_measured_as_text_draws_its_smallest_glyph(layout):
    # MathTex at 24 draws its x like Text at 16.3 and its superscript, at 7 pt of 10, like Text at 11.4
    (warning,) = layout[2]["TinyTex"]["warnings"]
    assert warning["detail"] == ("MathTex('x^2') has font size 24.0; its glyphs that TeX set at 7 pt of 10 (script "
                                 "size) draw like Text at 11.4 (< 14, for a sub- or superscript)")


def test_a_row_of_small_numbers_is_one_warning(layout):
    (warning,) = layout[2]["TinyNumbers"]["warnings"]
    assert warning["detail"].startswith("4 DecimalNumber mobjects have font size 20.0, which draw like Text at 13.6 "
                                        "(< 17, for a number on its own)")


def test_each_kind_of_small_tex_glyph_is_held_to_its_limit(layout):
    # not warned: e^{x} at 36 (a script at 17.1, of 14), the degree sign, the prime, and the \tfrac at 40 (19.0)
    details = sorted(w["detail"] for w in layout[2]["TinyScripts"]["warnings"])
    assert details == [
        "MathTex('\\\\tfrac{1}{2}x') has font size 36.0; its glyphs that TeX set at 7 pt of 10 (a fraction or root at "
        "script size, such as a \\tfrac) draw like Text at 17.1 (< 18)",
        "MathTex('a^{2} + b^{2}') has font size 28.0; its glyphs that TeX set at 7 pt of 10 (script size) draw like "
        "Text at 13.3 (< 14, for a sub- or superscript)",
        "MathTex('e^{z_i}') has font size 36.0; its glyphs that TeX set at 5 pt of 10 (below script size, such as a "
        "script on a script) draw like Text at 12.2 (< 18)",
        "Tex('{\\\\small small} print') has font size 28.0; its glyphs that TeX set at 9 pt of 10 (a smaller TeX size, "
        "such as \\small) draw like Text at 17.1 (< 18)"]


def test_a_transformed_formula_is_measured_as_the_glyphs_it_shows(layout):
    (warning,) = layout[2]["TinyAfterTransform"]["warnings"]
    assert warning["detail"].startswith("MathTex('x') has font size ")
    assert warning["detail"].endswith("its glyphs that TeX set at 7 pt of 10 (script size) draw like Text at 13.3 "
                                      "(< 14, for a sub- or superscript)")


def test_a_number_on_its_own_may_be_smaller(layout):
    # at 26, the numbers draw like Text at 17.7, which passes for a number (17) but not for the x (18)
    details = sorted(w["detail"] for w in layout[2]["LoneNumbers"]["warnings"])
    assert details == ["MathTex('x') has font size 26.0, which draws like Text at 17.7 (< 18)",
                       "Text('12') has font size 16.0 (< 17, for a number on its own)"]


def test_a_background_rectangle_does_not_make_text_bigger(layout):
    # ManimCE's font_size grows with the height, and the rectangle adds padding: measure the glyphs alone
    (warning,) = layout[2]["TinyBehindBackground"]["warnings"]
    assert warning["detail"] == "MathTex('v') has font size 24.0, which draws like Text at 16.3 (< 18)"


def test_tex_scale_is_what_manim_draws(tmp_path):
    # TEX_SCALE is a measured constant: re-measure it, so a ManimCE or TeX upgrade that changes it fails here
    scale = float(re.search(r"^TEX_SCALE = ([0-9.]+)", TOOL.read_text(), re.M).group(1))
    code = "from manim import MathTex, Text; print(MathTex('0').height / Text('0').height)"
    (tmp_path / "media").mkdir()  # ManimCE writes TeX to media/Tex, and makes only the last folder
    out = subprocess.run([sys.executable, "-c", code], cwd=tmp_path, capture_output=True, text=True, timeout=120)
    assert float(out.stdout.strip().splitlines()[-1]) == pytest.approx(scale, abs=0.02)


SAMPLE_S = 0.4  # a time in the text timeline is right to within a sample: a third of a second, and a frame at 15 fps


def timeline(report: dict) -> dict[str, list[list[float]]]:
    return {e["text"]: e["seen"] for e in report["text_timeline"]}


def test_the_text_timeline_says_when_each_text_was_on_screen(layout):
    # plays end at t = 1 (first in), 2 (wait), 3 (first out), 4 (second in), 5 (wait); each fade takes its whole play
    report = layout[2]["Captions"]
    seen = timeline(report)
    assert set(seen) == {"first caption", "second caption"}  # not the one below the frame
    ((first_in, first_out),), ((second_in, second_out),) = seen["first caption"], seen["second caption"]
    assert 0 < first_in <= SAMPLE_S and 3 - SAMPLE_S <= first_out < 3  # from the first sample that has it, mid-fade
    assert 3 < second_in <= 3 + SAMPLE_S and second_out == 5.0
    assert report["counts"]["text_offframe"] == 1


def test_the_text_timeline_dates_text_from_inside_a_play(layout):
    report = layout[2]["CaptionTimes"]
    seen = timeline(report)
    # faded in over the first half second of a 4 s play, and out over the first half second of the next
    ((t_in, t_out),) = seen["in as a long play starts"]
    assert 0 < t_in <= 0.5 and 4.0 <= t_out <= 4.5
    # in at 4 to 4.5 and out at 6 to 6.5, inside a play that ends at 8: on screen at the end of no play
    ((t_in, t_out),) = seen["in and out inside one play"]
    assert 4.0 < t_in <= 4.5 and 6.0 <= t_out <= 6.5
    # a still wait has no frames of its own: what is there at its end was there from its start
    assert seen["added before a still wait"] == [[8.0, 10.0]]
    assert report["checker_errors"] == [] and report["defects"] == []


def test_the_text_timeline_leaves_out_what_only_passes(layout):
    seen = timeline(layout[2]["CaptionTimes"])
    # a readout that changes with every frame of a 3 s play: only the value it ends on, not one per sample
    numbers = {text: runs for text, runs in seen.items() if text.replace(".", "").lstrip("-").isdigit()}
    assert numbers == {"3.00": [[13.0, 13.0]]}
    # TransformMatchingTex takes both formulas apart while it plays (13 to 15): their parts are not texts of their own
    assert seen["x = 1"] == [[8.0, 13.0]] and seen["x = 2"] == [[15.0, 15.0]]
    assert not {"x", "=", "1", "2"} & set(seen)


def test_frame_bounds_follow_a_moving_camera(layout):
    assert layout[2]["ZoomedOut"]["counts"]["text_offframe"] == 0


def test_frame_bounds_follow_a_moved_3d_frame_centre(layout):
    # the caption is inside the default frame but drawn 1.5 further left: clipped on screen
    finding = layout[2]["ThreeDMovedCentre"]["defects"][0]
    assert finding["kind"] == "text_offframe" and "past the left edge by" in finding["detail"]
    assert layout[2]["ThreeDMovedCentre"]["keyframes"][-1]["bounds"][0] == pytest.approx(-7.111 + 1.5, abs=1e-3)


def test_a_3d_frame_centre_moved_later_does_not_move_fixed_text(layout):
    # the transform is fixed at the first frame: the bounds stay put, so the caption is not reported off-frame
    report = layout[2]["ThreeDCentreMovedLater"]
    assert report["n_keyframes"] == 2 and report["counts"]["text_offframe"] == 0
    assert report["keyframes"][-1]["bounds"][0] == pytest.approx(-7.111, abs=1e-3)
    ((t_in, t_out),) = timeline(report)["still on screen"]  # in a ThreeDScene too, from a sample inside the fade
    assert 0 < t_in <= SAMPLE_S and t_out == 1.53


def test_small_change_in_a_sparse_frame_is_a_new_keyframe(layout):
    # after zooming out 2.5x the label covers ~0.5% of the frame; it must not be dropped as a repeat
    assert layout[2]["ZoomedOut"]["n_keyframes"] == 2


def test_findings_name_the_text_as_written(layout):
    assert "Text('first label')" in layout[2]["Overlap"]["defects"][0]["detail"]


def test_findings_point_to_the_play_and_the_edge(layout):
    # the report is what a model revises from: it must say where in the code, and which way to move
    src = (HERE / "fixtures" / "layout_cases.py").read_text().splitlines()
    line = next(i for i, s in enumerate(src, 1) if "falls off the right edge" in s)
    finding = layout[2]["OffFrame"]["defects"][0]
    assert finding["first_at"] == f"construct:{line}"
    assert "past the right edge by" in finding["detail"]
    assert f"after the play at construct:{line}" in layout[1]


def test_text_in_3d_space_is_reported_unchecked(layout):
    assert layout[2]["ThreeD"]["counts"]["unchecked_3d_text"] == 1


def test_render_error_is_reported_with_scene_traceback(tmp_path):
    code, stdout, reports = run_tool(HERE / "fixtures" / "broken.py", tmp_path)
    assert code == 1
    report = reports["Broken"]
    assert report["status"] == "error" and report["error"]["type"] == "NameError"
    assert report["error"]["traceback"].lstrip().startswith(f'File "{(HERE / "fixtures" / "broken.py").resolve()}"')
    assert report["n_keyframes"] == 1  # the frame rendered before the failure is kept
    assert "NameError" in stdout


def test_error_inside_a_play_does_not_hang_until_the_timeout(tmp_path):
    # manim's writer thread is left waiting when a play raises; the child must still exit promptly
    start = time.monotonic()
    code, _, reports = run_tool(HERE / "fixtures" / "broken_midplay.py", tmp_path, "--timeout", "120")
    assert time.monotonic() - start < 60
    assert code == 1
    assert reports["BrokenMidPlay"]["error"]["type"] == "ZeroDivisionError"
    assert json.loads((tmp_path / "run.json").read_text())["status"] == "error"


def test_concurrent_renders_can_share_the_tex_cache(tmp_path):
    # ManimCE's tex dir is not process-safe; before each render got a private one, two renders
    # starting on a cold cache crashed about one time in three (FileNotFoundError / ParseError)
    env = {**os.environ, "XDG_CACHE_HOME": str(tmp_path / "cache")}
    procs = [subprocess.Popen([sys.executable, str(TOOL), str(HERE / "fixtures" / "layout_cases.py"),
                               "--out", str(tmp_path / f"out{i}"), "--scene", "Clean"],
                              env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
             for i in range(4)]
    outputs = [p.communicate(timeout=300)[0] for p in procs]
    assert [p.returncode for p in procs] == [0] * 4, "\n".join(outputs)
    cached = list((tmp_path / "cache" / "shape-rotator" / "tex").iterdir())
    assert any(f.suffix == ".svg" for f in cached)  # new TeX was published for later renders
    assert {f.suffix for f in cached} <= {".svg", ".tex", ".json"}
    # each formula measured has its glyphs' fonts saved beside its SVG, so a later render need not compile it again
    assert {f.name for f in cached if f.suffix == ".json"} <= {f.stem + ".glyphs.json" for f in cached if f.suffix == ".svg"}
    assert any(f.suffix == ".json" for f in cached)


def test_timeout_is_reported(tmp_path):
    code, _, _ = run_tool(HERE / "fixtures" / "layout_cases.py", tmp_path, "--timeout", "0.5")
    assert code == 1
    assert json.loads((tmp_path / "run.json").read_text())["status"] == "timeout"


def test_a_tracker_inside_a_group_is_not_a_checker_error(tmp_path):
    code, stdout, reports = run_tool(HERE / "fixtures" / "tracker_in_group.py", tmp_path)
    assert code == 0, stdout
    r = reports["TrackerInGroup"]
    assert r["status"] == "ok"
    assert r["checker_errors"] == [], r["checker_errors"]
    assert r["defects"] == []  # the tracker's value moving is not a jump
