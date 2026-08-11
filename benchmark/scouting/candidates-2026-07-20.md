# Candidate scouting report — 2026-07-20

Baseline: `qwen3-coder:30b` (~50.3% SWE-bench Verified, ~18-19 GB, 67.0 tok/s / 1.40s TTFT on
this machine). Still champion — no candidate has been pulled and benchmarked since the
2026-07-03 three-way run. See `baseline.md`.

Carried-over, still-untested recommendations from prior weeks (unchanged this week, not
re-litigated below): **Qwen3.6-35B-A3B** (2026-07-13 top pick, 73.4% SWE-bench Verified,
official Ollama, no known macOS bug), **Qwen3.6-27B** dense (77.2% SWE-bench, expected
speed hit), and **Nemotron-Cascade-2-30B-A3B** (2026-07-06 pick). Those remain the queue to
work through; see `candidates-2026-07-13.md`.

## Headline: two genuinely new same-class MoEs surfaced — one is blocked by a macOS bug, the other is testable today but ranks below the already-queued Qwen3.6

Two open-weight coding MoEs in the champion's exact footprint/architecture class turned up
this week that prior scouting missed: **Poolside Laguna XS 2.1** (released 2026-07-02) and
**Cohere North Mini Code 1.0** (released June 2026). Both are 30-33B-total / 3B-active MoEs —
same class as `qwen3-coder:30b`, so neither should carry the dense-model speed penalty that
sank Devstral Small 2.

The catch: Laguna XS 2.1, the more impressive of the two on paper, has a **confirmed
macOS/Metal bug** — its own Ollama page carries a standing "we are investigating an issue
using Laguna XS 2.1 on macOS" banner, and the readme states chat (`ollama run` / `/api/chat`)
"may currently return empty output" on Metal. Since `benchmark/run.py` drives models through
the chat path, this is a hard blocker for testing it on *this exact machine* right now. It's
the most interesting new release but not ready-to-test-today here.

North Mini Code 1.0 has no such macOS caveat and is genuinely testable today, but its
SWE-bench Verified (67.6%) sits below both Laguna (70.9%) and the already-queued
Qwen3.6-35B-A3B (73.4%), so it doesn't change the top of the queue. Net: nothing new
displaces last week's Qwen3.6-35B-A3B as the thing to test first.

## Recommended to test now

### 1. North Mini Code 1.0 (Cohere) — new, same MoE class as the champion, no macOS caveat

- Cohere, 30B total / 3B active MoE (128 experts, 8 active), Apache 2.0, released June 2026
  (a gap in prior scouting, not a this-week release), 256K context
- **67.6% SWE-bench Verified**, 40.2% SWE-bench Pro, ~36 Terminal-Bench v2 — all
  vendor-published (Cohere); well above `qwen3-coder:30b`'s 50.3%, below Qwen3.6-35B-A3B
  (73.4%) and Laguna XS 2.1 (70.9%). Artificial Analysis Coding Index 33.4 — independently
  ranked ahead of GLM-4.7-Flash and just behind Qwen3.6-35B-A3B (partial independent
  corroboration, though not an agentic-loop write-up)
- Architecture matches the champion (3B active MoE), so it should sit near
  `qwen3-coder:30b`'s speed rather than Devstral's — but that's an inference from the
  architecture class, not a measured Apple Silicon number
- Official Ollama build (`ollama pull north-mini-code-1.0`), footprint confirmed on the
  Ollama page: `q4_K_M` = **19 GB**, `q8_0` = 32 GB, `bf16` = 61 GB — the Q4 default sits
  comfortably inside the 32-38 GB daily-driver budget. Notably it also ships **native MLX
  builds** (`mlx-nvfp4` 20 GB, `mlx-mxfp8` 31 GB), i.e. quants Ollama's Apple-Silicon MLX
  backend reads directly — the best available compatibility signal for this hardware, and a
  point in its favour over candidates with only generic GGUFs
- Encouragingly, Cohere trained it across multiple agent harnesses (SWE-Agent, mini-SWE-agent,
  OpenCode, Terminus 2) rather than one scaffold, and ships Ollama launch presets for Claude
  Code / Codex / OpenCode — tool-use robustness is an explicit design goal (this repo's #2
  priority)
