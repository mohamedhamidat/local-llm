# Candidate scouting report — 2026-08-10

Baseline: `qwen3-coder:30b` (~50.3% SWE-bench Verified, ~18-19 GB, 67.0 tok/s / 1.40s TTFT on
this machine). Still champion — no candidate has been pulled and benchmarked since the
2026-07-03 three-way run. See `baseline.md`.

Carried-over, still-untested queue (unchanged this week, not re-litigated below):
**Qwen3.6-35B-A3B** (73.4% SWE-bench Verified, official Ollama, no known macOS bug — still the
top first-pull), **Qwen3.6-27B** dense (~77% SWE-bench, expected speed hit), **North Mini Code
1.0** (67.6% SWE-bench, native MLX build), and **Nemotron-Cascade-2-30B-A3B**. Those remain the
queue to work through; see `candidates-2026-08-03.md`, `-07-27.md`, `-07-20.md`, and `-07-13.md`.

## Headline: no new *fit-able* model this week; the one genuinely new release (Laguna S 2.1) is 75–96 GB and over the ceiling, and the Laguna XS 2.1 macOS bug is **still open** (a second AI-summary claim that it was "fixed" did not survive checking the source)

Only one genuinely new model surfaced since the 2026-08-03 report — **Laguna S 2.1**, the larger
sibling of Laguna XS 2.1 — and it is far too large for this 48 GB machine (see Not recommended).
Nothing new and fit-able landed. The queue's first pick is therefore unchanged:
**Qwen3.6-35B-A3B** remains the correct first `ollama pull`, with no infra dependency and no known
macOS bug.

One important correction, mirroring last week's Laguna theme: a web-search summary this week again
asserted that "the Laguna XS 2.1 macOS/Metal empty-output bug has been fixed in an August Ollama
update." That claim **does not hold up against the authoritative source**. As of today the official
Ollama library page (`ollama.com/library/laguna-xs-2.1`, "Updated 2 weeks ago") still carries the
banner *"We are currently investigating an issue using Laguna XS 2.1 on macOS"*, and the README
still states verbatim: *"macOS (Metal) users: … On macOS/Metal it may currently return empty
output; the root cause is not yet fully understood and we're investigating it with the Ollama
team."* The **Ollama v0.32.6 changelog (4 Aug 2026)** — the only release since last week — lists
kimi-k3 cloud-tag handling, TUI fixes, temporary removal of experimental image generation, and
generic "updated the MLX and llama.cpp engines"; it contains **no Laguna Metal empty-output fix**.
So Laguna XS 2.1 stays blocked on the standard chat path that `benchmark/run.py` drives, exactly as
last week — it stays in stretch tier, do not queue it through `run.py`.

## Recommended to test now

### 1. Qwen3.6-35B-A3B — unchanged top pick; no infra dependency, numbers cross-referenced, now with some informal M-series speed data

- Qwen (Alibaba), 35B total / ~3B active MoE, Apache-2.0, official Ollama build, 256K context.
  Same 3B-active MoE class as the champion, so it should sit near `qwen3-coder:30b` on speed rather
  than carry a dense-model penalty.
- **73.4% SWE-bench Verified, 67.2% SWE-bench Multilingual, 49.5% SWE-bench Pro, 51.5%
  Terminal-Bench 2.0.** Vendor-published by Qwen *and* reproduced in Poolside's comparison table on
  the Laguna XS 2.1 model card (re-verified on the live page this week — the table still lists
  Qwen3.6-35B-A3B at exactly these figures, and it out-scores Laguna XS 2.1 on every axis). Well
  above the champion's ~50.3%.
- Memory: MoE at ~3B active, expected ~19–22 GB at the default 4-bit tag — comfortably inside the
  daily-driver budget. Ollama also carries coding-specific tags (`qwen3.6:35b-a3b-coding-mxfp8`,
  `qwen3.6:35b-a3b-coding-nvfp4`) alongside the default.
- **New this week (informal only):** third-party blog benchmarks now report M-series speeds — ~42
  tok/s on an M4 Max/48 GB and ~32 tok/s on an M4 Pro via MLX. These are unverified single-blogger
  numbers, not from this harness, and the M4 Pro figure is MLX-path, not the default Ollama
  `q4_K_M` chat path `run.py` uses — treat as a rough sanity check that it runs at usable speed on
  this hardware class, not as a measured result. If accurate, it would generate slower than the
  champion's 67 tok/s but still comfortably interactive.
- **Risk/caveat:** still no independent agentic-loop write-up on Apple Silicon; published SWE-bench
  numbers are single-attempt-style vendor benchmarks, not a Codex-CLI/Claude-Code loop. This repo's
  7-task harness is saturated (see below), so expect a 7/7 correctness tie — the real signal will be
  measured tok/s + TTFT on this machine plus a manual agentic spot-check.

```bash
ollama pull qwen3.6:35b-a3b
cd benchmark
python3 run.py --models qwen3.6:35b-a3b,qwen3-coder:30b
```

## Stretch tier

### Poolside Laguna XS 2.1 — good agentic profile, but **still** blocked on macOS/Metal via the harness path (unchanged from last week)

- 33B total / 3B active MoE (256 experts + 1 shared), OpenMDW-1.1, 262K context, native interleaved
  reasoning + tool-calling. Ollama sizes confirmed again on the library page: `q4_K_M` = 20 GB
  (default), `q8_0` = 36 GB, `bf16` = 67 GB. The 20 GB Q4 build fits the daily-driver budget
  cleanly.
