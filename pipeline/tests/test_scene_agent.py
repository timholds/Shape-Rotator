"""The scene author's loop, with renders and the critic replaced by fakes (no manim, no API)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from pipeline import critic as critic_mod
from pipeline import render as render_mod
from pipeline.config import PipelineConfig
from pipeline.critic import Critique, Frame
from pipeline.llm import LLM, CallLog
from pipeline.render import RenderResult
from pipeline.scene_agent import SceneAgent
from pipeline.storyboard import Storyboard
from pipeline.tests.fakes import (
    FakeClient,
    dumps_messages,
    message,
    render_call,
    role_of,
    text,
    tool_call,
    tool_results,
)


def fake_render(code, scene_name, out_dir: Path, *, index, quality="low", timeout_s=600.0):
    """BAD in the code: a render error. SYNTAX: fails the pre-check. GAP: renders with one defect."""
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "scene.py").write_text(code)
    if "SYNTAX" in code:
        return RenderResult(index, out_dir, False, "scene.py was not rendered: SyntaxError", None, None, 0,
                            None, None, rendered=False)
    if "BAD" in code:
        return RenderResult(index, out_dir, False, "scene.py: error\n  NameError: BAD", "Traceback ...", None,
                            0, None, 1.0)
    defects = [{"kind": "text_gap"}] if "GAP" in code else []
    report = {"scene": scene_name, "video": f"{scene_name}.mp4", "keyframes": [{"t": 1.0, "file": "k.png", "at": "construct:5"}],
              "defects": defects, "counts": {"text_gap": len(defects)}}
    summary = "scene.py: ok\n" + ("    [text_gap] t=1.0s: too close" if defects else "")
    return RenderResult(index, out_dir, True, summary, None, report, len(defects), 12.0, 1.0)


@pytest.fixture
def agent_env(monkeypatch, tmp_path, board_dict):
    monkeypatch.setattr(render_mod, "render", fake_render)
    critiques = []

    def fake_review(llm, cfg, board, index, result, *, tag):
        critiques.append((tag, result.index))
        verdict = verdicts.pop(0) if verdicts else Critique(summary="fine", issues=[])
        return verdict, [Frame(1.0, "after the play at construct:5", None)]

    verdicts: list[Critique] = []
    monkeypatch.setattr(critic_mod, "review", fake_review)

    def make(script, **overrides):
        client = FakeClient(script)
        cfg = PipelineConfig().with_overrides(**overrides)
        llm = LLM(client, CallLog(tmp_path / "calls.jsonl"))
        agent = SceneAgent(llm, cfg, Storyboard.model_validate(board_dict), 1, tmp_path / "Part1")
        return agent, client

    return make, verdicts, critiques


def major(problem="the label names the wrong curve"):
    return Critique.model_validate({"summary": "one problem", "issues": [
        {"image": 1, "severity": "major", "category": "misleading_visual", "problem": problem, "fix": "move it"}]})


def assert_append_only(client):
    scene_requests = [r for r in client.requests if role_of(r) == "scene"]
    for before, after in zip(scene_requests, scene_requests[1:], strict=False):
        a, b = dumps_messages(before["messages"]), dumps_messages(after["messages"])
        assert b[:len(a)] == a, "the conversation was edited, not appended to"


def test_render_errors_and_findings_are_fixed_in_text_until_clean(agent_env):
    make, _, critiques = agent_env
    agent, client = make([render_call("BAD"), render_call("GAP"), render_call("good"), text("Shows Hello.")])
    out = agent.run()
    assert out.status == "ok", out.error
    assert [r.ok for r in out.renders] == [False, True, True]
    assert out.final.index == 3 and out.final.n_findings == 0
    assert out.author_note == "Shows Hello." and critiques == [("critic:Part1", 3)]
    results = tool_results(client.requests[-1])
    assert results[0]["is_error"] and "Renders left: 4" in results[0]["content"]
    assert "Renders left: 2" in results[2]["content"]
    first = client.requests[0]
    assert role_of(first) == "scene" and {t["name"] for t in first["tools"]} == {"render_scene", "lookup_manim"}
    assert all(t["strict"] and t["eager_input_streaming"] for t in first["tools"])
    assert "`Part1`" in first["messages"][0]["content"]
    assert_append_only(client)
    saved = json.loads((agent.dir / "outcome.json").read_text())
    assert saved["status"] == "ok" and saved["final_render"] == 3
    assert (agent.dir / "scene.py").read_text() == "good"


def test_the_render_budget_is_enforced_and_the_last_good_render_kept(agent_env):
    make, _, _ = agent_env
    script = [render_call("v1"), render_call("v2 BAD"), render_call("v3"), text("done")]
    agent, client = make(script, max_renders=2)
    out = agent.run()
    assert out.status == "ok" and len(out.renders) == 2 and out.final.index == 1
    last = tool_results(client.requests[-1])[-1]
    assert last["is_error"] and "No renders left" in last["content"]


def test_a_file_that_fails_the_precheck_does_not_use_a_render(agent_env):
    make, _, _ = agent_env
    agent, client = make([render_call("SYNTAX"), render_call("good"), text("done")], max_renders=1)
    out = agent.run()
    assert out.status == "ok" and out.final.index == 2


def test_an_author_that_stops_before_rendering_is_asked_once(agent_env):
    make, _, _ = agent_env
    agent, client = make([text("I will now write it."), render_call("good"), text("done")])
    assert agent.run().status == "ok"
    assert "No version of the scene has rendered yet" in client.requests[1]["messages"][-1]["content"]
    agent2, _ = make([text("no"), text("still no")])
    out = agent2.run()
    assert out.status == "failed" and "no version" in out.error


def test_critic_notes_go_back_to_the_author_with_more_renders(agent_env):
    make, verdicts, critiques = agent_env
    verdicts.append(major())
    agent, client = make([render_call("good"), text("v1"), render_call("better"), text("v2")],
                         max_renders=1, renders_per_critic_round=2, audit_final=True)
    out = agent.run()
    assert out.status == "ok" and out.final.index == 2
    notes = client.requests[2]["messages"][-1]["content"]
    assert "the label names the wrong curve" in notes and "renders left: 2" in notes
    assert "at t=1.0s, after the play at construct:5" in notes
    assert critiques == [("critic:Part1", 1), ("audit:Part1", 2)]
    assert out.critiques[0]["render"] == 1 and out.audit["render"] == 2
    assert_append_only(client)


def test_a_passing_critique_ends_the_scene_without_another_round(agent_env):
    make, _, critiques = agent_env
    agent, client = make([render_call("good"), text("done")], critic_rounds=2, audit_final=True)
    assert agent.run().status == "ok"
    assert critiques == [("critic:Part1", 1)]  # no audit: the final render was already critiqued
    assert len(client.requests) == 2


def test_invalid_tool_input_is_handed_back_without_running(agent_env):
    make, _, _ = agent_env
    agent, client = make([tool_call("render_scene", {"source": "x"}), render_call("good"), text("done")])
    out = agent.run()
    assert out.status == "ok" and len(out.renders) == 1
    bad = tool_results(client.requests[1])[0]
    assert bad["is_error"] and "INVALID_JSON" in bad["content"]


def test_lookups_go_to_the_lookup_tool(agent_env, monkeypatch):
    make, _, _ = agent_env
    monkeypatch.setattr(render_mod, "lookup", lambda name: f"looked up {name}")
    agent, client = make([tool_call("lookup_manim", {"name": "Axes"}), render_call("good"), text("done")])
    out = agent.run()
    assert out.lookups == 1 and tool_results(client.requests[1])[0]["content"] == "looked up Axes"


def test_a_refusal_fails_the_scene(agent_env):
    make, _, _ = agent_env
    agent, _ = make([message([], "refusal")])
    out = agent.run()
    assert out.status == "failed" and "refusal" in out.error
    assert json.loads((agent.dir / "outcome.json").read_text())["status"] == "failed"


def test_a_critic_failure_keeps_the_scene_that_rendered(agent_env, monkeypatch):
    make, _, _ = agent_env

    def broken_review(*args, **kwargs):
        raise RuntimeError("the critic API call failed")

    monkeypatch.setattr(critic_mod, "review", broken_review)
    agent, _ = make([render_call("good"), text("done")])
    out = agent.run()
    assert out.status == "ok" and out.final.index == 1
    assert "the critic API call failed" in out.error


def test_an_api_failure_before_any_render_fails_the_scene(agent_env):
    make, _, _ = agent_env
    agent, _ = make([RuntimeError("overloaded")])
    out = agent.run()
    assert out.status == "failed" and "overloaded" in out.error
