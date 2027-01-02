from __future__ import annotations

import pytest

from pipeline.config import PipelineConfig
from pipeline.critic import CRITIQUE_SCHEMA
from pipeline.llm import LLM, CallLog
from pipeline.storyboard import STORYBOARD_SCHEMA, PlanError, Storyboard, plan
from pipeline.tests.fakes import FakeClient, dumps_messages, json_reply, message


def walk(node, path="$"):
    if isinstance(node, dict):
        yield path, node
        for k, v in node.items():
            yield from walk(v, f"{path}.{k}")
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from walk(v, f"{path}[{i}]")


@pytest.mark.parametrize("schema", [STORYBOARD_SCHEMA, CRITIQUE_SCHEMA], ids=["storyboard", "critique"])
def test_schemas_are_what_structured_outputs_accept(schema):
    objects = [(p, n) for p, n in walk(schema) if n.get("type") == "object"]
    assert objects
    for path, node in objects:
        assert node["additionalProperties"] is False, path
        assert set(node["required"]) == set(node["properties"]), path  # every field required, none defaulted


def test_the_storyboard_limits(board_dict):
    assert Storyboard.model_validate(board_dict).problems() == []
    board_dict["scenes"] *= 3
    board_dict["scenes"][0]["beats"][0]["seconds"] = 200
    problems = Storyboard.model_validate(board_dict).problems()
    assert any("6 scenes" in p for p in problems) and any("scene 1 runs 200s" in p for p in problems)


def llm_for(script, tmp_path):
    client = FakeClient(script)
    return client, LLM(client, CallLog(tmp_path / "calls.jsonl"))


def test_a_storyboard_that_breaks_the_limits_is_sent_back_once(board_dict, tmp_path):
    bad = {**board_dict, "scenes": []}
    client, llm = llm_for([json_reply(bad), json_reply(board_dict)], tmp_path)
    board, conversation = plan(llm, PipelineConfig(), "Why?")
    assert board.title == "A test video"
    first, second = client.requests
    # append-only: the second request extends the first with the reply and the complaint
    assert dumps_messages(second["messages"])[:1] == dumps_messages(first["messages"])
    assert [m["role"] for m in second["messages"]] == ["user", "assistant", "user"]
    assert "has 0 scenes" in second["messages"][2]["content"]
    assert [m["role"] for m in conversation] == ["user", "assistant", "user", "assistant"]


def test_the_planner_gives_up_after_two_bad_storyboards(board_dict, tmp_path):
    _, llm = llm_for([json_reply({"title": "x"}), json_reply({"title": "x"})], tmp_path)
    with pytest.raises(PlanError, match="twice"):
        plan(llm, PipelineConfig(), "Why?")


def test_a_refusal_ends_planning(tmp_path):
    _, llm = llm_for([message([], "refusal")], tmp_path)
    with pytest.raises(PlanError, match="refusal"):
        plan(llm, PipelineConfig(), "Why?")
