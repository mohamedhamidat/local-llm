# Candidate scouting report — 2026-09-28

Baseline: `qwen3-coder:30b` (~50.3% SWE-bench Verified, ~18 GB, 69.4 tok/s / 1.63s TTFT on the
2026-08-11 run). Still champion — nothing has been pulled or benchmarked since. See `baseline.md`.

Window covered: **2026-09-21 → 2026-09-28**.

**No genuinely new model belongs in this queue this week.** A GitHub trending AI-releases digest
(checked 2026-09-28) shows zero new LLM-weights releases trending — everything trending is
agent-harness/memory/voice tooling. A pass over Qwen, Mistral, GLM/Zhipu, Gemma, DeepSeek, Kimi and
gpt-oss org pages turned up nothing new and coding-relevant under the ceiling either; the one
open-weight release in the window (Xiaomi MiMo-V2.6) is confirmed far over it (see below). Per the
scouting process, this report does **not** pad itself with repeats of last week's model write-ups —
but three of the seven carried items had real status changes this week, so this is a status-update
report, not a quiet one. Highlights:

1. **Laguna XS 2.1's 8-week "empty output on macOS/Metal" bug appears to have a real upstream fix.**
   llama.cpp PR #26223, merged 2026-09-16, fixes a Metal `mul_mm_id` f16-overflow bug that matches the
   symptom exactly; llama.cpp v0.5.0 (23 Sep) and Ollama v0.34.4 (23 Sep, same-day dependency bump)
   both ship it. Nobody has independently confirmed the fix in practice yet, and the Ollama library
   page for the model still carries the old "investigating" warning verbatim. Worth an actual pull
   this week — see candidate 2.
2. **Ornith-1.5-35B-A3B has its first real Apple Silicon throughput data — on an M4 Max, still not an
   M4 Pro** — an independent GitHub study measured 37-72 tok/s decode and a 10-14x agent-task
   speedup over a dense baseline. It also independently tested and *rejected* speculative decoding on
   this model (MTP/DFlash2-style drafting regressed most categories), which is a useful negative
   result for anyone tempted to pair Ornith with DFlash2 once that lands. The chat-template
   tool-calling bug reported against Ornith-1.0 has a community workaround but no confirmed fix for
   the 1.5-35B tag specifically — still test the tool-call check before trusting any run.
