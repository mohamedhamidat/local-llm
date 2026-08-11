# Candidate scouting report — 2026-07-27

Baseline: `qwen3-coder:30b` (~50.3% SWE-bench Verified, ~18-19 GB, 67.0 tok/s / 1.40s TTFT on
this machine). Still champion — no candidate has been pulled and benchmarked since the
2026-07-03 three-way run. See `baseline.md`.

Carried-over, still-untested recommendations from prior weeks (unchanged this week, not
re-litigated below): **Qwen3.6-35B-A3B** (73.4% SWE-bench Verified, official Ollama, no known
macOS bug — still the queue's top first-pull), **Qwen3.6-27B** dense (77.2% SWE-bench, expected
speed hit), **North Mini Code 1.0** (67.6% SWE-bench, testable today, native MLX build), and
**Nemotron-Cascade-2-30B-A3B**. Those remain the queue to work through; see
`candidates-2026-07-20.md` and `-07-13.md`.

## Headline: last week's blocked top-agentic-profile model (Laguna XS 2.1) is now testable — the macOS/Metal empty-output bug has an upstream fix in Ollama 0.32.0

The one materially new development this week is not a new model but an **infrastructure fix**.
Last week's report parked **Poolside Laguna XS 2.1** (33B total / 3B active MoE, 70.9% SWE-bench
Verified, ~20 GB at Q4 — the strongest new *agentic-loop* coding profile in the champion's exact
footprint class) in stretch tier for one reason: a confirmed macOS/Metal bug that returned empty
output through the chat path `benchmark/run.py` uses. That bug now has a diagnosed root cause (a
Metal f16 overflow in the MoE down-projection, upstream `ggml-org/llama.cpp#25389`) and, per
Ollama's July 2026 release notes, **Ollama 0.32.0 picked up the upstream Laguna implementation
and retains a narrow Metal-only scaling workaround for routed-MoE prompt overflow** — i.e. the
empty-output blocker on Apple Silicon is addressed in current Ollama. That promotes Laguna XS 2.1
from "don't bother testing" to "recommended to test now," subject to one caveat below.

**Caveat that gates this:** the machine is recorded in `baseline.md` as running **Ollama
0.30.10**. The Laguna Metal fix landed in **0.32.0** (latest at time of writing is 0.32.4). So
this is only testable after an `ollama` upgrade to ≥ 0.32.0. Until that upgrade happens, expect
the same empty output last week warned about. Treat "upgrade Ollama first" as a prerequisite step,
not an optional nicety.

