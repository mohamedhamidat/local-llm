# Candidate scouting report — 2026-09-21

Baseline: `qwen3-coder:30b` (~50.3% SWE-bench Verified, ~18 GB, 69.4 tok/s / 1.63s TTFT on the
2026-08-11 run). Still champion — nothing has been pulled or benchmarked since. See `baseline.md`.

Window covered: **2026-09-14 → 2026-09-21** (research ran 21–22 Sep; the file keeps the Monday
cadence of the series).

Busier week than the last three. Four things:

1. **The MLX route to Ornith opened — and half of it was available all along.** Last week's report
   closed with "there is no `-mlx` tag, so the GGUF path is what `run.py` will measure". That is now
   wrong, for two reasons of unequal novelty: **Ollama v0.34.1 (14 Sep) promoted MLX-safetensors
   `ollama create` out of experimental** (genuinely new), and **ornith-ai has published first-party
   MLX weights since 2026-08-20** — `-MLX`, `-MLX-4bit`, `-MLX-6bit`, `-MLX-8bit`, dated the same day
   as the base model. **This report series missed those for four weeks.** Combined, you can now build
   a local `ornith-1.5:35b-mlx`. There is a real catch — see below.
2. **Three new open-weight releases in the window that fit the ceiling**, none of them runnable
   through Ollama today: **Xing4.0-29B-A4B** (China Telecom, 17–18 Sep, Apache 2.0, 29B/A4B),
   **Ternary Bonsai 2 27B** (PrismML, 17 Sep, Apache 2.0, **5.9 GB**), and **Edge0-35B-A3B-preview**
   (16–17 Sep, Apache 2.0, SSD-streaming framework). All three are in stretch tier with reasons.
3. **Somebody finally published an M4 Pro measurement** — Edge0's authors, on a Mac mini M4 Pro
   24 GB. It is for their own framework and a different model, so it does not close this repo's gap,
   but the ten-week "nobody has an M4 Pro number" line needs qualifying.
4. Ollama shipped **v0.34.1**, **v0.34.2** and **v0.34.3-rc1**. The Ornith and Laguna library pages
   were re-verified and are unchanged apart from download counts.

**Methodology note, because it caused a miss this week.** The first draft of this report concluded
"nothing open-weight and locally fit-able shipped between 14 and 21 Sep", on the strength of the
LLM Gateway release timeline and llm-stats. Both are API-catalogue trackers: they only list models
their operators serve, and neither has a row for Xing4.0, Ternary Bonsai 2 or Edge0. A verification
pass over Hugging Face trending and arXiv found all three. **Treat gateway timelines as evidence of
what shipped, never as evidence of what did not.**

Carried-over, still-untested queue: **Ornith-1.5-35B-A3B**, **Qwen3.8-27B**, **Nemotron 3.5
Lightning 30B-A3B** (deprioritised), **North Mini Code 1.0**. See `candidates-2026-08-24.md`.

`baseline.md` is still stale on the environment line (records Ollama 0.30.10 / macOS 26.5.1; the
2026-08-11 run recorded 0.32.8; **Latest is now 0.34.2**).

## Headline: the four-week-old "Ornith is GGUF-only on this chip" problem now has a workaround

The reason Ornith has sat untested is not bandwidth — it is that the only Ollama-native path was a
23 GB GGUF whose Apple Silicon throughput nobody has ever measured, on a backend (Metal/llama.cpp)
that has repeatedly underperformed MLX on this exact class of MoE model. The 2026-08-11 run measured
that gap directly on Muse Glimmer: **13.7 tok/s GGUF vs 25.0 tok/s MLX**, same model, same machine.
Ollama issue #17776 measured the same shape on Qwen3.8-27B (11.78 GGUF vs 20.26–38.36 MLX).

As of this week you can build the MLX arm yourself rather than waiting for a tag. That converts the
Ornith test from "one number of unknown quality" into "the comparison that actually settles it."

**The catch, and it is the important part of this report:** creating a model from MLX safetensors
means *you* supply the chat template. You are no longer inheriting whatever template the official
GGUF embeds. Last week's tool-call check (does the response carry structured `tool_calls`, or raw
`<tool_call>` XML in `content`?) therefore stops being cheap insurance and becomes **mandatory** on
the MLX arm — `run.py` scores `get_weather` on exactly that, and a missing template would read as
Ornith failing tool-use. Run the check on both arms.

## Recommended to test now

### 1. Ornith-1.5-35B-A3B — still the top pick; now test it twice, GGUF *and* MLX

