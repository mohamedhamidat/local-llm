# Candidate scouting report — 2026-08-03

Baseline: `qwen3-coder:30b` (~50.3% SWE-bench Verified, ~18-19 GB, 67.0 tok/s / 1.40s TTFT on
this machine). Still champion — no candidate has been pulled and benchmarked since the
2026-07-03 three-way run. See `baseline.md`.

Carried-over, still-untested queue (unchanged this week, not re-litigated below):
**Qwen3.6-35B-A3B** (73.4% SWE-bench Verified, official Ollama, no known macOS bug — still the
top first-pull), **Qwen3.6-27B** dense (~77% SWE-bench, expected speed hit), **North Mini Code
1.0** (67.6% SWE-bench, native MLX build), and **Nemotron-Cascade-2-30B-A3B**. Those remain the
queue to work through; see `candidates-2026-07-27.md`, `-07-20.md`, and `-07-13.md`.

## Headline: no new fit-able model this week — and last week's Laguna XS 2.1 promotion was premature; the macOS/Metal empty-output bug is still open, so it moves back out of "test now"

Nothing genuinely new and fit-able released between 2026-07-27 and today. The one material
development is a **correction to last week's report**, not a new model.

Last week's headline promoted **Poolside Laguna XS 2.1** from stretch tier to "recommended to test
now," on the claim that the macOS/Metal empty-output bug had been fixed upstream and shipped in
Ollama 0.32.0. Checking the authoritative sources this week, that claim does not hold up:

- The **official Ollama library page** (`ollama.com/library/laguna-xs-2.1`, updated "2 weeks ago")
  still carries the banner *"We are currently investigating an issue using Laguna XS 2.1 on
  macOS"* and, in the Ollama usage section: *"macOS (Metal) users: Chat (`ollama run` /
  `/api/chat`) works as expected on Linux/CUDA. On macOS/Metal it may currently return empty
  output; the root cause is not yet fully understood and we're investigating it with the Ollama
  team. On a Mac, use a Linux/CUDA host, or the `/api/generate` endpoint with `"raw": true`."*
  As of today the bug is **still open**, root cause still unknown per Poolside.
- The only relevant Ollama change since last week is **v0.32.5 (released 27 Jul)**, whose entire
  changelog is: *"Fixed an MLX Metal bug that could reduce output quality for NVFP4 models,
  particularly Laguna."* That addresses **output quality on the NVFP4/MLX path**, not the
  **empty-output blocker on the default `q4_K_M` chat path** that `benchmark/run.py` drives. The
  earlier v0.32.4-rc0 added "Laguna MLX support." Neither closes the `/api/chat` empty-output bug.

Net effect: `benchmark/run.py` talks to the standard chat endpoint, which is exactly the path
still documented as returning empty output on Apple Silicon. So Laguna XS 2.1 is **not testable
through the harness as-is on this M4 Pro** — it drops back from "recommended to test now" to
blocked-on-macOS (see Stretch tier for the only two ways to exercise it today). This corrects last
week's optimism; treat "the Metal fix shipped" as **not yet true** for the chat path we use.

Because of that, the queue's real first pick is unchanged and unaffected: **Qwen3.6-35B-A3B** has
no infra dependency and no known macOS bug. Its numbers are also now corroborated by an
independent-ish third-party table (Poolside's own comparison chart on the Laguna page lists it at
73.4% SWE-bench Verified / 67.2% Multilingual / 49.5% SWE-bench Pro / 51.5% Terminal-Bench 2.0),
which lines up with the vendor figure we already had. It remains the correct first `ollama pull`.

## Recommended to test now

### 1. Qwen3.6-35B-A3B — unchanged top pick; no infra dependency, numbers now third-party-corroborated

- Qwen (Alibaba), 35B total / ~3B active MoE, Apache-2.0, official Ollama build, 256K context.
  Same 3B-active MoE class as the champion, so it should sit near `qwen3-coder:30b` on speed
  rather than carry a dense-model penalty (architectural inference — no measured M4 Pro tok/s
  found yet).
- **73.4% SWE-bench Verified, 67.2% SWE-bench Multilingual, 49.5% SWE-bench Pro, 51.5%
  Terminal-Bench 2.0.** The 73.4% Verified figure is vendor-published by Qwen *and* independently
  reproduced in Poolside's comparison table on the Laguna XS 2.1 model card, which strengthens it
  from single-vendor to cross-referenced. Well above the champion's ~50.3%.
- Memory: MoE at ~3B active, expected ~19-22 GB at the default 4-bit tag — comfortably inside the
  daily-driver budget. Ollama also carries coding-specific tags
  (`qwen3.6:35b-a3b-coding-mxfp8`, `qwen3.6:35b-a3b-coding-nvfp4`) alongside the default.
- **Risk/caveat:** no independent agentic-loop write-up on Apple Silicon found; the published
  numbers are single-attempt-style vendor benchmarks, not a Codex-CLI/Claude-Code loop. And as
  always, this repo's 7-task harness is saturated (see below), so expect a 7/7 correctness tie —
  the real signal will be tok/s + TTFT plus a manual agentic spot-check.

```bash
ollama pull qwen3.6:35b-a3b
cd benchmark
python3 run.py --models qwen3.6:35b-a3b,qwen3-coder:30b
```