- Risk: SWE-bench numbers are vendor-published, no independent agentic-loop (Codex CLI /
  Claude Code / Cline) write-up found; no Apple-Silicon-specific speed report found either.
  On paper it's a smaller quality edge over the champion than the Qwen3.6 pair, so if only
  one MoE gets tested this cycle, Qwen3.6-35B-A3B is still the better use of bandwidth — but
  the native MLX build makes North Mini Code the lower-risk *ready-today* run of the two.

## Stretch tier

### Poolside Laguna XS 2.1 — best new agentic-coding profile, but blocked by a macOS/Metal bug on this machine

- Poolside, 33B total / 3B active MoE (256 experts + 1 shared), OpenMDW-1.1 license,
  released 2026-07-02, 262K context, native interleaved reasoning + tool-calling
- **70.9% SWE-bench Verified, 63.1% SWE-bench Multilingual, 47.6% SWE-bench Pro,
  37.5% Terminal-Bench 2.0** — vendor-published (Poolside), run under their own `pool`
  agent harness (Laude Institute Harbor framework, sandboxed, 500-step cap). This is a
  real agentic-loop methodology, not a single-turn number — a plus — but it's still the
  vendor's own harness, not independent
- Explicitly built for agentic coding and long-horizon work; ships Ollama launch presets
  for Claude Code, Codex, OpenCode, and its own `pool` agent — tool-use is a first-class
  design goal (this repo's #2 priority)
- Official Ollama build, `laguna-xs-2.1:q4_K_M` ≈ 20 GB (256K ctx), q8_0 ≈ 36 GB, bf16 ≈
  67 GB — the Q4 default fits the daily-driver budget cleanly
- **Blocker (why it's stretch tier, not "recommended now"):** confirmed macOS/Metal issue.
  The Ollama page carries a standing "investigating an issue using Laguna XS 2.1 on macOS"
  banner; the readme says chat (`ollama run` / `/api/chat`) "may currently return empty
  output" on Metal and recommends a Linux/CUDA host or the `/api/generate` `"raw": true`
  endpoint as a workaround. `benchmark/run.py` uses the chat path, so a normal harness run
  will almost certainly come back empty on this M4 Pro until the fix lands. Watch the
  Ollama page and re-test once the banner clears — on paper this is the strongest new
  same-footprint agentic coder of the week.

## Not recommended right now

### JetBrains Mellum2-12B-A2.5B — small and cheap, but Ollama MoE support shaky and not a full agentic coder

- JetBrains, 12B total / 2.5B active MoE (64 experts, 8 active), Apache 2.0, released
  2026-06-01. LiveCodeBench v6 69.9% (vendor/technical-report). Q4_K_M GGUF ≈ 7-8 GB —
  trivially fits
- Two problems: (1) early community reports flag **Ollama compatibility issues with its
  custom MoE architecture** — recommended path is vLLM or HF Transformers, and (2) Mellum2
  is positioned as a fast specialist for completion/pipeline tasks rather than a
  general agentic coding driver. Against this repo's priorities (agentic correctness +
  clean tool-calls under a real scaffold), it's a poor fit even though the footprint is
  tempting. Revisit only if an official, tool-call-clean Ollama build appears.

### Kimi K3 (Moonshot) — not open yet, and far too large

- 2.8T-parameter release announced 2026-07-16; already edging Claude Opus 4.8 on Artificial
  Analysis. Weights don't ship until 2026-07-27, and at 2.8T total it's a cloud/multi-GPU
  model regardless — not fit-able on 48 GB at any quant. Logged so it doesn't need
  re-checking; there is no small/Flash variant announced.

### MAI-Code-1-Flash (137B), GLM-5.2, MiniMax M3, Kimi K2.7 Code, DeepSeek V4, Mistral Small 4 — too large, unchanged

- MAI-Code-1-Flash appears in Poolside's comparison table (137B, 71.6% SWE-bench Verified)
  but at 137B total even Q4 lands well past the 42 GB stretch cutoff. GLM-5.2 (744B),
  MiniMax M3 (428B), Kimi K2.7 Code (1T), DeepSeek V4 (284B+), and Mistral Small 4 (119B)
  are all unchanged from prior weeks — frontier/cloud-scale, no fitting small variant. See
  `candidates-2026-07-06.md` and `-07-13.md` for the full write-ups; nothing new to add.

## Suggested next step

The queue is unchanged at the top: **Qwen3.6-35B-A3B** (last week's pick) is still the best
first pull — it out-scores everything new this week on SWE-bench Verified and, unlike Laguna
XS 2.1, has no known macOS blocker. Test it against the champion first:

```bash
ollama pull qwen3.6:35b-a3b
cd benchmark
python3 run.py --models qwen3.6:35b-a3b,qwen3-coder:30b
```

New this week, worth queuing *after* the Qwen3.6 run: **North Mini Code 1.0** — a genuine
same-footprint, testable-today MoE, if you want a second data point in the champion's exact
architecture class:

```bash
ollama pull north-mini-code-1.0
cd benchmark
python3 run.py --models north-mini-code-1.0,qwen3-coder:30b
```

Do **not** spend bandwidth on **Laguna XS 2.1** until the macOS/Metal empty-output bug on
its Ollama page is resolved — it will very likely return empty output through
`benchmark/run.py`'s chat path on this machine. Re-check its Ollama page next week; if the
"investigating an issue on macOS" banner is gone, it jumps to the top of the recommended
list given its agentic-coding profile.

As always: the local harness is still saturated at 7/7 for every installed model
(`baseline.md`), so expect any of these to tie on correctness and separate only on speed
until the task set gets harder (`benchmark/tasks/README.md`).

## Sources

- [laguna-xs-2.1 — Ollama library](https://ollama.com/library/laguna-xs-2.1)
- [Introducing Laguna XS 2.1 — Poolside](https://poolside.ai/blog/introducing-laguna-xs-2-1)
- [poolside/Laguna-XS-2.1 — Hugging Face](https://huggingface.co/poolside/Laguna-XS-2.1)
- [poolside/Laguna-XS-2.1-GGUF — Hugging Face](https://huggingface.co/poolside/Laguna-XS-2.1-GGUF)
- [Poolside Releases Laguna XS 2.1 MoE Model for Local Agentic Coding — ASCII News](https://ascii.co.uk/news/article/news-20260703-e4bfcc3f/poolside-releases-laguna-xs-21-moe-model-for-local-agentic-c)
- [Laguna XS 2.1 Release: The New King of Agentic Coding — chats-llm](https://chats-llm.com/en/blog/laguna-xs-2-1-release)
- [north-mini-code-1.0 — Ollama library](https://ollama.com/library/north-mini-code-1.0)
- [CohereLabs/North-Mini-Code-1.0 — Hugging Face](https://huggingface.co/CohereLabs/North-Mini-Code-1.0)
- [Meet 'North Mini Code': Cohere's 30B Open-Weight MoE — MarkTechPost](https://www.marktechpost.com/2026/06/11/meet-north-mini-code-coheres-30b-open-weight-mixture-of-experts-model-with-3b-active-parameters-for-agentic-coding/)
- [North Mini Code 1.0 — Cohere docs](https://docs.cohere.com/docs/north-mini-code-1.0)
- [Cohere North Mini Code 1.0: Open 30B Coding Model Guide — Codersera](https://codersera.com/blog/cohere-north-mini-code-guide-2026/)
- [JetBrains/Mellum2-12B-A2.5B-Thinking — Hugging Face](https://huggingface.co/JetBrains/Mellum2-12B-A2.5B-Thinking)
- [JetBrains Releases Mellum2: A 12B MoE Model — MarkTechPost](https://www.marktechpost.com/2026/06/02/jetbrains-releases-mellum2-a-12b-moe-model-for-fast-specialized-tasks-in-multi-model-ai-pipelines/)
- [Introducing Mellum2 — JetBrains (Hugging Face blog)](https://huggingface.co/blog/JetBrains/mellum2-launch)
- [Ollama July 2026: v0.32.0 Update + Best Models by Use Case — PromptQuorum](https://www.promptquorum.com/local-llms/top-open-source-models-ollama)
- [Best Ollama Models (July 2026): Ranked + Pull Commands — BenchLM.ai](https://benchlm.ai/best/ollama-models)
- [LLM News Today (July 2026) — llm-stats](https://llm-stats.com/ai-news)
