"""Minimal Ollama HTTP client (stdlib only).

Talks to the local Ollama server (default http://localhost:11434) and returns
generation results annotated with timing/throughput metrics that Ollama itself
reports, plus a client-measured time-to-first-token.
"""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from typing import Any, Optional

DEFAULT_HOST = "http://localhost:11434"


@dataclass
class GenResult:
    """One model response plus timing/throughput metrics."""

    text: str
    model: str
    # client-measured
    ttft_s: Optional[float] = None       # time to first token (streaming)
    total_s: float = 0.0                 # total wall time
    # server-reported (nanoseconds -> seconds where noted)
    prompt_tokens: int = 0
    eval_tokens: int = 0
    prompt_eval_s: float = 0.0
    eval_s: float = 0.0
    tool_calls: list[dict[str, Any]] = field(default_factory=list)
    error: Optional[str] = None

    @property
    def tokens_per_s(self) -> float:
        """Generation throughput (output tokens / generation time)."""
        return self.eval_tokens / self.eval_s if self.eval_s > 0 else 0.0


def _post(host: str, path: str, payload: dict, timeout: float):
    req = urllib.request.Request(
        f"{host}{path}",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    return urllib.request.urlopen(req, timeout=timeout)


def chat(
    model: str,
    messages: list[dict[str, Any]],
    *,
    host: str = DEFAULT_HOST,
    tools: Optional[list[dict]] = None,
    options: Optional[dict] = None,
    timeout: float = 300.0,
) -> GenResult:
    """Call /api/chat with streaming so we can measure time-to-first-token."""
    payload: dict[str, Any] = {"model": model, "messages": messages, "stream": True}
    if tools:
        payload["tools"] = tools
    if options:
        payload["options"] = options

    started = time.perf_counter()
    ttft: Optional[float] = None
    chunks: list[str] = []
    tool_calls: list[dict] = []
    metrics: dict[str, Any] = {}

    try:
        resp = _post(host, "/api/chat", payload, timeout)
        for raw in resp:
            line = raw.decode().strip()
            if not line:
                continue
            obj = json.loads(line)
            msg = obj.get("message") or {}
            piece = msg.get("content", "")
            if piece and ttft is None:
                ttft = time.perf_counter() - started
            if piece:
                chunks.append(piece)
            if msg.get("tool_calls"):
                tool_calls.extend(msg["tool_calls"])
            if obj.get("done"):
                metrics = obj
    except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
        return GenResult(text="", model=model, error=str(e),
                         total_s=time.perf_counter() - started)

    return GenResult(
        text="".join(chunks),
        model=model,
        ttft_s=ttft,
        total_s=time.perf_counter() - started,
        prompt_tokens=metrics.get("prompt_eval_count", 0),
        eval_tokens=metrics.get("eval_count", 0),
        prompt_eval_s=metrics.get("prompt_eval_duration", 0) / 1e9,
        eval_s=metrics.get("eval_duration", 0) / 1e9,
        tool_calls=tool_calls,
    )


def list_models(host: str = DEFAULT_HOST, timeout: float = 10.0) -> list[str]:
    """Return names of installed models, or [] if the server is unreachable."""
    try:
        req = urllib.request.Request(f"{host}/api/tags", method="GET")
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.load(resp)
        return [m["name"] for m in data.get("models", [])]
    except (urllib.error.URLError, TimeoutError, ConnectionError):
        return []