## Stretch tier

### Poolside Laguna XS 2.1 — good agentic profile, but still blocked on macOS/Metal via the harness path

- 33B total / 3B active MoE (256 experts + 1 shared), OpenMDW-1.1, 262K context, native
  interleaved reasoning + tool-calling. Ollama sizes confirmed on the library page:
  `q4_K_M` = 20 GB (default), `q8_0` = 36 GB, `bf16` = 67 GB. The 20 GB Q4 build fits the
  daily-driver budget cleanly.
- **70.9% SWE-bench Verified, 63.1% Multilingual, 47.6% SWE-bench Pro, 37.5% Terminal-Bench 2.0**
  — vendor-published (Poolside), but under a *real agentic-loop* harness (Laude Institute Harbor +
  their `pool` agent, sandboxed, 500-step cap, pass@1 averaged over 2-5 attempts). Below
  Qwen3.6-35B-A3B on every one of these axes per Poolside's own table, so it was never the first
  pull anyway.
- **Why it's stretch, not "test now":** the macOS/Metal empty-output bug is **still open** (Ollama
  library page + Poolside README, root cause unknown). The v0.32.5 fix (27 Jul) only improved
  NVFP4/MLX output *quality*, not the `/api/chat` empty-output blocker that `run.py` hits. Two ways
  to exercise it today, both outside the standard harness path:
  1. `/api/generate` with `"raw": true` (bypasses the broken chat template path) — would need a
     one-off script, not `run.py` as written.
  2. the MLX route (`ollama ... ` with the MLX build / `mlx-lm`), which Poolside now recommends
     "for the best experience on your local machine."
  Until the chat-path bug is actually closed upstream, leave it parked here and re-check weekly.
  A smoke test (`ollama run laguna-xs-2.1 "write a python function that reverses a string"`) is the
  fastest way to know if a future Ollama release has fixed it — if that prints real output, promote
  it back to "test now."

## Not recommended right now

### New/updated this week but too large for 48 GB
- **Kimi K2.6 (Moonshot)** — long-context agentic coding MoE, ~1T total / ~32B active, 256K
  context. Even at 4-bit the weights are hundreds of GB; server-class, not a 48 GB candidate.
- **GLM-5.2 (Z.ai)** — currently the #1 open-weights model on the Artificial Analysis Intelligence
  Index (MIT license), but 744B-class; frontier/cloud scale, no fitting small variant.
- **Kimi K3 (2.8T), MAI-Code-1-Flash (137B), MiniMax M3 (428B), DeepSeek V4/V4.5, Mistral Small 4
  (119B)** — all unchanged from prior weeks: frontier/cloud-scale with no fitting small variant.
  See `candidates-2026-07-27.md` and earlier for full write-ups.

### Surfaced but unverifiable this week
- **Qwen3-Coder-Next** — appeared in this week's searches described as a small hybrid/MoE coder
  (~3B active) with ~70% SWE-bench and an `ollama pull qwen3-coder-next` command. **Not carried as
  a recommendation:** the secondary sources conflict badly on the basics (one says 80B MoE, another
  says 30B/480B tags) and place its release in **February 2026** — i.e. *not new since the last
  report*, and old enough that it would already have surfaced in earlier weeks if the Ollama build
  were real and fit-able. Treat as "verify the Ollama tag and size directly before spending
  bandwidth"; do not queue on the strength of these blog posts alone.

## Suggested next step

Unchanged from the standing queue, because the only "new" item this week was a correction that
*removes* a candidate rather than adding one. Pull the top of the queue and run it head-to-head
against the champion:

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

- [laguna-xs-2.1 — Ollama library (macOS/Metal empty-output warning still present)](https://ollama.com/library/laguna-xs-2.1)
- [Release v0.32.5 — ollama/ollama (NVFP4 MLX Metal quality fix, 27 Jul 2026)](https://github.com/ollama/ollama/releases/tag/v0.32.5)
- [Release v0.32.4-rc0: add Laguna MLX support — ollama/ollama](https://github.com/ollama/ollama/releases/tag/v0.32.4-rc0)
- [poolside/Laguna-XS-2.1 — Hugging Face](https://huggingface.co/poolside/Laguna-XS-2.1)
- [Qwen3.6-35B-A3B: 73.4% SWE-Bench, Runs Locally — BuildFastWithAI](https://www.buildfastwithai.com/blogs/qwen3-6-35b-a3b-review)
- [qwen3.6:35b-a3b-coding-nvfp4 — Ollama library](https://ollama.com/library/qwen3.6:35b-a3b-coding-nvfp4)
- [Best Open Source LLMs (August 2026) — Thunder Compute](https://www.thundercompute.com/blog/best-open-source-llms)
- [Leveling Up: Self-Hosted Coding LLMs in August 2026 — DEV](https://dev.to/lightningdev123/leveling-up-the-current-state-of-self-hosted-coding-llms-in-august-2026-1pfb)
- [AI Updates Today (August 2026) — llm-stats](https://llm-stats.com/llm-updates)
- [Aider-Polyglot Leaderboard — llm-stats](https://llm-stats.com/benchmarks/aider-polyglot)
- [Qwen3-Coder-Next (unverified this week) — Local AI Master](https://localaimaster.com/models/qwen-3-coder-next)
