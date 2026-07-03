# Local LLM coding benchmark

A zero-dependency harness that runs a set of coding-agent tasks against your
local Ollama models and reports **correctness + speed** side by side.

## Requirements

- Ollama running locally (`ollama serve`, default port 11434)
- Python 3.9+ (stdlib only — no `pip install` needed)

## Run

```bash
cd benchmark

python3 run.py                                     # all installed models, all tasks
python3 run.py --models qwen3-coder:30b            # one model
python3 run.py --models qwen3-coder:30b,gemma4:e4b # compare two
python3 run.py --category bugfix                   # only bugfix tasks
python3 run.py --repeat 3                          # run each task 3× (variance)
```

Outputs land in `results/` (all three share a timestamp):
- `report-<timestamp>.html` — **rendered report**: system spec, leaderboard with pass-rate bars, category matrix, per-task detail. Self-contained (inline CSS, no assets) — open it directly or share it. Opens automatically on macOS via the printed `open` command.
- `report-<timestamp>.md` — same content in markdown
- `run-<timestamp>.json` — raw per-task metrics + verdicts + captured system spec

## System spec

Every run auto-detects the current machine (chip, cores, memory, OS, Ollama +
Python versions) via `sysinfo.py` and embeds it in all three outputs. **If you
change hardware, the reports track it automatically** — no manual edits. Preview
what will be captured:

```bash
python3 sysinfo.py
```

## What gets measured

For every (model, task) pair:

| Metric | Meaning | Source |
|---|---|---|
| **passed** | Did the output satisfy the task's check? | evaluator (runs tests / matches output) |
| **ttft_s** | Time to first token — agent responsiveness | client-measured via streaming |
| **tokens_per_s** | Generation throughput | Ollama `eval_count / eval_duration` |
| **total_s** | End-to-end wall time | client-measured |
| **prompt/eval_tokens** | Input + output token counts | Ollama server |

Correctness is the headline; latency and throughput tell you whether a model is
*usable* as an interactive agent on this hardware, not just accurate.

## How it works

```
run.py ──► runner.run_task ──► ollama_client.chat  (streamed, timed)
                    │
                    └────────► evaluator.evaluate  (executes code / checks tool calls)
report.py ◄── aggregates verdicts + metrics into markdown
```

- `ollama_client.py` — streamed `/api/chat` calls; captures TTFT and server metrics
- `runner.py` — loads tasks, sends prompts, applies the checker
- `evaluator.py` — the checkers (`code_test`, `code_stdout`, `json_equals`, `tool_call`, `contains`)
- `sysinfo.py` — detects the current machine/Ollama environment
- `report.py` — markdown leaderboard + breakdowns
- `html_report.py` — self-contained HTML report

## Adding tasks

Drop a JSON file into `tasks/<category>/`. See [`tasks/README.md`](./tasks/README.md)
for the schema and check types.
