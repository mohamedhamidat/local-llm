# Baseline — current champions

Snapshot date: 2026-07-03
Machine: Apple M4 Pro (14 cores), 48GB unified memory, macOS 26.5.1, Ollama 0.30.10

| Model | Total params | Active params | Quant | Approx. memory | Context | Local harness pass rate | Avg TTFT | Avg tok/s |
|---|---|---|---|---|---|---|---|---|
| `qwen3-coder:30b` | 30.5B (MoE) | ~3.3B | Q4_K_M | ~19 GB | 262K | 7/7 (100%) | 1.69s | 65.8 |
| `gemma4:e4b` | 8B | ~4B effective | Q4_K_M | ~5 GB | 131K | 7/7 (100%) | 10.84s | 50.0 |

Source: `benchmark/results/report-20260703-105845.md`

## Caveat: the local harness is saturated

Both installed models already pass 100% of the current 7-task suite (fizzbuzz-tier coding,
one bugfix, one refactor, one tool call, one instruction-following task). At 7/7 vs 7/7,
the suite can't currently tell "good" from "great" — it can only break ties on speed
(tok/s, TTFT). Treat any new candidate that also scores 7/7 as "not yet distinguished,"
not as "equal to the champion." See `benchmark/tasks/README.md` → "Ideas for expanding
the dataset" for how to add harder tasks that would actually separate these models.

## Published benchmarks for external context

These are vendor/third-party numbers, not this repo's harness — useful for filtering
candidates before spending download bandwidth, not as a final verdict:

- `qwen3-coder:30b` (Qwen3-Coder-30B-A3B): ~50.3% SWE-bench Verified
- `gemma4:e4b` itself has no widely published agentic benchmark; the larger sibling
  Gemma-4-26B-A4B scores 86.4% on tau2-bench tool-calling (vs Gemma 3's 6.6%), though a
  real-world agentic test found the practical quality below that headline number suggests
  (see `candidates-2026-07-03.md`)
