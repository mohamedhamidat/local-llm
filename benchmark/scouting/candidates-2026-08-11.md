# Candidate scouting report — 2026-08-11

Baseline: `qwen3-coder:30b` (~50.3% SWE-bench Verified, ~18-19 GB, 67.0 tok/s / 1.40s TTFT on this
machine). Still champion — no candidate has been pulled and benchmarked since the 2026-07-03
three-way run. See `baseline.md`.

Note on cadence: the previous report is dated **2026-08-10**, i.e. yesterday. Normally that would
mean "nothing new, short report." This week is the exception — a major release landed on exactly
that date and the last report went out before it was visible.

Carried-over, still-untested queue: **Qwen3.6-35B-A3B**, **Qwen3.6-27B** dense, **North Mini Code
1.0**, **Nemotron-Cascade-2-30B-A3B**. See `candidates-2026-08-10.md` and earlier. One correction to
that queue is recorded below.

## Headline: Meta shipped **Muse Glimmer 30B** on 2026-08-10 — Apache-2.0, agentic-first, 18-21 GB, official Ollama build with day-one Apple Silicon MLX + DFlash support — and it displaces Qwen3.6-35B-A3B as the first thing to pull

This is the first genuinely strong new fit in several weeks. Muse Glimmer is the first open model
from Meta Superintelligence Labs, purpose-built for local agent loops rather than adapted to them,
and Ollama shipped support the same day in **v0.32.7** with the MLX engine, DFlash speculative
decoding, and image input. Published SWE-bench Verified is **76.0%** against the champion's ~50.3%.

Two things temper it, and both matter more than the headline number:

1. **It is a dense 30B, not an MoE.** This repo already learned what that costs on this hardware:
   `devstral-small-2:24b` (dense) manages 15.4 tok/s here versus the champion's 67.0. The one
   independent M4 Pro measurement found so far (below) lands at **14.4 tok/s** — squarely in
   Devstral territory, i.e. the profile `baseline.md` already rejected as "painful for interactive
   work." That measurement was on the *llama.cpp/GGUF* path, not Ollama's MLX path, so it is a
   floor, not a verdict.
2. **This machine's Ollama is too old.** `baseline.md` records **Ollama 0.30.10**. Muse Glimmer
   needs **≥ 0.32.7**. Upgrade Ollama before anything else, and re-record the version in the next
   harness run so the results stay honest.

## Recommended to test now

### 1. Muse Glimmer 30B — new top pick; agentic-first, fits comfortably, official Ollama + MLX, but expect a dense-model speed hit

