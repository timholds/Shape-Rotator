"""The render and lookup tools, frame selection and the critic request, on real ManimCE renders."""

from __future__ import annotations

import pytest

from pipeline import critic
from pipeline.config import PipelineConfig
from pipeline.llm import LLM, CallLog
from pipeline.render import lookup, precheck, render, tool_report
from pipeline.storyboard import Storyboard
from pipeline.tests.fakes import FakeClient, json_reply

MOVING = '''from manim import *
import os


class Part1(Scene):
    def construct(self):
        assert "ANTHROPIC_API_KEY" not in os.environ, "the render saw the API key"
        dot = Dot(LEFT * 3, radius=0.3, color=YELLOW)
        self.add(dot)
        self.play(dot.animate.shift(RIGHT * 6), run_time=3, rate_func=linear)
        self.wait(3)
        hello = Text("Hello", font_size=48).to_edge(UP)
        world = Text("World", font_size=48).next_to(hello, DOWN, buff=0.01)
        self.play(FadeIn(hello), FadeIn(world))
'''


@pytest.fixture(scope="module")
def moving(tmp_path_factory):
    mp = pytest.MonkeyPatch()
    mp.setenv("ANTHROPIC_API_KEY", "must-not-reach-the-scene")
    try:
        return render(MOVING, "Part1", tmp_path_factory.mktemp("moving"), index=1)
    finally:
        mp.undo()


def test_a_render_reports_its_findings_and_hides_the_environment(moving):
    assert moving.ok, moving.summary + str(moving.traceback)
    assert moving.n_findings == 1 and "[text_gap]" in moving.summary
    assert moving.video.exists() and moving.duration_s == pytest.approx(7.0, abs=0.2)
    report = tool_report(moving, renders_left=2, target_s=10)
    assert "Render 1: ok. Renders left: 2." in report and "about 10s" in report and "1 defect" in report
    assert moving.ends_empty is False and "last frame is empty" not in report


def test_a_scene_that_fades_out_at_the_end_is_told_so(tmp_path):
    fading = MOVING.replace("self.play(FadeIn(hello), FadeIn(world))",
                            "self.play(FadeIn(hello), FadeIn(world))\n        self.play(FadeOut(*self.mobjects))")
    res = render(fading, "Part1", tmp_path, index=1)
    assert res.ok and res.ends_empty is True and res.to_dict()["ends_empty"] is True
    assert "last frame is empty" in tool_report(res, renders_left=1, target_s=10)


def test_a_failed_render_returns_the_traceback_from_the_scene_file(tmp_path):
    res = render(MOVING.replace("Dot(", "ShowCreation("), "Part1", tmp_path, index=2)
    assert not res.ok and res.rendered
    assert "NameError" in res.summary and 'File "scene.py", line 8' in res.traceback


def test_files_that_cannot_render_are_caught_before_rendering(tmp_path):
    assert "SyntaxError" in precheck("class Part1(:", "Part1")
    assert "no class named Part2" in precheck(MOVING, "Part2")
    res = render("x = (", "Part1", tmp_path, index=1)
    assert not res.ok and not res.rendered and "was not rendered" in res.summary


def test_lookup_finds_manimce_names_and_suggests_for_manimgl_ones():
    assert "plot(self, function" in lookup("Axes.plot")
    missing = lookup("ShowCreation")
    assert "no attribute 'ShowCreation'" in missing and "Create" in missing
    assert lookup("__import__('os')").startswith("Give a name")


def test_frames_are_keyframes_plus_the_middle_of_long_changing_stretches(moving):
    frames = critic.select_frames(moving, max_images=24)
    times = [round(f.t, 1) for f in frames]
    # the slide (0-3s) gets a middle frame; the stretch over the 3s wait does not, since nothing moves
    assert any(f.label.startswith("mid-way between t=0.0s and t=3.0s") for f in frames)
    assert not any(3.5 < t < 6.5 for t in times)
    assert all(f.image.size == (854, 480) for f in frames)
    capped = critic.select_frames(moving, max_images=2)
    assert len(capped) == 2 and capped[-1].t == frames[-1].t


SWEEP = '''from manim import *


class Part1(Scene):
    def construct(self):
        hand = Arrow(ORIGIN, 3 * RIGHT, buff=0, color=YELLOW)
        self.play(FadeIn(hand), run_time=1)
        self.play(Rotate(hand, TAU, about_point=ORIGIN), run_time=4, rate_func=linear)
'''


def test_a_last_play_that_ends_where_it_began_is_still_seen(tmp_path):
    # the full turn leaves the picture as it was, so render_check keeps no keyframe after it
    sweep = render(SWEEP, "Part1", tmp_path, index=1)
    assert sweep.ok and [round(k["t"], 1) for k in sweep.report["keyframes"]] == [1.0]
    frames = critic.select_frames(sweep, max_images=24)
    tail = [f for f in frames if f.label.startswith("mid-way between t=1.0s and the end (t=5.0s)")]
    assert len(tail) == 1 and tail[0].t == pytest.approx(3.0, abs=0.1)  # the arrow points left


def test_the_critic_sees_the_plan_the_report_and_numbered_frames(moving, tmp_path, board_dict):
    reply = {"summary": "the words touch", "issues": [
        {"image": 99, "severity": "minor", "category": "layout", "problem": "touching", "fix": "space them"}]}
    client = FakeClient([json_reply(reply)])
    llm = LLM(client, CallLog(tmp_path / "calls.jsonl"))
    board = Storyboard.model_validate(board_dict)
    critique, frames = critic.review(llm, PipelineConfig(), board, 1, moving, tag="critic:Part1")
    assert not critique.needs_revision and critique.issues[0].image == 0  # out of range: no frame
    content = client.requests[0]["messages"][0]["content"]
    images = [b for b in content if b["type"] == "image"]
    assert len(images) == len(frames) and images[0]["source"]["media_type"] == "image/png"
    assert "[text_gap]" in content[0]["text"] and "First word" in content[0]["text"]
    assert '<text_on_screen>\n"Hello": t=' in content[0]["text"]  # the scene's last play brings in its words
    assert content[1]["text"].startswith("Image 1: t=")
    notes = critic.notes_for_author(critique, frames, 1, 2)
    assert "(no frame given)" in notes and "renders left: 2" in notes


def test_the_text_timeline_is_one_line_per_text_and_says_when_it_is_cut():
    entries = [{"text": r"a caption with $x^\top$", "seen": [[1.0, 1.0], [2.0, 3.5]]}]
    entries += [{"text": f"label {i}", "seen": [[0.0, 0.0]]} for i in range(critic.MAX_TEXT_LINES)]
    lines = critic.text_on_screen({"text_timeline": entries}).splitlines()
    assert lines[0] == r'"a caption with $x^\top$": t=1.0s, t=2.0-3.5s'  # TeX as written, not JSON-escaped
    assert len(lines) == critic.MAX_TEXT_LINES + 1 and lines[-1] == "(and 1 more)"
    assert critic.text_on_screen({}) == "" and critic.text_on_screen(None) == ""  # a report from an older checker
