"""Load tasks and run them against models, collecting metrics + verdicts."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import evaluator
import ollama_client


@dataclass
class TaskResult:
    task_id: str
    category: str
    model: str
    passed: bool
    detail: str
    ttft_s: float | None
    total_s: float
    tokens_per_s: float
    prompt_tokens: int
    eval_tokens: int
    error: str | None


def load_tasks(tasks_dir: Path) -> list[dict[str, Any]]:
    tasks = []
    for path in sorted(tasks_dir.rglob("*.json")):
        task = json.loads(path.read_text())
        task["id"] = task.get("id", path.stem)
        tasks.append(task)
    return tasks


def run_task(task: dict[str, Any], model: str, host: str) -> TaskResult:
    messages = [{"role": "user", "content": task["prompt"]}]
    if task.get("system"):
        messages.insert(0, {"role": "system", "content": task["system"]})

    res = ollama_client.chat(
        model, messages,
        host=host,
        tools=task.get("tools"),
        options=task.get("options", {"temperature": 0}),
    )

    if res.error:
        return TaskResult(task["id"], task.get("category", "?"), model, False,
                          f"request error: {res.error}", res.ttft_s, res.total_s,
                          0.0, 0, 0, res.error)

    verdict = evaluator.evaluate(task["check"], res.text, res.tool_calls)
    return TaskResult(
        task_id=task["id"],
        category=task.get("category", "?"),
        model=model,
        passed=verdict.passed,
        detail=verdict.detail,
        ttft_s=res.ttft_s,
        total_s=res.total_s,
        tokens_per_s=res.tokens_per_s,
        prompt_tokens=res.prompt_tokens,
        eval_tokens=res.eval_tokens,
        error=None,
    )


def to_dict(r: TaskResult) -> dict:
    return asdict(r)