Model substance is unchanged from `candidates-2026-08-24.md` / `-09-07.md` / `-09-14.md`:
DeepReinforce / ornith-ai, released **2026-08-19**, **MIT licence**, **34.7B total / ~3B active
MoE** (`qwen3_5_moe`), **262,144-token context**, vendor **79.0 SWE-bench Verified** (vs the
champion's ~50.3), 59.6 SWE-bench Pro, 67.8 Terminal-Bench 2.1 (Terminus-2) / 68.5 via Claude Code.

**Ollama library page re-verified 2026-09-21 and unchanged:** `ornith-1.5:35b`, **23 GB**, 256K,
Text + Image, digest `9f3b89b25219`, "Updated 1 month ago". Still exactly three tags
(`9b` 6.6 GB / `35b` 23 GB / `397b` 242 GB), still **no `:latest`**, still **no `-mlx`**. Downloads
**312K → 332.6K** — steady, no second wave.

**What is new — or newly discovered — this week:**

- **First-party MLX weights exist — and have since 2026-08-20.** `ornith-ai` publishes
  `Ornith-1.5-35B-A3B-MLX`, `-MLX-4bit`, `-MLX-6bit` and `-MLX-8bit` (plus four 9B siblings) in an
  `Ornith-1.5-MLX` collection, all dated the same day as the base model. **This is a four-week miss
  by this report series, not a new development** — previous reports stated "no `-mlx` exists" on the
  strength of the Ollama library page alone and never checked the model's own HF org. Hugging Face's
  hardware panel states the 4-bit build directly: **4-bit · MLX · 19.5 GB** — *smaller* than the
  23 GB Ollama GGUF tag, and comfortably inside the daily-driver band. 194k downloads.
- **Ollama v0.34.1 makes `ollama create` from MLX safetensors non-experimental**, which is what makes
  those weights usable through `run.py` without changing the harness. (The same release moved the
  *other* direction for GGUF: creating GGUF models now requires llama.cpp tooling for safetensor
  conversion and quantization. Irrelevant here — you are pulling a prebuilt GGUF, not making one.)
- **First real Apple Silicon quality-and-speed data for this model, though not on this chip.**
  llm-bench.io has two community oMLX runs of **Ornith-1.5-35B-A3B-MLX-8bit on an Apple M5 Max
  64 GB**: **100.7 tok/s peak / 96.7 avg, TTFT 443–488 ms, 35.3–36.9 GB resident**, with an
  LLM-judged quality breakdown (overall 82.0, code 81.7, **agent workflow 77.6**, and note the wide
  P5–P95 band on agent: 73.1–82.0 across just two runs). Read this carefully:
  - It is **MLX, not GGUF** — so it says nothing directly about the 23 GB tag.
  - It is an **M5 Max**, a materially faster chip than an M4 Pro with more memory bandwidth. Do not
    expect ~97 tok/s here. It is an upper bound, not a forecast.
  - **n=2, community-submitted, LLM-judged quality.** The agent-workflow spread (73.1 → 82.0) is
    wider than the gap between most candidates in this report. Treat the quality column as colour.
  - The useful part is the **35.3 GB at 8-bit** figure: it lands at the top of this repo's 32–38 GB
    daily-driver band *before* KV cache, which makes 8-bit MLX a bad fit for a 48 GB machine that
    also runs a desktop. **4-bit or 6-bit MLX is the sensible arm here**, not 8-bit.
- **⚠️ Template responsibility moves to you on the MLX arm.** See the headline section. Non-optional.
- **Unchanged risks:** the GGUF tag is ~22 GB of language model plus a ~903 MB BF16 vision projector,
  and whether Ollama loads it eagerly is still unanswered (Muse Glimmer went 14.4 → 3.67 tok/s when
  its projector loaded — **suspect this first if tok/s is absurdly low**). Thinking is on by default;
  `think: false` in the API or `/nothink` in the system prompt disables it, at some cost to
  multi-step quality. The llama.cpp **#27442** Metal empty-output claim remains unverified at source
  for a second week — keep the precautionary ≤16,384 context cap on the GGUF arm.
- **Still no independent M4 Pro number for either backend, from anyone.** Week ten.

```bash
# 0. Upgrade — v0.34.2 is Latest (the 2026-08-11 run recorded 0.32.8)
ollama --version                    # expect >= 0.34.2

# --- Arm A: the official GGUF tag (what previous reports planned) ---
ollama pull ornith-1.5:35b          # 23 GB, Q4_K_M
ollama show ornith-1.5:35b --parameters    # record what v0.33.3+ picked up from GGUF metadata

# --- Arm B: MLX, built locally (new this week) ---
# pull the first-party MLX weights, then create a local tag
huggingface-cli download ornith-ai/Ornith-1.5-35B-A3B-MLX-4bit --local-dir ./ornith-mlx-4bit
#   Modelfile: FROM ./ornith-mlx-4bit   + a TEMPLATE that emits tool calls (see check below)
ollama create ornith-1.5:35b-mlx-local -f Modelfile

# --- Mandatory on BOTH arms: does a tools request come back structured? ---
curl localhost:11434/api/chat -d '{
  "model": "ornith-1.5:35b",
  "messages": [{"role":"user","content":"What is the weather in Paris?"}],
  "tools": [{"type":"function","function":{"name":"get_weather",
    "parameters":{"type":"object","properties":{"city":{"type":"string"}},"required":["city"]}}}],
  "stream": false
}'
# -> message.tool_calls present            = good, proceed
# -> "<tool_call>" text in message.content = template problem, NOT a model problem

# --- Run ---
cd benchmark
python3 run.py --models ornith-1.5:35b,ornith-1.5:35b-mlx-local,qwen3-coder:30b
#   keep context <= 16384 on the GGUF arm (precautionary; see Metal note above)
```

If the MLX build turns out to be more fiddly than the 20 minutes it looks like, **run Arm A alone
and ship the number.** Ten weeks of scouting with zero candidates benchmarked is the actual problem;
a single GGUF data point beats another week of deferral.

### 2. Qwen3.8-27B `27b-mlx` — unchanged, and now the cheaper of the two MLX arms

Nothing new on the model. Carried forward: 27B dense, Apache 2.0, 262K native, Gated DeltaNet linear
attention, vendor Terminal-Bench 2.1 **73.0** / SWE-bench Pro **61.7** / LiveCodeBench v6 **90.3**,
no SWE-bench Verified published. Two converging speed sources for this machine's exact config
(measured 11.78 tok/s GGUF via Ollama #17776; estimated ~14 tok/s via LLMCheck) against **20.26–38.36
tok/s measured on MLX** — so the `-mlx` tag is the only arm worth pulling.

Its relative value went *up* slightly this week for a procedural reason: it ships as a ready-made
`-mlx` tag, so it gives you a working MLX comparison arm even if the hand-built Ornith MLX model
fights you.

All carried caveats still apply: **do not pull `:latest` or any `-mtp-` tag** (MTP GGUF drops to
5.14 tok/s); reasoning effort defaults to **`xhigh`** and `run.py` sets nothing; `preserve_thinking`
accumulates think blocks across turns; the 1M context is static YaRN; a vision projector (~0.9 GB)
is bundled.

```bash
ollama pull qwen3.8:27b-mlx     # 18 GB — NOT :latest, NOT any -mtp- tag
python3 run.py --models qwen3.8:27b-mlx,qwen3-coder:30b
```

### 3. Nemotron 3.5 Lightning 30B-A3B — control arm only; drop it first if bandwidth is tight

Unchanged and still deprioritised: SWE-bench Verified 51.56/52.80 is a wash with the champion,
Terminal-Bench 2.1 of 24.58 is the lowest of any candidate here, and NVIDIA positions it as an
*execution-layer* model beneath a smarter orchestrator. Its diagnostic value (a second 3B-active MoE
arm) is duplicated by Ornith. Tags unchanged: `nemotron-3.5-lightning:30b-mlx` / `30b-a3b-mlx` /
`30b-a3b-nvfp4` = 23 GB, 256K; `:latest` / `:30b` = 25 GB, 1M context.

## Stretch tier

### Xing4.0-29B-A4B — best of the three new releases on paper, blocked on llama.cpp

China Telecom AI (the Xing series, formerly TeleChat), **released 2026-09-17 or -18** (AlphaSignal's
coverage timestamps to ~17 Sep; llama.cpp PR #29012, opened 17 Sep, still described it as "scheduled
to be open-sourced soon"), **Apache 2.0**.

- **29B total / 4B active** MoE — 40 layers, hidden size 3584, **64 routed experts + 1 shared**, 4
  active per token. At Q4 that is roughly **17–18 GB**, i.e. comfortably inside the daily-driver band
  and *smaller* than the current champion's footprint.
- **256K native context, extensible to 512K.** Architecture is **mHC (hyper-connections) + MLA +
  MTP** — MLA compresses the KV cache, which is the right trade for long agent traces on a shared
  memory pool.
- Notable provenance: trained end-to-end on **Huawei Ascend 910C NPUs** via MindSpore/MindFormers
  rather than CUDA. Interesting, irrelevant to inference here.
- **Vendor-published benchmarks, all self-reported by China Telecom, none third-party reproduced.**
  Against Gemma4-26B-A4B and Qwen3.6-35B-A3B: **Terminal-Bench 2.1 57.50** (vs Qwen3.6 51.50,
  Gemma4 30.00), **Claw-Eval 76.55** (74.54 / 71.49), **DeepresearchBII 60.80** (59.70 / 39.30),
  **SWE-bench Verified 75.00** (loses to Qwen3.6's 76.00), SWE-bench Multilingual 66.00 (loses to
  67.20), Tau3-Bench 64.63 (loses to 67.20), AIME2026 90.00 (loses to 92.70).
  Read that pattern honestly: **it is a terminal/agent specialist that loses to its own comparison
  set on code editing and tool use.** Against *this repo's* champion (~50.3 SWE-bench Verified) it is
  far ahead; against Ornith's claimed 79.0 it is behind on the axis this repo cares most about.

**Why it is not in "test now": it does not run, and probably will not soon.** Upstream llama.cpp has
no `xing4` architecture — mHC plus MLA with non-standard embedding head dimensions is not implemented
by any existing arch, and a stock build fails to load the GGUFs. Support is **PR #29012**
(`shuxiaoqiong`, branch `xing4_0-port`, opened 17 Sep): **Open, 11 commits, zero reviews, one
participant**, and flagged twice by llama.cpp's automated checker — "Multiple backend changes in one
PR" and "Large PR … maintainers may not be able to review this PR as-is". It needs two approving
reviews. The same author has an earlier, also-unmerged PR #28156 for XingChen4. Community GGUF repos
exist (several, of unverified provenance) requiring the author's custom build. A search of the full
Ollama library returns **zero occurrences of "xing"**.

**Verdict: watch, do not pull, and do not expect movement for weeks.** The PR's review posture is the
binding constraint, not the model. Revisit when #29012 lands *and* appears in a tagged Ollama release,
or an official Ollama tag shows up. Still worth the tracking cost — it is a credible sub-30B
Apache-2.0 agentic release at a smaller footprint than the current champion.

### Ternary Bonsai 2 27B — 5.9 GB and 98.2% of Qwen3.8-27B, blocked on a llama.cpp fork

PrismML, **released 2026-09-17**, **Apache 2.0**. A ternary recompression of Qwen3.8-27B: matrix
weights in {−1, 0, +1} in a fixed rotated basis with FP16 group scales, **54 GB → 5.9 GB (~1.76 bpw)**.
Keeps the 262K context, text+image, thinking mode and **tool calling**. Vendor 20-benchmark
thinking-mode aggregate **83.9 vs 85.4** for the FP16 baseline — **98.2% retention at a ninth of the
size**, with coding and math reported as level with the original. Claimed speeds: 46.8 tok/s on an
M5 Max, 143 tok/s on an RTX 5090; MLX kernels exist for Mac. Widely covered (PR Newswire, MarkTechPost,
DataNorth), so not a single-source claim — but every quality and speed number is PrismML's own.

If those numbers held on this machine it would be remarkable: the base model's Apple Silicon problem
is throughput, and 5.9 GB resident would leave the entire memory budget free for context.

**Why it is not in "test now": Ollama cannot load it.** The model card warns that **stock llama.cpp
either rejects the files or loads them and produces garbage** — the ternary kernels live in PrismML's
own fork and are not upstream. Until they land, Ollama, LM Studio and everything else in this repo's
path are out. `run.py` goes through Ollama.

**Verdict: watch, and watch harder than Xing4.0.** The blocker is the same kind (custom llama.cpp
fork), but the upside is larger and the claim is more checkable — this is the *same model* as an
existing queue entry, so if it ever becomes loadable, `qwen3.8:27b-mlx` vs Ternary Bonsai 2 27B is a
clean, high-information A/B that even this saturated harness can partly answer on speed alone.

### Edge0-35B-A3B-preview — not a candidate, but the M4 Pro number is worth reading

AutoArk / Edge0, **preview released 16–17 Sep** (arXiv 2609.18063, *"The Other Half of the Memory
Wall: Serving 35B MoEs from SSD with Trained Routing Prediction"*), **Apache 2.0**, framework +
checkpoints + adapters, MLX backend targeting Apple Silicon. Hugging Face's top trending repo on
18 Sep.

Not a model so much as a serving trick: a 4-bit Qwen3.6-35B-A3B checkpoint (19.5 GB) **stays on SSD**,
and a trained per-layer "prerouter" predicts the next layer's expert routing one token ahead so that
only the 4-of-256 routed experts needed are streamed in. A recovery LoRA compensates for the
misprediction loss. Quality 79.2 vs 83.2 fp16 across five benchmarks.

**The number that matters here: measured on a Mac mini M4 Pro, 24 GB** — decode at **14.9–17.7 tok/s
per the model card, 20.4 tok/s per the paper** (the report cannot reconcile these; the paper also
admits a ±40% single-shot spread), in **2.9 GiB of active memory**, versus 3.9 tok/s for the same
weights fully resident on that machine. Prompt processing 113 tok/s cold, 140 warm.

**Why it is not a candidate:** it runs on its own framework with no Ollama path, the card says it is
**not yet optimised for tool use or multi-step planning** (which is two of this repo's three
criteria), and it is explicitly a preview. All numbers are the authors' own.

**Why it is in this report anyway:** this machine has 48 GB, not 24, so the SSD-streaming premise is
solving a problem Mohamed does not have — the interesting part is the *prerouter*, which is a decode
speedup independent of where the weights live. If that technique generalises into MLX or llama.cpp
proper it would matter for every 3B-active MoE in this queue. Track the framework, not the checkpoint.

### DFlash 2 — unchanged, still parked

Merged into llama.cpp 2026-08-27 (corroborated). **Ollama's port, PR #17865, is still not in a tagged
release** — absent from the v0.33.3, v0.34.0, v0.34.1, v0.34.2 and v0.34.3-rc1 changelogs. Honest
multiplier remains
~1.8–2.2×, and the one figure pinned to Apple Silicon (M5 Pro, Qwen3.8-27B Q4_K_M: 10.42 → 18.43–19.31
tok/s) still lands **below plain Ollama-MLX on the same model**. DFlash 2 fixes llama.cpp's weak Metal
autoregressive baseline; it does not beat the MLX path. Park it.

One adjacent note from this week: **v0.34.2 fixed excessive memory growth during long generations with
MLX speculative decoding.** Not DFlash 2, but it is the first sign Ollama is actively maintaining
speculative decoding on the MLX backend — mildly raises the odds the port eventually ships.

### Ornith-1.5-35B-A3B at a better quant — revised guidance

Last week recommended Q6_K (29.2 GB) or Q5_K_M (25.3 GB) on the GGUF side. That still stands, but the
MLX numbers reframe it: **MLX-8bit measured 35.3 GB resident** on the M5 Max runs, which on a 48 GB
machine leaves ~12 GB for macOS, KV cache and everything else — inside the letter of the daily-driver
band and outside its spirit. **MLX-6bit is the better upgrade target if the 4-bit MLX arm wins.**

Standing limitation unchanged: with the 7-task suite saturated at 7/7, this repo cannot measure a
2-point quality difference between quants. It *can* measure what the extra GBs cost in tok/s.

### Laguna XS 2.1 — eighth week, still blocked on macOS

- 33B total / 3B active MoE, OpenMDW-1.1, 262K context, 40 layers (10 global + 30 SWA at a 512-token
  window), FP8 KV cache, 256 experts + 1 shared. 70.9% SWE-bench Verified / 63.1% Multilingual /
  47.6% SWE-bench Pro / 37.5% Terminal-Bench 2.0 — vendor-published but under a real agentic harness
  (Laude Harbor + Poolside's `pool`, 500-step cap, sandboxed, mean pass@1 over 2–5 attempts, with a
  post-hoc reward-hack judge). Still behind Ornith on every comparable axis.
- **Re-verified 2026-09-21: the macOS/Metal warning is present verbatim in both the page banner and
  the readme**, unchanged — *"On macOS/Metal it may currently return empty output; the root cause is
  not yet fully understood and we're investigating it with the Ollama team."* Downloads
  **110.3K → 115.7K**. `:nvfp4` = 20 GB, 736 tensors, quantized with modelopt 0.47.0.dev75.
- Worth noting the readme's own advice, which supports the MLX-probe plan: *"Use Laguna-XS 2.1 with
  Ollama (with MLX support) and the mlx-lm framework for the best experience on your local machine."*
  The broken path is chat on Metal/GGUF; MLX is a different backend.

```bash
ollama pull laguna-xs-2.1:nvfp4
ollama run laguna-xs-2.1:nvfp4 "write a python function that reverses a string"
# Real output => promote to "test now" next week. Empty output => leave it here.
```

  The official `"raw": true` workaround is still useless here — it bypasses the chat template, so it
  would not exercise the tool-call path `run.py` tests.

### Qwen3.8-27B at q8_0 / mxfp8 — 30–32 GB, unchanged, still parked

`27b-q8_0` / `27b-mtp-q8_0` = 30 GB; `27b-mxfp8` (MLX) = 32 GB. Only worth the bandwidth if the
4-bit build wins the harness and you want to isolate quantization quality — which this suite cannot
answer.

## Not recommended right now

### New in the window

- **Jev 1.13** (TypeSafe AI) — **not a coding model and not open weights.** A "System One" structured
  *decision* model: it takes a situation plus a list of allowed actions and returns a typed choice
  with a probability and confidence score, not free-form text. 32K context, hosted API only,
  $0.042/M input. Out of scope entirely. (Release date is reported inconsistently — LLM Gateway says
  15 Sep, secondary coverage says 18 Sep. Immaterial.)
- **Atria Dawn Preview** (Shanghai AI Laboratory, 11–12 Sep; llm-stats lists it as open source) —
  outside this window and never assessed by an earlier report. Flagged here so next week's run
  either sizes it or dismisses it rather than skipping it a third time.
- **Xing4.0-29B-A4B**, **Ternary Bonsai 2 27B**, **Edge0-35B-A3B-preview** — see Stretch tier. All
  three fit the ceiling; none can run through Ollama today.

### Just outside the window, flagged for next week

- **Xiaomi MiMo-V2.6-Pro (1.02T / A42B)** and **MiMo-V2.6-Flash (309B / A15B)** — open-sourced
  **22 Sep**, the day after this window closed. Both far over the 48 GB ceiling, so the verdict is
  almost certainly "note and move on", but they will dominate next week's coverage.

### Carried from previous weeks, unchanged
- **DeepSeek-V4.1-Flash** (10 Sep, MIT) — 552B total / ~8B active at prefill, ~16B at decode. Not a
  candidate at any quant on 48 GB.
- **Sakana AI Fugu Max + Fugu Ultra v2** (11 Sep) — an orchestrator over a pool of other models,
  hosted API only, no weights, not available in the EU/EEA.
- **GLM-5.3** (28 Aug, 753B, bespoke licence) and **GLM-5.3-Flash** (320B/A18B, MIT, 26 Aug,
  ~328 GB native FP8) — both far over the ceiling.
- **Tencent Hy4 preview** (770B / 49B active) and **Qwen3.8-Flash-Next** (125B / 6B active, ~75 GB
  floor) — over the ceiling. `qwen4_exp` remains the architecture to watch.
- **Gemma 4 31B** (`ollama pull gemma4`, ~19 GB Q4) — fits, wrong axis: ~52.0 SWE-bench Verified (a
  wash with the champion). Xing4.0's comparison table this week is another data point against it —
  Terminal-Bench 2.1 of 30.00 vs Xing4.0's 57.50 and Qwen3.6's 51.50.
- **Ornith-1.5-9B** (6.6 GB) — failed an independent agentic hands-on outright.
- **Ornith-1.5-397B** (242 GB), **Qwen3.6-35B-A3B** (fallback; beaten by Ornith at the same shape),
  **Muse Glimmer 30B** (settled 2026-08-11; re-enters only via DFlash 2), **North Mini Code 1.0**
  (67.6 / 40.2 / 36.0), **KAT-Coder-V2.5** (35B-A3B, 69.40 SWE-bench Verified, still no official
  Ollama tag), **Qwen3-Coder-Next**, **Pokee-Isaac 28B** (weights unpublished), **MiniMax H3**
  (licence excludes US/EU commercial use), **OX Alpha** (resolved as GLM-5.3-Flash).

### Over the memory ceiling (unchanged)
**Laguna S 2.1 (118B-A8B)**, **Kimi K2.6 / K3**, **GLM-5.1 / 5.2 / 5.3**, **MAI-Code-1-Flash (137B)**,
**MiniMax M3 (428B)**, **DeepSeek V4 / V4.5 / V4-Pro / V4-Flash / V4.1-Flash**, **Mistral Small 4
(119B/22B)**, **Qwen3.8-Max (2.4T-A95B)**, **Qwen3.5-397B**. See `candidates-2026-07-27.md` and later.

## Environment: three Ollama releases this week

- **v0.34.1 (14 Sep)** — **MLX-safetensors `ollama create` is no longer experimental** (the enabling
  change for the Ornith MLX arm above); **GGUF model creation now requires llama.cpp tooling** for
  safetensor conversion and quantization; **improved MLX memory handling on Apple Silicon**; runaway
  repeat-token detection now needs 100 repeat tokens (fewer false positives — relevant if any task
  ever tripped it); `/api/tags` much faster on large libraries (3.1s → 294ms cold); model capabilities
  reported consistently.
- **v0.34.2 (15 Sep, Latest)** — first-run setup flow with sign-in-or-continue-locally; `ollama://apps`
  deep link; **fixed excessive memory growth during long generations with MLX speculative decoding**;
  llama.cpp updated.
- **v0.34.3-rc1 (19 Sep, pre-release — not Latest)** — `GET /api/show` now advertises per-model
  thinking controls and defaults (useful: it would answer "what is this model's thinking default?"
  without a guess, one of the five things the run notes have to capture by hand); **Nemotron H vision
  models on Apple Silicon via MLX**; a macOS window fix; a Hugging Face pull fix. Release candidate —
  do not upgrade to it for a benchmark run you intend to cite.

**No new fit-able model architecture shipped in any of the three.** Notably, **`xing4` is in none of
them**, and neither is PrismML's ternary kernel set — which is the whole reason both sit in stretch
tier. **DFlash 2's Ollama port (PR #17865) is also absent from all three**, including the rc.

## Suggested next step

```bash
# 1. Upgrade — v0.34.2 is Latest (the 2026-08-11 run recorded 0.32.8)
ollama --version                    # expect >= 0.34.2

# 2. Pull
ollama pull ornith-1.5:35b          # 23 GB GGUF — no :latest, no -mlx tag
ollama pull qwen3.8:27b-mlx         # 18 GB MLX — do NOT pull :latest or any -mtp- tag

# 3. Optional but high-value: build the Ornith MLX arm (new — see candidate 1)
#    ornith-ai/Ornith-1.5-35B-A3B-MLX-4bit  (~19.5 GB)  ->  ollama create

# 4. MANDATORY on every arm: confirm structured tool_calls come back (see candidate 1)

# 5. Run against the champion
cd benchmark
python3 run.py --models ornith-1.5:35b,qwen3.8:27b-mlx,qwen3-coder:30b
```

**Configuration:**

1. **Cap context at 16,384 on the GGUF arm.** Precautionary; llama.cpp #27442 still unverified at
   source after two weeks of trying. Costs nothing for a 7-task suite.
2. **Record sampling rather than setting it blind.** v0.33.3+ honours GGUF-embedded defaults; run
   `ollama show <model> --parameters` and put the output in the run notes. On a hand-built MLX model
   there is no embedded GGUF metadata, so set temperature 0.6 / top_p 0.95 / top_k 20 explicitly there.

If bandwidth is tight, **drop Qwen3.8-27B, not Ornith.** Qwen's speed on this chip has two converging
sources and it published no SWE-bench Verified, so that arm mostly confirms a known number.

Five things to record that `run.py` does not capture:

1. Sampling parameters and context length actually used, per arm.
2. Whether the Ornith GGUF build loads its vision projector eagerly — the 14.4 → 3.67 tok/s failure
   mode.
3. The thinking/reasoning default each model used (Ornith: on by default. Qwen3.8: `xhigh`). These
   dominate TTFT and token count and are not comparable across models.
4. Whether any completion came back empty, and at what prompt length.
5. **New:** if you build the MLX arm, which template you used and whether it produced structured tool
   calls — that is now a property of your Modelfile, not of the model.

## What this report cannot tell you

- **Ornith will almost certainly score 7/7**, as every model in the last three runs has. A tie is not
  evidence of equivalence; it is evidence the suite is out of range of a model carrying +28.7 points
  of published SWE-bench Verified. **Ten weeks of scouting have now produced a queue the harness
  cannot rank.** `benchmark/tasks/README.md` → "Ideas for expanding the dataset" remains the binding
  constraint on this entire exercise. If one thing gets done before the next report, it should be
  harder tasks — or, failing that, *any* candidate actually benchmarked.
- **The GGUF-vs-MLX gap for Ornith is still unmeasured on an M4 Pro.** This week's MLX-8bit figures
  are an M5 Max with 64 GB, n=2, community-submitted. They establish that the model runs fast on
  Apple Silicon MLX; they do not predict this machine.
- **The "nobody has an M4 Pro number" line needs qualifying, but not retiring.** Edge0's authors
  published one (Mac mini M4 Pro 24 GB), and it is the most methodologically detailed Apple Silicon
  measurement this series has found. It is also for a different model, a different framework, a
  different memory configuration and a serving strategy this machine does not need — and its own two
  sources disagree (14.9–17.7 vs 20.4 tok/s). It does not substitute for running `run.py`.
- **Every quality number here remains vendor-published**, including all of Xing4.0's (its model card
  is the only source, and MindStudio's write-up says so explicitly) and all of Ternary Bonsai 2's.
  The independent base after ten weeks: one 24 GB-M4-Pro llama.cpp write-up of Muse Glimmer, two A100
  hands-ons of Ornith (one pass, one fail), one agent-loop setup guide with a commercial interest, one
  M4 Pro throughput bug report, two community oMLX runs on an M5 Max, several Apple-Silicon speed
  estimates, one quantization-fidelity study, and two speculative-decoding tables. Nothing from a lab.
- **This report's own reliability, stated plainly.** A verification pass caught three errors in the
  first draft: it called the Ornith MLX weights "new this week" when they are a month old and were
  missed four weeks running; it missed Ollama v0.34.3-rc1; and it asserted no other fit-able model
  shipped in the window when three did. Two of the three misses trace to checking a single source
  and treating its silence as a negative. The fix that matters for next week: **check the model's own
  HF org and HF trending directly — not only the Ollama library page and a gateway timeline.**
- **Coding leaderboards remain useless for this size class — tenth week running.** The Aider polyglot
  leaderboard was re-checked (page last updated 22 Sep): still **22 models, 0 verified / 22
  self-reported**, GPT-5 leading at 0.880, top open-weight entry **DeepSeek-V3.2-Exp at 0.745**, and
  **no row for any candidate in this report**.

## Sources

- [Release v0.34.2 — ollama/ollama (15 Sep, **Latest**; first-run setup, `ollama://apps`, **fixed excessive memory growth during long generations with MLX speculative decoding**, llama.cpp update)](https://github.com/ollama/ollama/releases/tag/v0.34.2)
- [Release v0.34.1 — ollama/ollama (14 Sep; **MLX safetensors `ollama create` no longer experimental**, GGUF creation now requires llama.cpp tooling, improved MLX memory handling on Apple Silicon, repeat-token detection threshold raised to 100, `/api/tags` 3.1s → 294ms)](https://github.com/ollama/ollama/releases/tag/v0.34.1)
- [Releases — ollama/ollama (**v0.34.3-rc1, 19 Sep, pre-release**: `GET /api/show` advertises per-model thinking controls and defaults, Nemotron H vision on Apple Silicon via MLX, macOS window fix, HF pull fix. Confirms DFlash 2's port PR #17865 is in none of the three releases)](https://github.com/ollama/ollama/releases)
- [Tags · ornith-1.5 — Ollama library (**re-verified 2026-09-21**: 332.6K downloads, "Updated 1 month ago", still exactly 3 tags — `9b` 6.6 GB / `35b` 23 GB digest `9f3b89b25219` / `397b` 242 GB, all 256K Text+Image; **no `:latest`, no `-mlx`**)](https://ollama.com/library/ornith-1.5/tags)
- [ornith-ai/Ornith-1.5-35B-A3B-MLX-4bit — Hugging Face (**first-party MLX weights, dated Updated Aug 20** — a month old, missed by four previous reports. HF's own hardware panel states **4-bit · MLX · 19.5 GB**; `qwen3_5_moe`, 194k downloads)](https://huggingface.co/ornith-ai/Ornith-1.5-35B-A3B-MLX-4bit)
- [Ornith-1.5-MLX collection — Hugging Face (all first-party MLX builds: 35B `-MLX` / `-MLX-4bit` / `-MLX-6bit` / `-MLX-8bit` plus four 9B siblings, all dated 2026-08-20)](https://huggingface.co/collections/ornith-ai/ornith-15-mlx)
- [Ornith-1.5-35B-A3B-MLX-8bit benchmarks — llm-bench.io (**2 community oMLX runs on Apple M5 Max 64 GB**: 100.7 tok/s peak / 96.7 avg, TTFT 443–488 ms, 35.3–36.9 GB; LLM-judged quality overall 82.0, code 81.7, agent workflow 77.6 with a 73.1–82.0 P5–P95 band. **n=2, community-submitted, not an M4 Pro**)](https://llm-bench.io/models/ornith-1-5-35b-a3b-mlx-8bit)
- [Xing4.0-29B-A4B: China Telecom's Agent-Focused MoE Model — MindStudio, 2026-09-18 (**the week's one new fit-able release**: 29B/A4B, Apache 2.0, mHC + MLA + MTP, 40 layers, 64 routed + 1 shared experts, 256K→512K context, Ascend 910C-trained. Vendor benchmarks: Terminal-Bench 2.1 57.50, Claw-Eval 76.55, DeepresearchBII 60.80, SWE-bench Verified 75.00, Multilingual 66.00, Tau3-Bench 64.63. **The article states explicitly that all figures are self-reported by China Telecom and not third-party reproduced**)](https://www.mindstudio.ai/blog/xing4-0-29b-a4b-model-release)
- [XingChen-AGI/Xing4.0-29B-A4B — GitHub (model repo)](https://github.com/XingChen-AGI/Xing4.0-29B-A4B)
- [SolenopsisCampo/Xing4.0-29B-A4B-GGUF — Hugging Face (community GGUF; **states the model is not supported by upstream llama.cpp and a stock build fails to load it** — `xing4` is a new arch using mHC + MLA with embedding head dims no existing arch implements; requires the `shuxiaoqiong/llama.cpp @ xing4_0-port` build)](https://huggingface.co/SolenopsisCampo/Xing4.0-29B-A4B-GGUF)
- [Add Support for Xing4.0 — ggml-org/llama.cpp PR #29012 (opened 17 Sep by `shuxiaoqiong`, branch `xing4_0-port`. **Open, 11 commits, zero reviews, one participant**; auto-flagged "Multiple backend changes in one PR" and "Large PR … maintainers may not be able to review this PR as-is"; needs 2 approving reviews. Same author's earlier PR #28156 also unmerged)](https://github.com/ggml-org/llama.cpp/pull/29012)
- [China Telecom releases Xing4.0, an open 29B coding agent built on Huawei chips — AlphaSignal (independent corroboration of size, licence, architecture and Ascend 910C training; timestamps to ~17 Sep)](https://alphasignal.ai/news/china-telecom-releases-xing4-0-an-open-29b-coding-agent-built-on-huawei-chips)
- [PrismML Releases Ternary Bonsai 2 27B — MarkTechPost, 2026-09-18 (**5.9 GB Apache 2.0 ternary recompression of Qwen3.8-27B**, 20-benchmark thinking-mode aggregate 83.9 vs 85.4 = 98.2% retention, 262K context, tool calling, 46.8 tok/s M5 Max / 143 tok/s RTX 5090. All figures vendor-published)](https://www.marktechpost.com/2026/09/18/prismml-releases-ternary-bonsai-2-27b-a-5-9-gb-apache-2-0-model-retaining-98-2-of-qwen3-8-27b-performance/)
- [prism-ml/Ternary-Bonsai-2-27B-gguf — Hugging Face (**the blocker: the files need PrismML's fork of llama.cpp; the card warns stock llama.cpp either rejects them or loads them and produces garbage.** Until the ternary kernels land upstream, Ollama and LM Studio cannot run it)](https://huggingface.co/prism-ml/Ternary-Bonsai-2-27B-gguf)
- [Edge0/Edge0-35B-A3B-preview — Hugging Face (**measured on a Mac mini M4 Pro 24 GB: 14.9–17.7 tok/s decode in 2.9 GiB active memory**, experts streamed from SSD, vs 3.9 tok/s fully resident; prompt 113 tok/s cold / 140 warm. Apache 2.0, MLX backend, **card states it is not yet optimised for tool use or multi-step planning**)](https://huggingface.co/Edge0/Edge0-35B-A3B-preview)
- [The Other Half of the Memory Wall: Serving 35B MoEs from SSD with Trained Routing Prediction — arXiv 2609.18063 (posted 16 Sep, v2 17 Sep; the prerouter predicts next-layer routing one token ahead for up to 59% decode throughput gain; **paper reports 20.4 tok/s where the model card says 14.9–17.7, and admits a ±40% single-shot spread**; quality 79.2 vs 83.2 fp16 across five benchmarks)](https://arxiv.org/abs/2609.18063)
- [laguna-xs-2.1:nvfp4 — Ollama library (**re-verified 2026-09-21**: 115.7K downloads, macOS/Metal empty-output warning present verbatim in banner and readme, 20 GB / 736 tensors, OpenMDW-1.1, full vendor benchmark table and Harbor/`pool` methodology; readme recommends "Ollama (with MLX support) and the mlx-lm framework for the best experience on your local machine")](https://ollama.com/library/laguna-xs-2.1:nvfp4)
- [Aider-Polyglot leaderboard — llm-stats (**re-checked; page last updated 22 Sep 2026**: 22 models, 0 verified / 22 self-reported, GPT-5 0.880, top open-weight DeepSeek-V3.2-Exp 0.745, no row for any candidate in this report)](https://llm-stats.com/benchmarks/aider-polyglot)
- [New AI Model Releases — September 2026 Timeline — LLM Gateway (13 September releases, most recent Jev 1.13 on 15 Sep. **Cited here as a negative example**: it has no row for Xing4.0, Ternary Bonsai 2 or Edge0, because it only tracks models it serves. Do not use gateway timelines to establish that nothing shipped)](https://llmgateway.io/timeline)
- [Jev (AI model) — Wikipedia / TypeSafe docs (structured "System One" *decision* model: typed choice + probability + confidence, 32K context, hosted API only, $0.042/M input. **Not open weights, not a coding model**)](https://en.wikipedia.org/wiki/Jev_(AI_model))
- [Ornith 1.5 35B-A3B: Local Deployment, VRAM, and Real-World Tests — MindStudio, 2026-08-20 (the A100-80GB hands-on carried from earlier reports: ~74 GB VRAM with KV cache under vLLM; open-ended agentic build task planned, executed and self-verified; `qwen3_5_moe`, MIT, 16 safetensors shards)](https://www.mindstudio.ai/blog/ornith-1-5-35b-a3b-local-run)
- [Ornith-1.5-35B-A3B for AI Agents: Setup and Performance — BetterClaw, 2026-09-11 (hands-on agent-loop write-up; the `<tool_call>` XML / server-side parser requirement and the Ollama template check; official GGUF quant sizes Q4_K_M 21.7 / Q5_K_M 25.3 / Q6_K 29.2 / Q8_0 37.8 / BF16 71.1 GB. **Commercial publisher — treat the verdict as opinion**)](https://www.betterclaw.io/blog/ornith-1-5-35b-agent-setup-guide)
- [Qwen3.8-27B MTP variants are 2× slower than non-MTP on Apple Silicon — ollama/ollama issue #17776 (M4 Pro **measured**: GGUF 11.78, MTP-GGUF 5.14, MLX-nvfp4 38.36/20.26 tok/s, with negative control)](https://github.com/ollama/ollama/issues/17776)
- [Apple Silicon LLM Benchmarks, M1–M6 — LLMCheck (Qwen3.8-27B, Q4_K_M, M4 Pro 48 GB, Ollama, ~14 tok/s — an **estimate**, not a measurement)](https://llmcheck.net/benchmarks)
- [spec: add DFlash2 support — ggml-org/llama.cpp PR #27342 (author's measured Apple M5 Pro table: autoregressive 10.42 → DFlash2 18.43–19.31 tok/s, acceptance ~5)](https://github.com/ggml-org/llama.cpp/pull/27342)
- [poolside/Laguna-XS-2.1 — Hugging Face (model card, OpenMDW-1.1, technical report link)](https://huggingface.co/poolside/Laguna-XS-2.1)
