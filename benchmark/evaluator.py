"""Correctness evaluation for benchmark tasks.

Each task declares a `check` describing how to verify a model response. All code
execution happens in a throwaway temp dir with a wall-clock timeout. This runs
model-generated code locally, so only run the harness against tasks you trust.
"""

from __future__ import annotations

import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

CODE_FENCE = re.compile(r"```(?:[a-zA-Z0-9_+-]*)\n(.*?)```", re.DOTALL)


@dataclass
class Verdict:
    passed: bool
    detail: str


def extract_code(text: str) -> str:
    """Pull the last fenced code block, or the whole text if none is fenced."""
    blocks = CODE_FENCE.findall(text)
    if blocks:
        return blocks[-1].strip()
    return text.strip()


def _run_python(source: str, timeout: float) -> tuple[int, str]:
    with tempfile.TemporaryDirectory() as tmp:
        script = Path(tmp) / "candidate.py"
        script.write_text(source)
        try:
            proc = subprocess.run(
                [sys.executable, str(script)],
                capture_output=True, text=True, timeout=timeout, cwd=tmp,
            )
            return proc.returncode, (proc.stdout + proc.stderr)
        except subprocess.TimeoutExpired:
            return 124, f"timed out after {timeout}s"


def evaluate(check: dict[str, Any], result_text: str, tool_calls: list[dict]) -> Verdict:
    kind = check.get("type")

    if kind == "code_test":
        # Candidate code + appended test harness must exit 0.
        code = extract_code(result_text)
        program = code + "\n\n" + check["test"]
        rc, out = _run_python(program, check.get("timeout", 15))
        return Verdict(rc == 0, "tests passed" if rc == 0 else f"exit={rc}\n{out[-800:]}")

    if kind == "code_stdout":
        code = extract_code(result_text)
        rc, out = _run_python(code, check.get("timeout", 15))
        expected = check["expected_stdout"].strip()
        got = out.strip()
        ok = rc == 0 and got == expected
        return Verdict(ok, "stdout matched" if ok else f"exit={rc}\nexpected: {expected!r}\ngot: {got!r}")

    if kind == "tool_call":
        # Model must emit a tool call to `function` with the required args.
        want_fn = check["function"]
        want_args = check.get("args", {})
        for call in tool_calls:
            fn = call.get("function", {})
            if fn.get("name") != want_fn:
                continue
            args = fn.get("arguments", {})
            if isinstance(args, str):
                import json
                try:
                    args = json.loads(args)
                except ValueError:
                    args = {}
            missing = [k for k, v in want_args.items() if str(args.get(k)) != str(v)]
            if not missing:
                return Verdict(True, f"called {want_fn}({args})")
            return Verdict(False, f"called {want_fn} but args off: {missing} (got {args})")
        return Verdict(False, f"no tool call to {want_fn}; calls={[c.get('function',{}).get('name') for c in tool_calls]}")

    if kind == "json_equals":
        # Response must be exactly one JSON object equal to `expected` (key order
        # irrelevant). A leading/trailing code fence is tolerated but prose is not.
        import json
        raw = result_text.strip()
        fenced = CODE_FENCE.findall(raw)
        if fenced:
            raw = fenced[-1].strip()
        try:
            got = json.loads(raw)
        except ValueError as e:
            return Verdict(False, f"not valid JSON: {e}; got {raw[:200]!r}")
        ok = got == check["expected"]
        return Verdict(ok, "json matched" if ok else f"expected {check['expected']}, got {got}")

    if kind == "contains":
        text = result_text.lower()
        missing = [s for s in check["all_of"] if s.lower() not in text]
        return Verdict(not missing, "all substrings present" if not missing else f"missing: {missing}")

    return Verdict(False, f"unknown check type: {kind}")
