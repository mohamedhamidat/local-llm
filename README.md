# local-llm

Workspace dedicated to running and evaluating local LLMs via [Ollama](https://ollama.com).

**What this repo is for:** use local models as **coding agents** (autonomous dev
assistants) and have a repeatable, hardware-aware way to measure how good each
model actually is at that job — correctness, latency, throughput, and tool-use.

Models come and go, so nothing here is pinned to a specific one. Point the
[benchmark](#benchmark) at whatever you have installed (`ollama list`) and it
records the models and machine it ran on into every report.

## Benchmark

See [`benchmark/`](./benchmark/) — a zero-dependency harness that runs a set of
coding tasks against one or more Ollama models and measures:

- **Correctness** — generated code is executed against hidden tests (pass@1)
- **Latency** — time-to-first-token and total wall time
- **Throughput** — tokens/second (prompt eval + generation)
- **Tool-use fidelity** — does the model emit valid tool-call JSON when asked

Each run produces a **rendered HTML report** (leaderboard, category matrix,
per-task detail) plus markdown and JSON, and auto-captures the current system
spec so results stay honest if you change hardware.

Quick start:

```bash
cd benchmark
python3 run.py                       # all installed models, all tasks
python3 run.py --models <model-a>,<model-b>   # or pick specific ones
# → writes + opens results/report-<timestamp>.html
```

## Layout

```
local-llm/
├── README.md            # this file
├── benchmark/           # model evaluation harness
│   ├── run.py           # CLI entrypoint
│   ├── tasks/           # task dataset (one JSON file per task)
│   └── results/         # run outputs (committed as a result history)
└── models/              # notes / Modelfiles for custom models (optional)
```
