"""One place that calls the Claude API: streaming, stop-reason handling, usage and cost logging.

Every request in the pipeline goes through `LLM.call`. It streams (scene code and thinking can be
long), turns on adaptive thinking and prompt caching, asks for server-side refusal fallbacks, and
deals with the stop reasons after which a response must not be used:

  schema_enforcement_failed  structured output never matched its schema: discard, send again
  max_tokens                 output cut off (a tool input may be truncated): send again with room
  ValueError from the stream the SDK could not parse a streamed tool input at all: send again

It never edits the history it is given, so preserved thinking stays valid (callers append only).
"""

from __future__ import annotations

import json
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .config import RoleConfig

FALLBACK_BETA = "server-side-fallback-2026-07-01"
MAX_OUTPUT_TOKENS = 128000
RESENDS = 2  # extra attempts after a response that must be discarded

# USD per million tokens: input, output, cache read, cache write (5-minute TTL).
# Input, output and cache-read prices are Anthropic's list prices as of 2026-12-10; cache writes are
# taken as 1.25x input. Estimates only: the bill is the source of truth. A model not listed here
# (for example one a refusal fallback ran on) is logged with its tokens and no cost.
PRICES: dict[str, tuple[float, float, float, float]] = {
    "claude-opus-5-6": (4.00, 20.00, 0.20, 5.00),
    "claude-sonnet-5-6": (2.00, 10.00, 0.10, 2.50),
}


class LLMError(RuntimeError):
    """No usable response after the allowed resends."""


class BudgetExceeded(RuntimeError):
    """The job's estimated spend reached its cap."""


@dataclass
class Usage:
    input_tokens: int = 0
    output_tokens: int = 0
    cache_read_input_tokens: int = 0
    cache_creation_input_tokens: int = 0
    cost_usd: float = 0.0
    unpriced_calls: int = 0
    calls: int = 0

    def add(self, other: Usage) -> None:
        for name in self.__dataclass_fields__:
            setattr(self, name, getattr(self, name) + getattr(other, name))

    def to_dict(self) -> dict:
        d = {k: getattr(self, k) for k in self.__dataclass_fields__}
        d["cost_usd"] = round(d["cost_usd"], 4)
        return d


def usage_of(message: Any) -> Usage:
    u = message.usage
    usage = Usage(
        input_tokens=u.input_tokens or 0,
        output_tokens=u.output_tokens or 0,
        cache_read_input_tokens=u.cache_read_input_tokens or 0,
        cache_creation_input_tokens=u.cache_creation_input_tokens or 0,
        calls=1,
    )
    price = PRICES.get(message.model)
    if price is None:
        usage.unpriced_calls = 1
    else:
        p_in, p_out, p_read, p_write = price
        usage.cost_usd = (usage.input_tokens * p_in + usage.output_tokens * p_out
                          + usage.cache_read_input_tokens * p_read
                          + usage.cache_creation_input_tokens * p_write) / 1e6
    return usage


class CallLog:
    """Appends one JSON line per API response to a file and keeps per-tag totals. Thread-safe."""

    def __init__(self, path: Path):
        self.path = path
        self._lock = threading.Lock()
        self.totals: dict[str, Usage] = {}
        if path.exists():  # a resumed job: count what earlier attempts spent too
            for line in path.read_text().splitlines():
                entry = json.loads(line)
                if "usage" in entry:
                    self.totals.setdefault(entry["tag"], Usage()).add(Usage(**entry["usage"]))

    def record(self, tag: str, entry: dict, usage: Usage | None) -> None:
        with self._lock:
            if usage is not None:
                self.totals.setdefault(tag, Usage()).add(usage)
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a") as f:
                f.write(json.dumps({"tag": tag, **entry}) + "\n")

    def total(self, prefix: str = "") -> Usage:
        with self._lock:
            out = Usage()
            for tag, usage in self.totals.items():
                if tag.startswith(prefix):
                    out.add(usage)
            return out


class LLM:
    def __init__(self, client: Any, log: CallLog, *, fallbacks: bool = True, max_cost_usd: float | None = None):
        self.client = client
        self.log = log
        self.fallbacks = fallbacks
        self.max_cost_usd = max_cost_usd

    def call(self, role: RoleConfig, *, tag: str, system: str, messages: list[dict],
             tools: list[dict] | None = None, output_schema: dict | None = None) -> Any:
        """One assistant turn. Returns the final message; the caller checks its stop_reason.

        The returned message's stop_reason is end_turn, tool_use or refusal (the whole fallback
        chain declined), or max_tokens if even MAX_OUTPUT_TOKENS was not enough.
        """
        output_config: dict[str, Any] = {"effort": role.effort}
        if output_schema is not None:
            output_config["format"] = {"type": "json_schema", "schema": output_schema}
        params: dict[str, Any] = {
            "model": role.model,
            "max_tokens": role.max_tokens,
            "system": system,
            "messages": messages,
            "thinking": {"type": "adaptive", "display": "summarized"},
            "output_config": output_config,
            "cache_control": {"type": "ephemeral"},  # caches the longest prefix; each turn reuses the last
        }
        if tools:
            params["tools"] = tools
        if self.fallbacks:
            params["betas"] = [FALLBACK_BETA]
            params["fallbacks"] = "default"

        problems = []
        for _attempt in range(1 + RESENDS):
            # Checked before each call, so calls already running in parallel can overshoot the cap.
            spent = self.log.total().cost_usd
            if self.max_cost_usd is not None and spent >= self.max_cost_usd:
                raise BudgetExceeded(f"{tag}: estimated spend ${spent:.2f} reached the cap of ${self.max_cost_usd:.2f}")
            start = time.monotonic()
            try:
                with self.client.beta.messages.stream(**params) as stream:
                    message = stream.get_final_message()
                    request_id = getattr(stream, "request_id", None)
            except ValueError as exc:
                # The SDK raises ValueError for a streamed tool input it cannot parse at all. Its API
                # errors are not ValueErrors, so rate limits and auth failures still propagate.
                problems.append(f"unparseable streamed input: {exc}"[:300])
                self.log.record(tag, {"error": problems[-1], "wall_s": round(time.monotonic() - start, 2)}, None)
                continue
            usage = usage_of(message)
            self.log.record(tag, {
                "model": message.model,
                "stop_reason": message.stop_reason,
                "usage": usage.to_dict(),
                "wall_s": round(time.monotonic() - start, 2),
                "request_id": request_id,
            }, usage)
            if message.stop_reason == "schema_enforcement_failed":
                problems.append("output did not match the schema")
                continue
            if message.stop_reason == "max_tokens" and params["max_tokens"] < MAX_OUTPUT_TOKENS:
                problems.append(f"cut off at max_tokens={params['max_tokens']}")
                params["max_tokens"] = MAX_OUTPUT_TOKENS
                continue
            return message
        raise LLMError(f"{tag}: no usable response after {1 + RESENDS} attempts: {'; '.join(problems)}")


def last_text(message: Any) -> str:
    """The text of the message's last text block ('' if none): where structured output lands."""
    texts = [b.text for b in message.content if getattr(b, "type", None) == "text"]
    return texts[-1] if texts else ""


def to_jsonable(messages: list[dict]) -> list[dict]:
    """A conversation as plain JSON, for the transcript on disk."""
    def block(b: Any) -> Any:
        if hasattr(b, "model_dump"):
            return b.model_dump(mode="json", exclude_none=True)
        return b

    out = []
    for m in messages:
        content = m["content"]
        out.append({"role": m["role"],
                    "content": content if isinstance(content, str) else [block(b) for b in content]})
    return out