On correctness Laguna XS 2.1's 70.9% SWE-bench Verified still sits just below the already-queued
Qwen3.6-35B-A3B (73.4%), so Qwen3.6 remains the *first* pull on raw verified-benchmark grounds and
because it has no infra dependency. But Laguna's numbers come from a real agentic-loop harness
(Poolside's own `pool` agent, sandboxed, 500-step cap) rather than single-turn, and native
tool-calling is a first-class design goal — both align with this repo's #2 priority — so it's now
a genuine second data point worth queuing right after Qwen3.6.

The other new release this week, **Laguna S 2.1** (the larger sibling, 2026-07-21), does not fit
this machine at any useful quant — see Not recommended.

## Recommended to test now

### 1. Poolside Laguna XS 2.1 — newly unblocked on macOS; strongest new same-footprint agentic-coding profile (requires Ollama ≥ 0.32.0)

- Poolside, 33B total / 3B active MoE (256 experts + 1 shared), OpenMDW-1.1 license, released
  2026-07-02, 262K context, native interleaved reasoning + tool-calling
- **70.9% SWE-bench Verified, 63.1% SWE-bench Multilingual, 47.6% SWE-bench Pro, 37.5%
  Terminal-Bench 2.0** — vendor-published (Poolside), run under their own `pool` agent harness
  (Laude Institute Harbor framework, sandboxed, 500-step cap). This is a real agentic-loop
  methodology, not a single-turn number (a plus), but it is still the vendor's own harness, not
  independent. Above the champion's 50.3%; just below Qwen3.6-35B-A3B's 73.4%
- Same 3B-active MoE class as `qwen3-coder:30b`, so it should sit near the champion's speed rather
  than carry Devstral Small 2's dense-24B penalty — but that's an architectural inference, no
  measured Apple Silicon tok/s for *this* M4 Pro found
- Official Ollama build, `laguna-xs-2.1:q4_K_M` ≈ 20 GB (262K ctx), q8_0 ≈ 36 GB, bf16 ≈ 67 GB —
  the Q4 default fits the daily-driver budget cleanly. Ships Ollama launch presets for Claude
  Code, Codex, OpenCode, and its own `pool` agent
- **Prerequisite / caveat:** the macOS/Metal empty-output bug that blocked it last week is fixed
  upstream and shipped in **Ollama 0.32.0** (retained as a Metal-only scaling workaround for
  routed-MoE prompt overflow). The machine is on 0.30.10 per `baseline.md`, so **upgrade Ollama to
  ≥ 0.32.0 before pulling**, or the harness will very likely still come back empty. Once upgraded,
  do a quick one-prompt `ollama run laguna-xs-2.1` smoke test to confirm non-empty output before
  spending a full `run.py` cycle. The fix is recent — if the smoke test is empty, the workaround
  may not fully cover this exact model/quant yet; fall back to re-checking next week.

## Stretch tier

_Nothing in the thin-margin fit band this week._ The only genuinely new release (Laguna S 2.1) is
well past the ceiling, not a thin-margin fit — see below.

## Not recommended right now

### Poolside Laguna S 2.1 — new this week (2026-07-21) but far too large for 48 GB

- Poolside, **118B total / 8B active MoE**, up to 1M context, released 2026-07-21. On paper the
  strongest of the Laguna line: **78.5% SWE-bench Multilingual, 70.2% Terminal-Bench 2.1** —
  leading open disclosed-size models, per Poolside/coverage
- Ollama footprint per the library page: `q4_k_m` ≈ **75 GB**, q8_0 ≈ 128 GB, f16 ≈ 235 GB (all
  256K ctx). Even the 4-bit build is ~75 GB of weights — nearly double the 42 GB stretch cutoff
  and impossible on 48 GB unified once the OS and KV cache are accounted for. Poolside itself
  positions it at "single NVIDIA DGX Spark / H200" scale
- The early Apple-Silicon throughput number floating around (Ivan Fioravanti, ~49→36 tok/s
  decode) was measured on an **M5 Max**, a different and larger-memory machine — not evidence it
  runs on this 48 GB M4 Pro. Logged and closed; revisit only if Poolside ships a genuinely
  smaller S-tier variant. The XS build above is the Laguna model that fits here

### Kimi K3 (Moonshot) — open weights dropped today, still 2.8T / ~1.4 TB, not fit-able

- Moonshot's Kimi K3 open weights published on Hugging Face **today, 2026-07-27** (Modified MIT),
  as previously flagged. 2.8T total parameters, sparse (~16 of 896 experts fire, ≈50B active),
  1M context, Kimi Delta Attention. In MXFP4 4-bit the weights need **≈ 1.4 TB** of fast memory —
  a multi-GPU / server-class model regardless of quant. No small/Flash variant announced. Now
  that it has actually shipped the log line is closed: not a 48 GB candidate at any quant

### MAI-Code-1-Flash (137B), GLM-5.2 (744B), MiniMax M3 (428B), Kimi K2.7 Code (~1T), DeepSeek V4 (284B+), Mistral Small 4 (119B), JetBrains Mellum2-12B — unchanged

- All unchanged from prior weeks: either frontier/cloud-scale with no fitting small variant, or
  (Mellum2-12B) small enough but with shaky Ollama MoE support and positioned as a completion
  specialist rather than an agentic driver. See `candidates-2026-07-20.md`, `-07-13.md`, and
  `-07-06.md` for the full write-ups; nothing new to add this week

## Suggested next step

The top of the queue is unchanged on raw verified-benchmark grounds: **Qwen3.6-35B-A3B** is still
the best first pull (73.4% SWE-bench Verified, no infra dependency, no known macOS blocker). Note
Ollama now also carries coding-specific tags (`qwen3.6:35b-a3b-coding-mxfp8`,
`qwen3.6:35b-a3b-coding-nvfp4`) alongside the default:

```bash
ollama pull qwen3.6:35b-a3b
cd benchmark
python3 run.py --models qwen3.6:35b-a3b,qwen3-coder:30b
```

Newly testable this week and worth queuing right after Qwen3.6 — **Laguna XS 2.1**, now that the
macOS/Metal fix has shipped. **Upgrade Ollama first**, smoke-test for non-empty output, then run:

```bash
# 1. upgrade Ollama to >= 0.32.0 (machine is on 0.30.10 per baseline.md); e.g.:
brew upgrade ollama            # or re-download from ollama.com
ollama --version               # confirm >= 0.32.0

# 2. smoke test — confirm non-empty output on Metal before a full run
ollama pull laguna-xs-2.1:q4_K_M
ollama run laguna-xs-2.1:q4_K_M "write a python function that reverses a string"

# 3. if that prints real output, benchmark it against the champion
cd benchmark
python3 run.py --models laguna-xs-2.1:q4_K_M,qwen3-coder:30b
```

As always: the local harness is still saturated at 7/7 for every installed model (`baseline.md`),
so expect any of these to tie on correctness and separate only on speed (tok/s, TTFT) until the
task set gets harder (`benchmark/tasks/README.md`). Laguna XS 2.1 in particular is worth a manual
agentic-loop spot-check (real tool calls under Codex CLI / Claude Code), since its whole selling
point is agentic behaviour the 7-task suite can't measure.

## Sources

- [laguna-xs-2.1 — Ollama library](https://ollama.com/library/laguna-xs-2.1)
- [poolside/Laguna-XS-2.1 — Hugging Face](https://huggingface.co/poolside/Laguna-XS-2.1)
- [Update llama.cpp for MoE optimizations on Apple Silicon — ollama/ollama #10630](https://github.com/ollama/ollama/issues/10630)
- [Ollama Release Notes (July 2026) — Releasebot](https://releasebot.io/updates/ollama)
- [Ollama July 2026: v0.32.0 Update + Best Models by Use Case — PromptQuorum](https://www.promptquorum.com/local-llms/top-open-source-models-ollama)
- [Ollama Latest Version (v0.32.1) + Version History — Local AI Master](https://localaimaster.com/blog/ollama-version-history)
- [Ollama 0.32.4 — Freedom.Tech](https://freedom.tech/posts/2026-07-25-ollama-0-32-4/)
- [Introducing Laguna S 2.1 — Poolside](https://poolside.ai/blog/introducing-laguna-s-2-1)
- [Poolside Releases Laguna S 2.1 — MarkTechPost](https://www.marktechpost.com/2026/07/21/poolside-releases-laguna-s-2-1/)
- [What Is Laguna S 2.1? 118B-A8B Open Coding MoE — kie.ai](https://kie.ai/blog/what-is-laguna-s-2-1)
- [Poolside drops Laguna S 2.1 — VentureBeat](https://venturebeat.com/infrastructure/poolside-drops-laguna-s-2-1-an-open-weight-coding-model-that-beats-rivals-10x-its-size)
- [Kimi K3 Open Weights Drop July 27 — TechTimes](https://www.techtimes.com/articles/321499/20260724/kimi-k3-open-weights-drop-july-27-near-frontier-coding-undisclosed-hallucination-risk.htm)
- [Kimi K3's open weights arrive July 27 — TECHi](https://www.techi.com/kimi-k3-open-weights-inference-economics/)
- [Kimi K3 launches with 2.8 trillion parameters — Crypto Briefing](https://cryptobriefing.com/kimi-k3-open-weights-july-27/)
- [Qwen3.6-35B-A3B: Agentic Coding Power, Now Open to All — Qwen](https://qwen.ai/blog?id=qwen3.6-35b-a3b)
- [qwen3.6:35b-a3b-coding-mxfp8 — Ollama library](https://ollama.com/library/qwen3.6:35b-a3b-coding-mxfp8)
- [north-mini-code-1.0 — Ollama library](https://ollama.com/library/north-mini-code-1.0)
- [Best Ollama Models (July 2026): Ranked + Pull Commands — BenchLM.ai](https://benchlm.ai/best/ollama-models)