- Meta Superintelligence Labs, released **2026-08-10**, **Apache 2.0**. Dense causal transformer,
  ~30B total including a ~1.8B ViT-G/14 perception encoder. **128K context** on the Ollama builds
  (Meta's card says 131,072+). Text + image in, text out. Distilled from Muse Spark via logit
  distillation, then agent-heavy mid-training and RL post-training. Knowledge cutoff 2026-01-04.
- **Ollama availability confirmed on the live library page.** Relevant tags:
  - `muse-glimmer:30b-mlx` — **21 GB**, MLX engine, includes DFlash. This is what Ollama and Meta
    both point at for Apple Silicon. Same digest as `30b-nvfp4-dflash`.
  - `muse-glimmer:latest` / `:30b` — **18 GB**, GGUF q4_K_M, added after the launch post (page shows
    "updated 5 hours ago" as of writing). This is the llama.cpp path.
  - `muse-glimmer:30b-q4_K_M-dflash` — 20 GB; `:30b-q8_0` — 31 GB; `:30b-mxfp8` — 33 GB.
  - All comfortably inside the daily-driver budget; even q8_0 at 31 GB fits.
- **Published coding/agentic scores (vendor: Meta), vs Gemma4-31B and Qwen3.6-27B in thinking mode:**
  - SWE-bench Verified **76.0** (Qwen3.6-27B 77.2, Gemma4-31B 66.6) — champion is ~50.3
  - SWE-bench Pro **51.2** (Qwen3.6-27B 50.2, Gemma4-31B 36.9) — best in the comparison
  - Terminal-Bench 2.1 w/ terminus2 **51.7** (Qwen3.6-27B 60.7) — loses here
  - MCP Atlas **75.5** (Qwen3.6-27B 62.5, Gemma4-31B 54.2) — a large lead on tool orchestration
  - Gaia2 **43.3**, DeepSearch QA **74.6**, SciCode **43.6**, IFBench **77.0**, AIME 2026 **94.7**
  - Loses on OSWorld-Verified (65.9 vs 75.6) and SkillsBench — computer-use is not its strength
  - **Caveat on provenance:** these are Meta-published, and Meta's own methodology report states the
    comparison table mixes vendor-reported numbers, Meta reproductions, Artificial Analysis results
    and model graders, and that for third-party models Meta selected the *more favourable* of
    self-reported or internally reproduced scores. Treat the table as launch evidence, not a ranking.
- **Independent agentic-loop write-up exists — and it is on almost this exact machine.** Kingy.ai
  ran a pinned 7-task agent scaffold on a **24 GB M4 Pro (Mac16,7, 14-core M4 Pro, macOS 26.3)**
  using llama.cpp with Meta's official K-Quant-17GB GGUF (16.76 GB main + 1.40 GB vision projector),
  one slot, 12,288-token context:
  - **Speed: median 14.40 tok/s decode, 0.55s TTFT** (text-only, 12K); 14.61 tok/s at 4K.
  - **With the vision projector loaded, this collapsed to 3.67 tok/s and 2.07s TTFT.** Worth
    checking whether Ollama's MLX path loads the perception encoder eagerly — if it does, a
    text-only coding harness pays for vision it never uses.
  - **DFlash did not help at 24 GB:** drafter on Metal OOM'd outright; offloading the drafter to CPU
    ran but *dropped* median decode to 10.57 tok/s (−27.6%), with only 21.1% of proposed tokens
    accepted. **This machine has 48 GB, so the Metal-drafter OOM plausibly does not apply here** —
    that is exactly the thing worth measuring.
  - **Task outcomes: 3 pass, 2 partial, 2 fail.** Passed the single-file bug fix (all 3 unit tests,
    292.3s of model time), the strict tool call, and retry-recovery. Failed the two-file feature
    (read files, never wrote) and exact long-context recall. Partial on screenshot defects (found
    4/4, ran out of tokens before the plan) and the benign-request task.
  - Same author's Qwen3.6-27B Q4_K_M (19.10 GB) **OOM'd on first decode on the same 24 GB Mac** and
    had to be rerun on an A100. Not directly relevant at 48 GB, but a useful reminder that "the
    quant fits on paper" and "it decodes" are different tests.
  - Single seed, seven small tasks, llama.cpp rather than Ollama-MLX. Directional, not definitive.
- **Speed expectation on this machine:** Meta's own figures are **23.7 → 37.8 tok/s on an M4 Max**
  with DFlash (ExecuTorch, K-Quant-17GB, batch 1, greedy) — a 1.5× gain; Ollama claims 1.5×–1.8×
  from DFlash on Apple Silicon via MLX. An M4 Pro sits below an M4 Max on memory bandwidth, so
  something in the **~20-30 tok/s** band via the MLX+DFlash tag is the plausible target, against
  the champion's 67.0. That would be a real interactive regression bought in exchange for a large
  on-paper quality jump — precisely the trade this repo's harness cannot currently adjudicate.
- **Risk/caveats:** dense 30B on Apple Silicon; vision encoder may tax a text-only workload; DFlash
  benefit unverified on M4 Pro; Ollama's own launch note says Apple Silicon support is *initial*
  ("additional support and optimizations … in the coming days"), so expect churn; controllable
  reasoning strength (`low`/`medium`/`high`/`xhigh`) is a variable `run.py` does not currently
  set — Ollama recommends `high`/`xhigh` for coding, which will cost tokens and latency.

```bash
# Prerequisite: upgrade Ollama to >= 0.32.7 (baseline.md records 0.30.10)
ollama pull muse-glimmer:30b-mlx
cd benchmark
python3 run.py --models muse-glimmer:30b-mlx,qwen3-coder:30b
```

Worth also running the 18 GB GGUF tag head-to-head, since it is the path `run.py` exercises by
default on non-MLX models and the independent numbers above were measured on that code path:

```bash
ollama pull muse-glimmer:30b
python3 run.py --models muse-glimmer:30b,muse-glimmer:30b-mlx,qwen3-coder:30b
```

### 2. Qwen3.6-35B-A3B — demoted to second pick, with a memory correction

- Unchanged on substance: 35B total / ~3B active MoE, Apache-2.0, 256K context, official Ollama,
  73.4% SWE-bench Verified / 67.2% Multilingual / 49.5% SWE-bench Pro / 51.5% Terminal-Bench 2.0
  (re-verified today on Poolside's comparison table on the Laguna XS 2.1 model card).
- **Correction to last week's report:** it estimated "~19-22 GB at the default 4-bit tag." The live
  tags page shows **`qwen3.6:35b-a3b` = 24 GB** (q4_K_M). Still well inside budget, but 24 GB not
  ~20 GB. Cheaper alternatives on the same page: `qwen3.6:35b-mlx` / `35b-a3b-nvfp4` = **22 GB**,
  and `qwen3.6:35b-a3b-mtp-q4_K_M` = **23 GB**.
- **New observation:** the `-mtp-` tags carry a multi-token-prediction head. Ollama **v0.32.6**
  added automatic MTP-head speculative decoding on Apple GPUs via MLX — the changelog names
  *Qwen3.5* explicitly, not Qwen3.6, so whether the Qwen3.6 MTP tags get the same acceleration on
  this machine is **unverified**. If they do, this is the cheapest available speed win in the queue
  and worth a third arm in the run.
- **Why it slipped to second:** on the axes where the two are comparable, Muse Glimmer's published
  numbers are equal or better (SWE-bench Verified 76.0 vs 73.4; SWE-bench Pro 51.2 vs 49.5), Muse
  is a same-week release with day-one Ollama/MLX/DFlash support, and its MoE-vs-dense speed
  disadvantage is the one open question — which is a question the harness can actually answer.
  Terminal-Bench is *not* comparable between them (Muse 51.7 on TB 2.1, Qwen 51.5 on TB 2.0).

```bash
ollama pull qwen3.6:35b-a3b
python3 run.py --models qwen3.6:35b-a3b,qwen3-coder:30b
```

## Stretch tier

### Poolside Laguna XS 2.1 — **still** blocked on macOS/Metal via the harness path (third week running)

- 33B total / 3B active MoE, OpenMDW-1.1, 262K context, `q4_K_M` = 20 GB. 70.9% SWE-bench Verified /
  63.1% Multilingual / 47.6% SWE-bench Pro / 37.5% Terminal-Bench 2.0 — vendor-published, but under
  a genuine agentic harness (Laude Harbor + Poolside's `pool` agent, 500-step cap, sandboxed,
  mean pass@1 over 2-5 attempts). Below both models above on every axis.
- **Re-verified on the live Ollama library page today:** page still reads "Updated 2 weeks ago," the
  banner *"We are currently investigating an issue using Laguna XS 2.1 on macOS"* is still present,
  and the README still says verbatim: *"On macOS/Metal it may currently return empty output; the
  root cause is not yet fully understood and we're investigating it with the Ollama team."* The one
  Ollama release since the last report (v0.32.7) is entirely about Muse Glimmer and touches nothing
  here. Do not queue it through `run.py`.
- Weekly one-line check for a fix, unchanged:
  `ollama run laguna-xs-2.1 "write a python function that reverses a string"` — real output means
  the upstream bug landed and it promotes to "test now."

## Not recommended right now

### New this week, but not usable here
- **Pokee-Isaac 28B (Pokee AI, 2026-08-08)** — 28B text-only, 10M-token context, 93.3% RULER at
  10M, BFCL v4 70.94, τ³-bench 0.662 avg, Terminal-Bench 2.1 65.1%. Genuinely interesting numbers,
  but **the weights are not published** — it is licensed for VPC/on-prem/on-device deployment via an
  OpenAI-compatible API, with no Ollama build and no open download. Out of scope for this repo.
  Vendor also publishes measurements only from a B200-class GPU; the "runs on an RTX 4090" claim is
  guidance, not a reported result.
- **webAI TwIL-LM 1.7B/3B (2026-08-10)** — formal-logic / autoformalization family, not a coding
  agent. Out of scope.
- **NemotronLabs VoiceChat 11B**, **ByteDance SeedRealtime**, **Mistral Shieldstral 1.0 3B** — all
  from the last few days, none are coding-agent models (speech, audio-visual, safety classifier).

### Over the memory ceiling (unchanged)
- **Laguna S 2.1 (118B-A8B, 75-96 GB at Q4)** — see `candidates-2026-08-10.md`. Not even stretch
  tier on 48 GB.
- **Kimi K2.6 / K3**, **GLM-5.2 (744B-class)**, **MAI-Code-1-Flash (137B)**, **MiniMax M3 (428B)**,
  **DeepSeek V4/V4.5**, **Mistral Small 4 (119B)** — all still too large. See
  `candidates-2026-07-27.md` and earlier.

### Surfaced but unverifiable (carried, not re-investigated)
- **Qwen3-Coder-Next** — unchanged: secondary sources still conflict on the basics and place the
  release in February 2026. Verify the Ollama tag and size directly before spending bandwidth.
- **Qwen3.8-27B** — rumoured successor to Qwen3.6-27B. An independent tester looking for it on
  2026-08-10 found **no official model card or release page** on Qwen's site, HF org, or GitHub org.
  Treat as vapour until an official page exists.

### Correction to a search-result claim
- A web-search summary this week asserted that **Ollama v0.32.8** shipped and "added Muse Glimmer
  support for NVIDIA, AMD, and additional platforms." This **could not be verified**. GitHub still
  marks **v0.32.7 (10 Aug, 10:49 UTC)** as `Latest`, and releases.sh's own machine-readable export
  records `latest-version="v0.32.7"` — although its HTML timeline does list `v0.32.8` and
  `v0.32.8-rc0` tags dated 10 Aug. Best read: v0.32.8 exists as a tag but is not the published
  stable release, and its contents are unconfirmed. **Install v0.32.7 or later and verify with
  `ollama --version`; don't trust the changelog summary.** (Same failure mode as the two false
  "Laguna Metal bug is fixed" claims in the last two reports — AI-generated changelog summaries in
  this space are not reliable.)

## Suggested next step

Upgrade Ollama, then pull Muse Glimmer and run it head-to-head against the champion. Both Muse tags
are worth measuring, because the MLX and GGUF paths are genuinely different engines here and the only
independent M4-class number available was taken on the GGUF/llama.cpp path:

```bash
# 1. Ollama must be >= 0.32.7 for muse-glimmer (baseline.md records 0.30.10)
ollama --version

# 2. Pull both paths
ollama pull muse-glimmer:30b-mlx   # 21 GB, MLX + DFlash — Ollama's Apple Silicon recommendation
ollama pull muse-glimmer:30b       # 18 GB, GGUF q4_K_M — the path run.py exercises by default

# 3. Head-to-head against the champion
cd benchmark
python3 run.py --models muse-glimmer:30b-mlx,muse-glimmer:30b,qwen3-coder:30b
```

Then, separately, the standing second pick:

```bash
ollama pull qwen3.6:35b-a3b
python3 run.py --models qwen3.6:35b-a3b,qwen3-coder:30b
```

Three things to watch that the 7-task harness will *not* tell you:

1. **tok/s and TTFT are the real deliverable this run.** Correctness will almost certainly tie at
   7/7 (`baseline.md` → "the local harness is saturated"). The question is whether Muse Glimmer
   lands near 14 tok/s (Devstral territory, don't adopt as daily driver) or near 30 (a defensible
   trade for +26 points of published SWE-bench Verified).
2. **Does the perception encoder cost you speed on text-only tasks?** The independent llama.cpp run
   saw 14.4 → 3.67 tok/s once the vision projector was loaded. If Ollama's MLX path loads it
   eagerly, that is a 4× penalty for a capability the coding harness never uses.
3. **Reasoning strength is an untracked variable.** Muse Glimmer supports `low`/`medium`/`high`/
   `xhigh`; Ollama recommends `high`/`xhigh` for coding and agentic work. `run.py` doesn't set it,
   so whatever the default is, that's what gets measured — worth noting in the run report, and
   worth a manual `xhigh` spot-check under Claude Code (`ollama launch claude --model
   muse-glimmer:30b-mlx`) since agentic tool-calling is this model's actual selling point.

## Sources

- [Introducing Muse Glimmer: An Open Agentic Model That Runs on Your Device — Meta AI Research (2026-08-10)](https://research.meta.ai/blog/introducing-muse-glimmer-open-agentic-model)
- [Meta AI Releases Muse Glimmer: A 30B Open-Weights Agentic Model — MarkTechPost (2026-08-10)](https://www.marktechpost.com/2026/08/10/meta-ai-releases-muse-glimmer/)
- [muse-glimmer — Ollama library (README + full benchmark table)](https://ollama.com/library/muse-glimmer)
- [muse-glimmer tags — Ollama library (quant sizes confirmed)](https://ollama.com/library/muse-glimmer/tags)
- [Muse Glimmer from Meta Superintelligence Labs is now available — Ollama Blog (2026-08-10)](https://ollama.com/blog/muse-glimmer)
- [Release v0.32.7 — ollama/ollama (10 Aug 2026; Muse Glimmer + MLX/DFlash; marked Latest)](https://github.com/ollama/ollama/releases/tag/v0.32.7)
- [Ollama release history — releases.sh (machine-readable export records latest-version v0.32.7)](https://releases.sh/ollama)
- [Muse Glimmer vs Qwen3.6: Mac Test + A100 Rerun — Kingy AI (independent 24 GB M4 Pro hands-on, 2026-08-10)](https://kingy.ai/blog/muse-glimmer-vs-qwen3-6-local-ai-agent-test/)
- [Muse Glimmer 30B model card — Hugging Face](https://huggingface.co/meta-models/Muse-Glimmer-30B)
- [Meta Muse Glimmer evaluation methodology report](https://research.meta.ai/static/muse-glimmer-methodology)
- [qwen3.6 tags — Ollama library (35b-a3b = 24 GB; mlx/nvfp4 = 22 GB; mtp-q4_K_M = 23 GB)](https://ollama.com/library/qwen3.6/tags)
- [laguna-xs-2.1 — Ollama library (macOS/Metal empty-output banner still present, re-verified 2026-08-11)](https://ollama.com/library/laguna-xs-2.1)
- [Pokee AI Releases Pokee-Isaac 28B — MarkTechPost (2026-08-08; weights not published)](https://www.marktechpost.com/2026/08/08/pokee-ai-releases-pokee-isaac-28b-a-10m-token-context-agentic-model-built-to-run-inside-the-customer-boundary/)
- [Muse Glimmer: 30B-parameter model optimized for always-on local agent workflows — Hacker News discussion](https://news.ycombinator.com/item?id=49241679)
