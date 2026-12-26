"""TEST-ONLY doubles for the Anthropic client. Nothing in the pipeline imports this module.

`FakeClient` stands in for `anthropic.Anthropic`: `client.beta.messages.stream(**params)` returns a
context manager whose `get_final_message()` gives the next scripted response. Every request's
params are deep-copied when made (the pipeline appends to its message lists afterwards), so tests
can check exactly what each request held.
"""

from __future__ import annotations

import copy
import json
from collections.abc import Callable
from types import SimpleNamespace
from typing import Any

from anthropic.types.beta import BetaMessage

MODEL = "claude-opus-5-6"


def message(content: list[dict], stop_reason: str = "end_turn", *, model: str = MODEL,
            input_tokens: int = 1000, output_tokens: int = 100) -> BetaMessage:
    return BetaMessage.model_validate({
        "id": "msg_fake", "type": "message", "role": "assistant", "model": model, "content": content,
        "stop_reason": stop_reason, "stop_sequence": None,
        "usage": {"input_tokens": input_tokens, "output_tokens": output_tokens,
                  "cache_read_input_tokens": 0, "cache_creation_input_tokens": 0},
    })


def text(t: str, stop_reason: str = "end_turn") -> BetaMessage:
    return message([{"type": "thinking", "thinking": "", "signature": "sig"}, {"type": "text", "text": t}], stop_reason)


def json_reply(obj: Any) -> BetaMessage:
    return text(json.dumps(obj))


_ids = iter(range(10**9))


def tool_call(name: str, args: dict) -> BetaMessage:
    return message([{"type": "thinking", "thinking": "", "signature": "sig"},
                    {"type": "tool_use", "id": f"toolu_{next(_ids)}", "name": name, "input": args}], "tool_use")


def render_call(code: str) -> BetaMessage:
    return tool_call("render_scene", {"code": code})


class FakeStream:
    def __init__(self, response: BetaMessage | Exception):
        self.response = response
        self.request_id = "req_fake"

    def __enter__(self) -> FakeStream:
        return self

    def __exit__(self, *exc: object) -> bool:
        return False

    def get_final_message(self) -> BetaMessage:
        if isinstance(self.response, Exception):
            raise self.response
        return self.response


def role_of(params: dict) -> str:
    """Which pipeline role made a request, from its system prompt."""
    system = params["system"]
    if system.startswith("You plan short explainer videos"):
        return "planner"
    if system.startswith("You write one scene"):
        return "scene"
    if system.startswith("You review one rendered scene"):
        return "critic"
    raise AssertionError("unknown system prompt")


class FakeClient:
    """Responds with `respond(params)` (a function of the request) or pops from a list."""

    def __init__(self, respond: Callable[[dict], BetaMessage | Exception] | list):
        self.requests: list[dict] = []
        if isinstance(respond, list):
            script = list(respond)
            respond = lambda params: script.pop(0)  # noqa: E731
        self.respond = respond
        self.beta = SimpleNamespace(messages=SimpleNamespace(stream=self._stream))

    def _stream(self, **params: Any) -> FakeStream:
        snapshot = copy.deepcopy(params)
        self.requests.append(snapshot)
        return FakeStream(self.respond(snapshot))


def user_turns(params: dict) -> list[Any]:
    return [m["content"] for m in params["messages"] if m["role"] == "user"]


def tool_results(params: dict) -> list[dict]:
    out = []
    for content in user_turns(params):
        if isinstance(content, list):
            out += [b for b in content if isinstance(b, dict) and b.get("type") == "tool_result"]
    return out


def dumps_messages(messages: list[dict]) -> list[str]:
    """Messages as comparable JSON strings (content blocks may be SDK models or dicts)."""
    def block(b: Any) -> Any:
        return b.model_dump(mode="json", exclude_none=True) if hasattr(b, "model_dump") else b

    return [json.dumps({"role": m["role"], "content": m["content"] if isinstance(m["content"], str)
                        else [block(b) for b in m["content"]]}, sort_keys=True) for m in messages]