- **70.9% SWE-bench Verified, 63.1% Multilingual, 47.6% SWE-bench Pro, 37.5% Terminal-Bench 2.0** —
  vendor-published (Poolside) under a *real agentic-loop* harness (Laude Institute Harbor + their
  `pool` agent, sandboxed, 500-step cap, pass@1 over 2–5 attempts). Below Qwen3.6-35B-A3B on every
  axis per Poolside's own table, so it was never the first pull.
- **Why it's still stretch, not "test now":** the macOS/Metal empty-output bug is **still open** per
  the current Ollama library page and README (re-verified today; banner present, root cause still
  unknown). No Ollama release since last week touches it. Two ways to exercise it today, both
  outside the standard harness path: (1) `/api/generate` with `"raw": true`, needing a one-off
  script rather than `run.py`; (2) the MLX route (`laguna-xs-2.1:nvfp4` / `mlx-lm`), which Poolside
  recommends "for the best experience on your local machine." Fastest weekly check for a fix:
  `ollama run laguna-xs-2.1 "write a python function that reverses a string"` — if it prints real
  output, the upstream bug has landed and it promotes back to "test now."

## Not recommended right now

### New this week but too large for 48 GB
- **Laguna S 2.1 (Poolside)** — the genuinely new release since the last report (appeared on the
  Ollama library ~1 week ago). Larger sibling of Laguna XS 2.1: **118B total / 8B active MoE**, 256
  experts (top-10) + 1 shared, 256K context, OpenMDW-1.1. Ollama `q4_k_m` is listed at **75–96 GB**
  (the README says ~75 GB; the tag list shows 96 GB), `q8_0` = 128 GB — well over the 48 GB ceiling
  even at the smallest quant, so **not even stretch tier** on this machine. Poolside's own page puts
  the practical minimum at a 128 GB unified-memory box and measures only ~13–18 tok/s there.
  Notably its model card claims it is *"Verified on macOS (Apple Silicon, Metal) … with Ollama 0.31
  and 0.32"* and carries **no** empty-output warning — i.e. the Metal bug appears specific to the XS
  build, not the architecture — but that's academic here given the footprint. Headline number:
  70.2% Terminal-Bench 2.1 at 118B-A8B. Revisit only if the machine's memory ceiling changes.

### Unchanged from prior weeks — frontier/cloud-scale, no fitting small variant
- **Kimi K2.6 / K3 (Moonshot)**, **GLM-5.2 (Z.ai, #1 open-weights on Artificial Analysis, MIT but
  744B-class)**, **MAI-Code-1-Flash (137B)**, **MiniMax M3 (428B)**, **DeepSeek V4/V4.5**,
  **Mistral Small 4 (119B)** — all still too large for 48 GB. See `candidates-2026-07-27.md` and
  earlier for full write-ups. (Ollama v0.32.6 added a `kimi-k3:cloud` convenience tag, but that is
  cloud-only inference, not a local weight that fits here.)

### Surfaced but unverifiable (carried, not re-investigated)
- **Qwen3-Coder-Next** — same status as last week: secondary sources conflict on the basics
  (80B MoE vs 30B/480B tags) and place its release back in February 2026, i.e. not new. Verify the
  Ollama tag and size directly before spending bandwidth; do not queue on blog posts alone.

## Suggested next step

Unchanged from the standing queue — the only new item this week (Laguna S 2.1) is over the memory
ceiling, so nothing is added. Pull the top of the queue and run it head-to-head against the
champion:

```bash
ollama pull qwen3.6:35b-a3b
cd benchmark
python3 run.py --models qwen3.6:35b-a3b,qwen3-coder:30b
```

Do **not** spend a cycle on Laguna XS 2.1 through `run.py` yet — on this M4 Pro the standard chat
path still returns empty output per the current Ollama library page. Before ever queuing it, run
the one-line smoke test above; only if it prints real output has the upstream bug actually landed.

As always: the local harness is still saturated at 7/7 for every installed model (`baseline.md`),
so expect any candidate to tie on correctness and separate only on speed (tok/s, TTFT) until the
task set gets harder (`benchmark/tasks/README.md`). For an agentic-first model like Qwen3.6, a
manual tool-calling spot-check under Codex CLI / Claude Code is worth more than the 7-task pass
rate.

## Sources

- [laguna-xs-2.1 — Ollama library (macOS/Metal empty-output warning still present, re-verified 2026-08-10)](https://ollama.com/library/laguna-xs-2.1)
- [laguna-s-2.1 — Ollama library (new 118B-A8B, 75–96 GB Q4, over ceiling)](https://ollama.com/library/laguna-s-2.1)
- [Release v0.32.6 — ollama/ollama (4 Aug 2026; no Laguna Metal fix)](https://github.com/ollama/ollama/releases/tag/v0.32.6)
- [Ollama release notes / changelog — Releasebot](https://releasebot.io/updates/ollama)
- [Qwen/Qwen3.6-35B-A3B — Hugging Face](https://huggingface.co/Qwen/Qwen3.6-35B-A3B)
- [Qwen3.6-35B-A3B: 73.4% SWE-Bench, Runs Locally — BuildFastWithAI](https://www.buildfastwithai.com/blogs/qwen3-6-35b-a3b-review)
- [Qwen 3.6-35B-A3B on M4 Max: 42 tokens/sec — LLMCheck (informal)](https://llmcheck.net/models/qwen-36-35b-a3b-on-m4-max/)
- [Best Ollama Models (August 2026) — Morph](https://www.morphllm.com/best-ollama-models)
- [Leveling Up: Self-Hosted Coding LLMs in August 2026 — DEV](https://dev.to/lightningdev123/leveling-up-the-current-state-of-self-hosted-coding-llms-in-august-2026-1pfb)
- [Best Open Source LLMs (August 2026) — Thunder Compute](https://www.thundercompute.com/blog/best-open-source-llms)
