# Task dataset

Each task is one `.json` file. Directory = category. Add a task by dropping a
new file in — the harness discovers them recursively.

## What the tasks measure

The dataset is built around the skills a **local coding agent** actually needs,
not trivia. Categories:

| Category | Skill under test | Why it matters for a coding agent |
|---|---|---|
| `coding` | Write correct code from a spec | The core job. Verified by executing hidden tests. |
| `bugfix` | Read broken code, find and fix the defect | Agents spend more time fixing than greenfielding. |
| `refactor` | Restructure code without changing behavior | Extract/rename/dedup while keeping tests green. |
| `tool_use` | Emit a well-formed tool call | An agent that can't call tools reliably can't act. |
| `instruction` | Follow strict output format | Agent scaffolds parse model output — format drift breaks them. |
| `test_writing` | Write tests that catch bugs | Scored against a correct impl (must pass) and several mutants (each must be caught). |
| `code_reading` | Trace code precisely without running it | Agents must predict behavior before editing; small slips compound. |

## Task schema

```jsonc
{
  "category": "coding",           // grouping (usually matches the folder)
  "title": "Human-readable name",
  "system": "optional system prompt",
  "prompt": "the instruction sent to the model",
  "tools": [ /* optional Ollama tool schemas, for tool_use tasks */ ],
  "options": { "temperature": 0 }, // optional Ollama options (default: temp 0)
  "check": { ... }                 // how correctness is decided (see below)
}
```

## Check types

| type | Verifies by | Fields |
|---|---|---|
| `code_test` | Extracting the last code block, appending `test`, running it; **exit 0 = pass** | `test`, optional `timeout` |
| `code_stdout` | Running the extracted program and matching stdout exactly | `expected_stdout`, optional `timeout` |
| `json_equals` | Parsing the response as one JSON object equal to `expected` (key order ignored) | `expected` |
| `tool_call` | Checking the model called `function` with matching `args` | `function`, optional `args` |
| `contains` | Response contains every string in `all_of` (case-insensitive) | `all_of` |

## Safety

`code_test` / `code_stdout` execute model-generated code in a temp dir with a
timeout. It is **not** a real sandbox — only run tasks you trust on a machine
you're comfortable executing arbitrary code on.

## Ideas for expanding the dataset

To make this a stronger signal for agentic dev work, add tasks that exercise:

- **Multi-file edits** — give a small repo snapshot in the prompt, ask for a diff.
- **Long context** — paste a 2–5K line file and ask a question about it (stresses KV cache + retrieval).
- **Test-writing** — give a function, ask for tests, then run them against a known-good and a known-buggy impl.
- **Regression repro** — describe a failing behavior, verify the fix passes a new test.
- **Refusal / safety format** — ensure the model stays in the expected protocol.
- **Language coverage** — the runner is Python-centric today; add JS/Go tasks by
  swapping the interpreter in `evaluator._run_python` (generalize to `_run(cmd, ...)`).
