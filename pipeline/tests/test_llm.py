from __future__ import annotations

import json

import pytest

from pipeline.config import PipelineConfig, RoleConfig
from pipeline.llm import (
    FALLBACK_BETA,
    LLM,
    MAX_OUTPUT_TOKENS,
    CallLog,
    LLMError,
    usage_of,
)
from pipeline.tests.fakes import FakeClient, message, text

ROLE = RoleConfig(effort="high", max_tokens=16000)


def make(tmp_path, script, fallbacks=True):
    client = FakeClient(script)
    return client, LLM(client, CallLog(tmp_path / "calls.jsonl"), fallbacks=fallbacks)


def test_a_request_streams_with_adaptive_thinking_caching_and_fallbacks(tmp_path):
    client, llm = make(tmp_path, [text("ok")])
    schema = {"type": "object", "properties": {}, "required": [], "additionalProperties": False}
    llm.call(ROLE, tag="planner", system="sys", messages=[{"role": "user", "content": "q"}], output_schema=schema)
    params = client.requests[0]
    assert params["model"] == "claude-opus-5-6"
    assert params["thinking"]["type"] == "adaptive"
    assert params["output_config"] == {"effort": "high", "format": {"type": "json_schema", "schema": schema}}
    assert params["cache_control"] == {"type": "ephemeral"}
    assert params["betas"] == [FALLBACK_BETA] and params["fallbacks"] == "default"
    assert "tools" not in params


def test_fallbacks_can_be_turned_off(tmp_path):
    client, llm = make(tmp_path, [text("ok")], fallbacks=False)
    llm.call(ROLE, tag="t", system="s", messages=[{"role": "user", "content": "q"}])
    assert "fallbacks" not in client.requests[0] and "betas" not in client.requests[0]


def test_schema_failures_are_discarded_and_sent_again(tmp_path):
    client, llm = make(tmp_path, [message([], "schema_enforcement_failed"), text("ok")])
    out = llm.call(ROLE, tag="t", system="s", messages=[{"role": "user", "content": "q"}])
    assert out.stop_reason == "end_turn" and len(client.requests) == 2
    assert client.requests[0]["messages"] == client.requests[1]["messages"]
    lines = [json.loads(x) for x in (tmp_path / "calls.jsonl").read_text().splitlines()]
    assert [x["stop_reason"] for x in lines] == ["schema_enforcement_failed", "end_turn"]


def test_a_cut_off_response_is_sent_again_with_room(tmp_path):
    client, llm = make(tmp_path, [message([{"type": "text", "text": "{"}], "max_tokens"), text("ok")])
    llm.call(ROLE, tag="t", system="s", messages=[{"role": "user", "content": "q"}])
    assert [r["max_tokens"] for r in client.requests] == [16000, MAX_OUTPUT_TOKENS]


def test_an_unparseable_streamed_input_is_sent_again(tmp_path):
    client, llm = make(tmp_path, [ValueError("bad partial json"), text("ok")])
    assert llm.call(ROLE, tag="t", system="s", messages=[{"role": "user", "content": "q"}]).stop_reason == "end_turn"
    assert len(client.requests) == 2


def test_other_errors_propagate(tmp_path):
    _, llm = make(tmp_path, [RuntimeError("rate limited")])
    with pytest.raises(RuntimeError, match="rate limited"):
        llm.call(ROLE, tag="t", system="s", messages=[{"role": "user", "content": "q"}])


def test_three_unusable_responses_raise(tmp_path):
    _, llm = make(tmp_path, [message([], "schema_enforcement_failed")] * 3)
    with pytest.raises(LLMError, match="schema"):
        llm.call(ROLE, tag="t", system="s", messages=[{"role": "user", "content": "q"}])


def test_refusals_are_returned_for_the_caller_to_handle(tmp_path):
    _, llm = make(tmp_path, [message([], "refusal")])
    assert llm.call(ROLE, tag="t", system="s", messages=[{"role": "user", "content": "q"}]).stop_reason == "refusal"


def test_cost_is_priced_by_the_model_that_served_the_response():
    m = message([], input_tokens=1_000_000, output_tokens=100_000)
    assert usage_of(m).cost_usd == pytest.approx(4.00 + 2.00)
    other = usage_of(message([], model="claude-opus-4-8"))
    assert other.cost_usd == 0 and other.unpriced_calls == 1


def test_the_call_log_totals_by_tag_and_survives_a_restart(tmp_path):
    _, llm = make(tmp_path, [text("a"), text("b"), text("c")])
    for tag in ("author:Part1", "author:Part2", "critic:Part1"):
        llm.call(ROLE, tag=tag, system="s", messages=[{"role": "user", "content": "q"}])
    assert llm.log.total("author:").calls == 2 and llm.log.total().calls == 3
    again = CallLog(tmp_path / "calls.jsonl")
    assert again.total().calls == 3 and again.total().input_tokens == 3000


def test_config_overrides_reach_roles_without_capturing_top_level_fields():
    cfg = PipelineConfig().with_overrides(critic_rounds=2, scene_effort="medium", critic_model="claude-sonnet-5-6")
    assert cfg.critic_rounds == 2 and cfg.scene.effort == "medium" and cfg.critic.model == "claude-sonnet-5-6"
    assert cfg.planner.effort == "high"
    with pytest.raises(ValueError):
        RoleConfig(effort="extreme")
    with pytest.raises(ValueError):
        PipelineConfig(crossfade_s=-0.5)


def test_no_call_starts_once_the_spend_cap_is_reached(tmp_path):
    from pipeline.llm import BudgetExceeded

    client = FakeClient([message([], input_tokens=1_000_000), text("never sent")])
    llm = LLM(client, CallLog(tmp_path / "calls.jsonl"), max_cost_usd=3.0)
    llm.call(ROLE, tag="t", system="s", messages=[{"role": "user", "content": "q"}])  # $4 spent
    with pytest.raises(BudgetExceeded, match="cap of \\$3.00"):
        llm.call(ROLE, tag="t", system="s", messages=[{"role": "user", "content": "q"}])
    assert len(client.requests) == 1
