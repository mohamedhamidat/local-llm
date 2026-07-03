# Baseline — current champion

Snapshot date: 2026-07-03 (updated after the three-way candidate run)
Machine: Apple M4 Pro (14 cores), 48GB unified memory, macOS 26.5.1, Ollama 0.30.10

## Champion

`qwen3-coder:30b` remains the daily-driver champion for the coding-agent use case on this
machine. The two 2026-07-03 scouting candidates (Devstral Small 2, GLM-4.7-Flash) were
pulled and benchmarked but **did not displace it** — they tie on correctness (the harness
is saturated, see below) and lose decisively on speed.

| Model | Total params | Active params | Quant | Approx. memory | Context | Local harness pass rate | Avg TTFT | Avg tok/s | Status |
|---|---|---|---|---|---|---|---|---|---|
| `qwen3-coder:30b` | 30.5B (MoE) | ~3.3B | Q4_K_M | ~18 GB | 262K | 7/7 (100%) | 1.40s | 67.0 | **champion** |
| `devstral-small-2:24b` | 24B (dense) | 24B | Q4_K_M | ~15 GB | 384K | 7/7 (100%) | 2.69s | 15.4 | installed, not adopted |
| `glm-4.7-flash:latest` | 31B (MoE) | ~3B | Q4 | ~19 GB | — | 7/7 (100%) | 16.87s | 48.0 | installed, not adopted |

Source: `benchmark/results/report-20260703-132527.md`

`gemma4:e4b` was removed on 2026-07-03 — it under-performed and is no longer installed.

## Why the candidates didn't win

- **Devstral Small 2** delivers on quality but generates at only ~15 tok/s (the dense-24B
  penalty on Apple Silicon vs qwen3-coder's MoE). Fine for unattended/batch agentic use,
  painful for interactive work.
- **GLM-4.7-Flash** has a ~17s average time-to-first-token — a dealbreaker for interactive
  coding even though its throughput (48 tok/s) is respectable once it starts.
- **qwen3-coder:30b** wins TTFT (1.4s) and throughput (67 tok/s) outright; its MoE (3B
  active) is the best fit for this hardware.

## Caveat: the local harness is saturated

All three installed models pass 100% of the current 7-task suite (fizzbuzz-tier coding,
one bugfix, one refactor, one tool call, one instruction-following task). At 7/7 vs 7/7 vs
7/7, the suite can't tell "good" from "great" — it can only break ties on speed (tok/s,
TTFT). Treat any candidate that also scores 7/7 as "not yet distinguished," not as "equal
to the champion." The speed win above is real; the correctness tie is **not** evidence the
models are equally smart. Devstral's and GLM's published SWE-bench numbers (below) are
well above qwen3-coder's, so a harder task set could plausibly flip the ranking on quality.
See `benchmark/tasks/README.md` → "Ideas for expanding the dataset" for the harder tasks
that would actually separate these models.

## Published benchmarks for external context

These are vendor/third-party numbers, not this repo's harness — useful for filtering
candidates before spending download bandwidth, not as a final verdict:

- `qwen3-coder:30b` (Qwen3-Coder-30B-A3B): ~50.3% SWE-bench Verified
- `devstral-small-2:24b` (Devstral Small 2): 65.8% SWE-bench Verified (Ollama library
  page; the 2026-07-03 candidates report cited 68% from Mistral)
- `glm-4.7-flash:latest` (GLM-4.7-Flash): 59.2% SWE-bench Verified (vendor-published, no
  independent agentic-loop write-up found yet)

On paper both candidates out-score the champion on SWE-bench; this repo's harness just
can't confirm or deny that yet.