3. **Both llama.cpp-fork-blocked candidates (Xing4.0, Ternary Bonsai 2) got real upstream PRs this
   week, and both are still blocked for different reasons.** Xing4.0 (llama.cpp PR #29012) picked up
   a second cleanup PR (#29141) from a known MoE contributor — real review engagement, still
   unmerged, still zero Ollama tag. Ternary Bonsai 2 got an upstream ternary-quant PR (#29077) — but
   it is explicitly **CPU-only**, with Metal/CUDA/Vulkan kernels described as "the next step," and a
   separate open Ollama issue confirms Ollama can't even load the files yet regardless. Progress on
   paper, zero change in usability on this machine.
4. **Ollama shipped v0.34.3 and v0.34.4** this window (v0.34.4, 23 Sep, is Latest). DFlash2 (PR
   #17865) is still not in a tagged release — an independent contributor claims a working
   out-of-tree port (44 tok/s on Qwen3.8-27B, M5 Pro) via a social-media post, which is not evidence
   the mainline PR merged.
5. **Xiaomi MiMo-V2.6-Pro (1.02T/A42B) and MiMo-V2.6-Flash (~310B/A15B)** open-sourced 22 Sep — both
   drastically over the 48 GB ceiling at any realistic quant (Flash alone needs ~155 GB+ at Q4). Note
   and move on.

Carried-over, still-untested queue: **Ornith-1.5-35B-A3B** (top pick, four-plus weeks running),
**Qwen3.8-27B**, **Laguna XS 2.1** (now plausibly unblocked), **Nemotron 3.5 Lightning 30B-A3B**
(deprioritised), **North Mini Code 1.0**. See `candidates-2026-08-24.md` for background on the last
two.

**Caveat on this week's research:** the research pass for this report could not directly fetch
huggingface.co / ollama.com / x.com pages (tool-level restriction); figures attributed to those
domains below come from search-result snippets, not a direct page read. Treat exact numbers quoted
from them (download counts, the independent contributor's DFlash2 claim) as slightly softer than the
GitHub-sourced findings, which were read directly.

## Recommended to test now

### 1. Ornith-1.5-35B-A3B — still the top pick; first Apple Silicon speed data, still zero runs on this exact machine

Model substance unchanged from `candidates-2026-08-24.md` onward: DeepReinforce / ornith-ai, MIT
licence, **34.7B total / ~3B active MoE** (`qwen3_5_moe`), **262,144-token context**, vendor **79.0
SWE-bench Verified** (vs the champion's ~50.3) — still vendor-published only; no independent
reproduction of that number exists anywhere (MindStudio's write-up just reproduces the model card's
own comparison table).

**What's new this week:**

- **First real Apple Silicon decode numbers for this model, from an independent source — but an M4
  Max, not an M4 Pro.** A GitHub study (`chengyixu/ornith-256k`, MIT, published JSONL results) ran
  Ornith-1.5-35B-A3B Q4_K_M/Q6_K via llama.cpp+Metal and measured **37-72 tok/s decode** (winning 4/5
  prompt categories against a dense Qwen3.8 baseline), **0.04s TTFT** on a short prompt, working
  context verified to 260,013 tokens, and a **10-14x speedup on a 6-task agent-CLI suite** (3-21s vs
  45-269s per task) versus the dense baseline. M4 Max has more memory bandwidth than this machine's
  M4 Pro, so treat these as an upper bound, not a forecast — but it's the closest real data point this
  series has found in ten-plus weeks of asking.
- **Useful negative result from the same study: speculative decoding was tried and rejected on this
  model.** The same MTP-style drafter that helped the dense baseline *regressed* most categories on
  Ornith's MoE shape. Relevant if DFlash2 ever lands in Ollama (see environment note) — don't expect
  it to help this model.
- **Tool-calling bug status: still unresolved, and now better understood, but not confirmed fixed.**
  The chat-template bug (a hard Jinja `raise_exception` on message order that breaks tool-calling
  under llama.cpp/LM Studio/Ollama) was reported against **Ornith-1.0-35B**, not 1.5 specifically, with
  a community workaround (pass `--jinja` explicitly, or substitute a known-good Qwen3.5/3.6 template).
  No confirmation DeepReinforce/ornith-ai shipped a fixed template for the 1.5-35B GGUF tag this week.
  **The mandatory tool-call check from last week's report still stands — treat it as more load-bearing
  than before, not less.**
- Ollama library page shows no new tag or update in the past week ("updated 1 month ago") — the
  MLX-4bit path from last week's report is still the only alternate arm, and is unchanged.

```bash
# 0. Upgrade first — v0.34.4 is Latest (23 Sep)
ollama --version                    # expect >= 0.34.4

ollama pull ornith-1.5:35b          # 23 GB GGUF — no :latest, no -mlx tag on this library page

# Mandatory: confirm structured tool_calls come back, not raw <tool_call> text in message.content
curl localhost:11434/api/chat -d '{
  "model": "ornith-1.5:35b",
  "messages": [{"role":"user","content":"What is the weather in Paris?"}],
  "tools": [{"type":"function","function":{"name":"get_weather",
    "parameters":{"type":"object","properties":{"city":{"type":"string"}},"required":["city"]}}}],
  "stream": false
}'
# message.tool_calls present   = good, proceed
# "<tool_call>" in the content = template bug — try `--jinja` / a Qwen3.5-3.6 template substitute

cd benchmark
python3 run.py --models ornith-1.5:35b,qwen3-coder:30b
```

### 2. Laguna XS 2.1 `nvfp4` — newly plausible after an 8-week blocking bug may have been fixed upstream

Unchanged model substance: 33B total / 3B active MoE, OpenMDW-1.1, 262K context, 70.9% SWE-bench
Verified / 63.1% Multilingual / 47.6% SWE-bench Pro (vendor-published, real agentic harness
methodology per prior reports — Laude Harbor + Poolside's `pool`). `laguna-xs-2.1:nvfp4` = 20 GB.

**What's new:** the macOS/Metal "may return empty output" bug that has blocked this model for eight
straight weeks traces to a specific root cause that appears to have been fixed. **llama.cpp PR
#26223** ("metal: fix NaN in `mul_mm_id` when activations exceed f16 range"), merged **2026-09-16**,
fixes exactly this failure mode: Metal's `mul_mm_id` kernel narrows activations to `half`, and
Laguna's large activations overflow f16's ~65504 ceiling, producing `inf` → `NaN` propagation across
the whole accumulator tile — which reads as empty/garbage output. This landed in **llama.cpp v0.5.0
(23 Sep)**, and **Ollama v0.34.4 (also 23 Sep) bumped its llama.cpp dependency the same day**, so it
plausibly carries the fix.

**Reasons for caution, not optimism yet:** the Ollama library page for this model still shows the old
"the Ollama team is currently investigating" warning verbatim — that's likely just a stale vendor page
rather than proof the bug persists, but nobody has posted an independent confirmation that it actually
works post-v0.34.4. This is a "go find out" candidate, not a "confirmed working" one.

```bash
ollama --version                    # expect >= 0.34.4 (ships the llama.cpp fix, unconfirmed in practice)
ollama pull laguna-xs-2.1:nvfp4
ollama run laguna-xs-2.1:nvfp4 "write a python function that reverses a string"
# Real output => promote to top pick next week, run through run.py properly.
# Still empty => the fix didn't propagate as hoped; drop back to parked.
```

### 3. Qwen3.8-27B `27b-mlx` — unchanged, carried as the cheap secondary MLX arm

Nothing new on the model itself this week. Still 27B dense, Apache 2.0, 262K context, vendor
Terminal-Bench 2.1 73.0, no SWE-bench Verified published (still true after a fresh check — a 27 Sep
BenchAlign general-capability leaderboard entry ranks it 55.35/100 overall, which is not a coding
signal). A 16 Sep independent quantization-fidelity check found 96.0% top-1 token agreement at 4-bit
dynamic / 99.3% at 8-bit vs full precision — reassuring on quant quality, not new information about
coding capability. Carried caveats unchanged: do not pull `:latest` or any `-mtp-` tag (MTP GGUF drops
to ~5 tok/s on this hardware class); reasoning effort defaults to `xhigh`.

```bash
ollama pull qwen3.8:27b-mlx     # 18 GB — NOT :latest, NOT any -mtp- tag
python3 run.py --models qwen3.8:27b-mlx,qwen3-coder:30b
```

## Stretch tier

Nothing newly qualifies for stretch tier (38-42 GB) this week. Xing4.0-29B-A4B and Ternary Bonsai 2
27B would both land comfortably under 38 GB *if* they became runnable (19 GB and 5.9 GB respectively)
— they're blocked on tooling, not on memory footprint, so they stay in "not recommended" below rather
than stretch tier.

## Not recommended right now

### Xing4.0-29B-A4B — more review activity, still zero Ollama path

Unchanged size/licence/architecture from `candidates-2026-09-21.md` (29B total / 4B active MoE,
Apache 2.0, mHC + MLA + MTP, ~19 GB at IQ4_NL — would comfortably fit). **What changed:** llama.cpp PR
#29012 (the original xing4 architecture port) picked up a second PR, **#29141**, from `fairydreaming`
— a known MoE-architecture contributor — described as a cleanup/refactor that reuses existing
`dsv4_hc` hyperparameter plumbing. That's real maintainer engagement, a step up from last week's "zero
reviews, one participant." It is still **unmerged**, and **no Ollama tag exists** because Ollama's
engine has no `xing4` architecture support until llama.cpp lands it. China Telecom's own PR numbers
(IQ4_NL perplexity delta +0.10 vs F16, ~1%) are vendor/author-published, not independent. **Verdict:
watch, do not pull.** Revisit when either PR merges and an Ollama tag follows.

### Ternary Bonsai 2 27B — a real upstream PR exists now, but it's CPU-only

Unchanged model substance (PrismML, Apache 2.0, ternary recompression of Qwen3.8-27B, 54 GB → 5.9 GB).
**What changed:** a third party (not PrismML) opened **llama.cpp PR #29077** ("add PQ2_0 and PTQ1_0
ternary types"), with companion **issue #29058** tracking demand. **The blocker moved, it didn't
close:** the PR's own description states it is **CPU-only** — no Metal, CUDA, Vulkan, or SYCL kernel
support — with GPU kernels described as "the next step." A separate open Ollama issue (#18521) confirms
Ollama can't even import these tensor files today regardless of llama.cpp status. On this M4 Pro,
CPU-only inference on a 27B-class model is not a serious option. **Verdict: watch, do not pull** — the
upside (5.9 GB, 98.2%-of-baseline quality per vendor numbers) is real if the GPU kernels land, but
that is not this week's news.

### Xiaomi MiMo-V2.6-Pro / MiMo-V2.6-Flash — confirmed far over the ceiling

Open-sourced 2026-09-22, MIT licence, native omnimodal, 1M context. Pro = 1.02T total / 42B active;
Flash = ~309-310B total / ~15B active. **Flash alone needs an estimated 155+ GB even at Q4** — not
viable on 48 GB at any quantization this repo would consider. Vendor claims of RL-training gains are
not independently reproduced per available coverage. Noted for completeness; not tracked further
unless a drastically smaller distillation appears.

### No new fit-able release this window

Checked and came up empty: Qwen (Qwen3.8-Flash-Next and Qwen3.8-Omni-Flash shipped 18 Sep but are
multimodal-focused releases with no size or SWE-bench signal surfaced, and predate this window's
start by three days anyway), Mistral, GLM/Zhipu, Gemma, DeepSeek, Kimi, gpt-oss org pages, and a
GitHub trending AI-releases digest (2026-09-28) that showed zero new LLM-weights repos trending this
week. Aider polyglot and SWE-bench Verified leaderboards (llm-stats.com) show no new sub-42GB
open-weight entry either.

### Carried from previous weeks, unchanged

**Nemotron 3.5 Lightning 30B-A3B** (deprioritised — SWE-bench Verified is a wash with the champion,
lowest Terminal-Bench score of any candidate seen), **North Mini Code 1.0**, **DeepSeek-V4.1-Flash**,
**Sakana AI Fugu Max/Ultra v2**, **GLM-5.3 / GLM-5.3-Flash**, **Tencent Hy4 preview**,
**Qwen3.8-Flash-Next** (base model, over ceiling), **Gemma 4 31B** (fits, wash on quality), **Ornith
1.5-9B / -397B**, **Qwen3.6-35B-A3B**, **Muse Glimmer 30B**, **KAT-Coder-V2.5**, **Qwen3-Coder-Next**,
**Pokee-Isaac 28B**, **MiniMax H3**. See `candidates-2026-07-27.md` through `candidates-2026-09-21.md`
for background — none had a status change this week.

### Over the memory ceiling (unchanged)

**Laguna S 2.1 (118B-A8B)**, **Kimi K2.6/K3**, **GLM-5.1/5.2/5.3**, **MAI-Code-1-Flash (137B)**,
**MiniMax M3 (428B)**, **DeepSeek V4/V4.5/V4-Pro/V4-Flash/V4.1-Flash**, **Mistral Small 4
(119B/22B)**, **Qwen3.8-Max (2.4T-A95B)**, **Qwen3.5-397B**, **MiMo-V2.6-Pro/Flash** (new this week,
see above).

## Environment: two more Ollama releases this week

- **v0.34.3 (19 Sep)** — `GET /api/show` advertises per-model thinking controls/defaults; Nemotron H
  vision on Apple Silicon via MLX; macOS window fix; HF pull fix. (Reported last week as an rc; now
  confirmed shipped.)
- **v0.34.4 (23 Sep, Latest)** — faster Qwen3.8 prompt processing; Gemma 4 auto image-resolution
  selection on Apple Silicon; updated llama.cpp/MLX/XGrammar dependencies — **this is the release that
  plausibly carries the Laguna XS 2.1 Metal fix** (see candidate 2).
- **DFlash2 (PR #17865): still not in an official tagged release.** An independent contributor claims
  a working out-of-tree port (44 tok/s on Qwen3.8-27B, M5 Pro) via a personal social-media post — not
  evidence the mainline PR merged, and no mention of DFlash2 in the official v0.34.3/v0.34.4 release
  notes. Treat as unmerged until it appears in an Ollama changelog.

`baseline.md` is still stale on the environment line (records Ollama 0.30.10 / macOS 26.5.1; the
2026-08-11 run recorded 0.32.8; **Latest is now 0.34.4**).

## Suggested next step

Two candidates are worth actually pulling this week — one carried forward, one newly unblocked:

```bash
# 1. Upgrade first
ollama --version                    # expect >= 0.34.4

# 2. Pull both
ollama pull ornith-1.5:35b          # 23 GB GGUF — mandatory tool-call check, see candidate 1
ollama pull laguna-xs-2.1:nvfp4     # 20 GB — the empty-output bug may be fixed as of this version

# 3. Confirm Laguna actually produces output before wiring it into run.py
ollama run laguna-xs-2.1:nvfp4 "write a python function that reverses a string"

# 4. Run whichever (or both) produce real output against the champion
cd benchmark
python3 run.py --models ornith-1.5:35b,laguna-xs-2.1:nvfp4,qwen3-coder:30b
```

If bandwidth only allows one: **Ornith first** — it has four-plus weeks of accumulated evidence
(including now a real, if M4-Max-not-M4-Pro, speed data point) and no fresh reason for doubt. Laguna
is the higher-uncertainty bet (the fix is inferred from a matching bug signature and a same-day
dependency bump, not confirmed working) but costs only a few minutes to find out.

Same five things as always to record, since `run.py` does not capture them:

1. Sampling parameters and context length actually used, per model.
2. Whether Ornith's tool-call check passed structured `tool_calls` or fell back to raw `<tool_call>`
   text — and if the latter, whether `--jinja` or a substitute template fixed it.
3. Whether Laguna produced real output at all before wasting a full harness run on it.
4. The thinking/reasoning default each model used (Ornith: on by default; Qwen3.8: `xhigh`).
5. Whether any completion came back empty, and at what prompt length.

## What this report cannot tell you

- **Ornith will almost certainly score 7/7 on the current 7-task suite**, like every model in the last
  several runs. That is not evidence of equivalence with the champion — see `baseline.md` and
  `benchmark/tasks/README.md` → "Ideas for expanding the dataset." This is now eleven-plus weeks of
  scouting without a single candidate actually benchmarked on this machine; the harder-tasks work
  remains the binding constraint on the whole exercise.
- **No M4 Pro-specific number exists for Ornith anywhere as of 2026-09-28.** The M4 Max data point
  this week is the closest proxy found in the series' history, but M4 Max has materially more memory
  bandwidth — don't extrapolate the 37-72 tok/s figure directly onto this machine.
- **Whether the Laguna fix actually works is unconfirmed.** The chain of evidence (matching bug
  signature → merged PR → shipped in a dependency bump) is plausible but nobody has run it and
  reported back. Test before trusting.
- **This week's research could not directly fetch huggingface.co, ollama.com, or x.com pages** (tool
  restriction); figures sourced from those domains below rely on search-result snippets rather than a
  full page read. Treat exact figures quoted from them — download counts, the independent DFlash2
  port claim — as softer than the GitHub-sourced findings (llama.cpp/Ollama PRs and issues), which
  were read directly.
- **Coding leaderboards remain low-signal for this size class.** Aider polyglot still has no row for
  any candidate in this report; SWE-bench Verified's standardized-scaffold numbers for open-weight
  MoE models (e.g. a cited 38.7% for a much larger Qwen3-Coder variant) don't reconcile cleanly with
  the vendor numbers this report otherwise uses, and that discrepancy is noted rather than resolved.

## Sources

- [Release v0.34.4 — ollama/ollama (23 Sep, **Latest**; faster Qwen3.8 prompt processing, Gemma 4 auto image-resolution on Apple Silicon, updated llama.cpp/MLX/XGrammar — the release that plausibly carries the Laguna Metal fix)](https://github.com/ollama/ollama/releases/tag/v0.34.4)
- [Release v0.34.3 — ollama/ollama (19 Sep; `GET /api/show` thinking-controls metadata, Nemotron H vision on Apple Silicon via MLX, macOS window fix, HF pull fix — confirmed shipped, was rc last week)](https://github.com/ollama/ollama/releases/tag/v0.34.3)
- [metal: fix NaN in mul_mm_id when activations exceed f16 range — ggml-org/llama.cpp PR #26223 (merged 2026-09-16; matches Laguna XS 2.1's macOS/Metal empty-output symptom exactly)](https://github.com/ggml-org/llama.cpp/pull/26223)
- [laguna-xs-2.1:nvfp4 — Ollama library (page text unchanged, still shows the old "investigating" empty-output warning — likely stale, not proof the bug persists)](https://ollama.com/library/laguna-xs-2.1:nvfp4)
- [chengyixu/ornith-256k — GitHub (independent LocalMoE study, MIT; **first real Apple Silicon decode numbers for Ornith-1.5-35B-A3B, on an M4 Max**: 37-72 tok/s, 0.04s TTFT, 10-14x agent-task speedup vs dense baseline; speculative decoding tested and rejected on this MoE shape)](https://github.com/chengyixu/ornith-256k)
- [ornith-ai/Ornith-1.0-35B — Hugging Face discussion #10 (chat-template `raise_exception` bug breaking tool-calling under llama.cpp/LM Studio/Ollama, reported against 1.0 not 1.5; community `--jinja` / template-substitution workaround)](https://huggingface.co/ornith-ai/Ornith-1.0-35B/discussions/10)
- [Ornith-1.5-35B-A3B Benchmarks — MindStudio (reproduces DeepReinforce's own vendor comparison table; no independent reproduction of the 79.0 SWE-bench Verified figure found anywhere)](https://www.mindstudio.ai/blog/ornith-1-5-35b-a3b-benchmarks)
- [Add Support for Xing4.0 — ggml-org/llama.cpp PR #29012 (still open/unmerged)](https://github.com/ggml-org/llama.cpp/pull/29012)
- [Add Support for Xing4.0 (cleanup) — ggml-org/llama.cpp PR #29141 (new this week, by fairydreaming — a known MoE-architecture contributor; refactors #29012 to reuse dsv4_hc hyperparameter plumbing; still unmerged)](https://github.com/ggml-org/llama.cpp/pull/29141)
- [China Telecom AI officially releases Xing4.0-29B agentic large model — GlobeNewswire, 2026-09-22 (vendor press release; SWE-bench Verified 75.0 claimed)](https://www.globenewswire.com/news-release/2026/09/22/3365958/0/en/china-telecom-ai-officially-releases-xing4-0-29b-agentic-large-model-for-single-gpu-deployment.html)
- [ggml : add PQ2_0 and PTQ1_0 ternary types — ggml-org/llama.cpp PR #29077 (new this week; explicitly CPU-only, no Metal/CUDA/Vulkan/SYCL kernels yet — "next step")](https://github.com/ggml-org/llama.cpp/pull/29077)
- [Feature Request: Support Prism PQ2_0 ternary types — ggml-org/llama.cpp issue #29058 (companion tracking issue for the Ternary Bonsai 2 quant format)](https://github.com/ggml-org/llama.cpp/issues/29058)
- [Support Prism ternary GGUFs — ollama/ollama issue #18521 (Ollama import fails on these tensor files regardless of llama.cpp status)](https://github.com/ollama/ollama/issues/18521)
- [Xiaomi introduces MiMo-V2.6 series open-source AI model family — SiliconANGLE, 2026-09-22 (Pro 1.02T/A42B, Flash ~309-310B/A15B, MIT, 1M context — both far over this machine's ceiling)](https://siliconangle.com/2026/09/22/xiaomi-introduces-mimo-v2-6-series-open-source-ai-model-family/)
- [Xiaomi open-sources MiMo-V2.6 models after scaling reinforcement learning — TechNode, 2026-09-22 (independent corroboration of size/licence)](https://technode.com/2026/09/22/xiaomi-open-sources-mimo-v2-6-models-after-scaling-reinforcement-learning/)
- [AI Open Source Trends Weekly Digest — agents-radar issue #1604, GitHub (2026-09-28; zero new LLM-weights repos trending this week, all trending AI repos are agent-harness/memory/voice tooling)](https://github.com/kakapez/agents-radar/issues/1604)
- [Aider-Polyglot leaderboard — llm-stats (re-checked; no row for any candidate in this report)](https://llm-stats.com/benchmarks/aider-polyglot)
- [SWE-bench Verified leaderboard — llm-stats (re-checked; no new sub-42GB open-weight entry this window; standardized-scaffold numbers for open-weight MoE models don't reconcile cleanly with vendor figures used elsewhere in this report)](https://llm-stats.com/benchmarks/swe-bench-verified)
