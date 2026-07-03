# local-llm

Workspace dedicated to running and evaluating local LLMs via [Ollama](https://ollama.com).

The goal: use local models as **coding agents** (autonomous dev assistants) and
have a repeatable way to measure how good each model actually is at that job.

## Machine

| | |
|---|---|
| Chip | Apple M4 Pro (14 cores) |
| Memory | 48 GB unified |
| OS | macOS (darwin 25.5) |
| Ollama | 0.30.10 |

With 48 GB of unified memory the practical ceiling is a single ~30B Q4 model
(~18 GB weights + KV cache) with room to spare, or two smaller models loaded at
once. Long contexts (agent transcripts, whole files) grow the KV cache fast, so
watch memory when pushing past ~32K tokens.

## Models installed

Run `ollama list` for the live list. As of last update:

| Model | Params | Quant | Context | Capabilities | Notes |
|---|---|---|---|---|---|
| `qwen3-coder:30b` | 30.5B (MoE) | Q4_K_M | 262K | completion, **tools** | Primary coding-agent model. MoE keeps it fast for its size. |
| `gemma4:e4b` | 8B | Q4_K_M | 131K | completion, tools, **vision, audio, thinking** | Small, multimodal, fast. Good for quick tasks / lower latency. |

### Everyday commands

```bash
ollama list                 # installed models
ollama ps                   # what's loaded in memory right now
ollama run qwen3-coder:30b  # interactive chat
ollama pull <model>         # download a model
ollama rm <model>           # delete a model

# HTTP API (default port 11434)
curl http://localhost:11434/api/tags        # list models
curl http://localhost:11434/api/generate -d '{"model":"gemma4:e4b","prompt":"hi","stream":false}'
```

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
python3 run.py --models qwen3-coder:30b,gemma4:e4b
# → opens results/report-<timestamp>.html
```

## Layout

```
local-llm/
├── README.md            # this file
├── benchmark/           # model evaluation harness
│   ├── run.py           # CLI entrypoint
│   ├── tasks/           # task dataset (one JSON file per task)
│   └── results/         # run outputs (gitignored)
└── models/              # notes / Modelfiles for custom models (optional)
```
