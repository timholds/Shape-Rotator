"""The whole pipeline with a scripted model (no API) but real renders and real assembly.

This proves the plumbing: planner -> parallel scene authors with the render tool -> critic ->
assembled video, the result and cost files, and resuming a finished job without calling the model.
It says nothing about the quality of real model output.
"""

from __future__ import annotations

import json

from pipeline.assemble import assemble, duration_s
from pipeline.config import PipelineConfig
from pipeline.run import make_video
from pipeline.tests.conftest import CLEAN_SCENE
from pipeline.tests.fakes import (
    FakeClient,
    json_reply,
    render_call,
    role_of,
    text,
    tool_results,
)


def scripted(board_dict):
    def respond(params):
        role = role_of(params)
        if role == "planner":
            return json_reply(board_dict)
        if role == "critic":
            return json_reply({"summary": "does its job", "issues": []})
        brief = params["messages"][0]["content"]
        name = "Part1" if "`Part1`" in brief else "Part2"
        if not tool_results(params):
            return render_call(CLEAN_SCENE.format(name=name, word="Hello" if name == "Part1" else "World"))
        return text(f"{name} shows one word.")
    return respond


def test_a_question_becomes_a_video(tmp_path, board_dict):
    client = FakeClient(scripted(board_dict))
    cfg = PipelineConfig().with_overrides(parallel_scenes=2)
    result = make_video("What follows Hello?", tmp_path, cfg, client=client)
    assert result["status"] == "ok", result
    assert [s["status"] for s in result["scenes"]] == ["ok", "ok"]
    assert all(s["final_findings"] == 0 and s["final_ends_empty"] is False for s in result["scenes"])
    # two scenes of 1s fade-in + 1.5s hold, joined by a 0.5s crossfade
    assert abs(result["video_s"] - 4.5) < 0.3
    roles = [role_of(r) for r in client.requests]
    assert roles.count("planner") == 1 and roles.count("scene") == 4 and roles.count("critic") == 2
    usage = result["usage"]
    assert usage["total"]["calls"] == 7 and usage["author"]["calls"] == 4 and usage["critic"]["calls"] == 2
    assert usage["total"]["cost_usd"] > 0
    assert len((tmp_path / "calls.jsonl").read_text().splitlines()) == 7
    for name in ("Part1", "Part2"):
        assert (tmp_path / "scenes" / name / "scene.py").exists()
        assert json.loads((tmp_path / "scenes" / name / "transcript.json").read_text())[0]["role"] == "user"
    assert json.loads((tmp_path / "result.json").read_text())["status"] == "ok"

    def no_calls(params):
        raise AssertionError("a finished job was resumed with a model call")

    again = make_video("What follows Hello?", tmp_path, cfg, client=FakeClient(no_calls))
    assert again["status"] == "ok" and all(s.get("resumed") for s in again["scenes"])
    assert again["usage"]["total"]["calls"] == 7  # the earlier attempt's spend is still counted


def test_a_failed_scene_leaves_a_partial_video(tmp_path, board_dict):
    base = scripted(board_dict)

    def respond(params):
        if role_of(params) == "scene" and "`Part2`" in params["messages"][0]["content"]:
            return text("I cannot write this scene.")  # never renders, even when asked again
        return base(params)

    result = make_video("What follows Hello?", tmp_path, PipelineConfig(), client=FakeClient(respond))
    assert result["status"] == "partial" and [s["status"] for s in result["scenes"]] == ["ok", "failed"]
    assert (tmp_path / "video.mp4").exists()


def _clips(tmp_path, colours, seconds=1):
    import subprocess

    parts = []
    for i, colour in enumerate(colours):
        p = tmp_path / f"{i}.mp4"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color={colour}:s=320x180:d={seconds}:r=15",
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", str(p)], check=True)
        parts.append(p)
    return parts


def _rgb(video, t):
    import numpy as np

    from pipeline.critic import frames_at

    return np.asarray(frames_at(video, [t])[0][1], dtype=float).mean(axis=(0, 1))


def test_assembly_crossfades_videos_in_order(tmp_path):
    out = assemble(_clips(tmp_path, ("red", "lime", "blue"), seconds=2), tmp_path / "joined.mp4", crossfade_s=0.5)
    assert abs(duration_s(out) - 5.0) < 0.15  # 3 x 2 s, less 0.5 s for each of the 2 joins
    red, green, blue = _rgb(out, 0.5), _rgb(out, 2.5), _rgb(out, 4.8)
    assert red[0] > 200 > 60 > red[1] and green[1] > 200 > 60 > green[0] and blue[2] > 200 > 60 > blue[0]
    mixed = _rgb(out, 1.75)  # half-way through the first join: red and green both show
    assert 60 < mixed[0] < 200 and 60 < mixed[1] < 200


def test_assembly_with_no_crossfade_cuts_end_to_end(tmp_path):
    out = assemble(_clips(tmp_path, ("red", "blue")), tmp_path / "joined.mp4", crossfade_s=0)
    assert abs(duration_s(out) - 2.0) < 0.15


def test_a_crossfade_is_never_longer_than_half_the_shortest_scene(tmp_path):
    out = assemble(_clips(tmp_path, ("red", "blue")), tmp_path / "joined.mp4", crossfade_s=2.0)
    assert abs(duration_s(out) - 1.5) < 0.15
