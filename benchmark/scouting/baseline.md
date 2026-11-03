# Baseline — current champion

Snapshot date: 2026-11-03 (updated after the Flint and Ornith runs)
Machine: Apple M4 Pro (14 cores), 48GB unified memory, macOS 27.2, Ollama 0.40.14

## Champion

`qwen3-coder:30b` remains the daily-driver champion for the coding-agent use case on this
machine. Every candidate benchmarked so far ties it on correctness and loses on wall time per
task. The 2026-11-03 candidates (Recursive Flint, Ornith-1.5) both reason before answering,
which costs 2-3x the wall time on the 12-task suite and 10-50x on harder tasks.

| Model | Total params | Active params | Quant | Approx. memory | Local harness pass rate | Avg TTFT | Avg tok/s | Avg total | Status |
|---|---|---|---|---|---|---|---|---|---|
| `qwen3-coder:30b` | 30.5B (MoE) | ~3.3B | Q4_K_M | ~18 GB | 12/12 (100%) | 0.85s | 68.5 | 2.3s | **champion** |
| `flint:latest` | 39.8B (MoE) | ~2.5B | NVFP4 | ~22 GB | 12/12 (100%) | 5.63s | 101.1 | 6.1s | installed, not adopted |
| `ornith-1.5:35b` | 34.7B (MoE) | ~3B | Q4 | ~22 GB | 12/12 (100%) | 5.09s | 57.9 | 6.4s | installed, not adopted |
| `devstral-small-2:24b` | 24B (dense) | 24B | Q4_K_M | ~15 GB | 7/7 (100%)* | 2.69s | 15.4 | — | installed, not adopted |
| `glm-4.7-flash:latest` | 31B (MoE) | ~3B | Q4 | ~19 GB | 7/7 (100%)* | 16.87s | 48.0 | — | installed, not adopted |
| `muse-glimmer:30b-mlx` | — | — | MLX | ~21 GB | 7/7 (100%)* | 26.54s | 25.0 | 26.2s | installed, not adopted |

\* Older 7-task suite, older Ollama; not directly comparable with the 12-task rows.

Sources: `benchmark/results/report-20261103-120809.md` (Flint),
`benchmark/results/report-20261103-131436.md` (Ornith), `report-20260811-155301.md`,
`report-20260703-132527.md`.

Installed but never benchmarked: `qwen3.8:27b-mlx`, `qwen3.6:35b-mlx`.

## Why the 2026-11-03 candidates didn't win

- **Flint** has the fastest raw generation measured here (~101 tok/s under Ollama, vs the
  vendor's 125-131 claim on its own engine), but reasoning is always on: ~3x the output
  tokens and ~2x the wall time per task on the 12-task suite (first task excluded for model
  load: 3.4s vs 1.7s). On a trial of five harder tasks it took 1-1.7 min per task vs
  qwen3-coder's 1-12s.
- **Ornith-1.5** is slower than the champion on generation (58 vs 64 tok/s in the same run)
  *and* reasons first, so it loses on every speed metric. On the harder-task trial one task
  ran for over 4.5 min before the trial was stopped.
- **qwen3-coder:30b** answers immediately (~0.2s TTFT once loaded) — still the best fit for
  interactive agent use on this hardware.

Earlier rejections: Devstral Small 2 (dense, ~15 tok/s), GLM-4.7-Flash (~17s TTFT),
Muse Glimmer (~26-40s TTFT).

## Caveat: correctness is still not separated

All candidates pass 12/12 of the suite, including the five harder tasks added in August. The
five much harder tasks added on 2026-11-03 (`regex_match`, `rate_limiter`, `slugify_tests`,
`trace_vm`, `pick_tool`) were trialled but stopped before any pass/fail verdicts were
recorded. So it is still unknown whether the reasoning models' extra time buys correctness
the champion lacks — that would matter for unattended/batch agent work, not interactive use.

## Published benchmarks for external context

Vendor/third-party numbers, not this repo's harness:

- `qwen3-coder:30b` (Qwen3-Coder-30B-A3B): ~50.3% SWE-bench Verified
- `flint` (Recursive Flint): 74.2% SWE-bench Verified (vendor)
- `ornith-1.5:35b` (Ornith-1.5-35B-A3B): 79.0% SWE-bench Verified (vendor)
- `devstral-small-2:24b`: 65.8% SWE-bench Verified (Ollama library page)
- `glm-4.7-flash:latest`: 59.2% SWE-bench Verified (vendor)

On paper every candidate out-scores the champion; on this machine none has yet shown it.
Future scouting should weigh time-per-task (including reasoning overhead), not just tok/s.
