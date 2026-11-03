# Candidate scouting report — 2026-09-14

Baseline: `qwen3-coder:30b` (~50.3% SWE-bench Verified, ~18 GB, 69.4 tok/s / 1.63s TTFT on the
2026-08-11 run). Still champion — nothing has been pulled or benchmarked since. See `baseline.md`.

**No new model that fits this machine was released in the 7-day window.** The shortlist is unchanged
from `candidates-2026-09-07.md`. Three things did change, and two of them are corrections to last
week's report rather than news:

1. **Ollama is two releases further along than last week's report recorded — and one of them retires
   a configuration warning that report told you to apply.** `v0.33.3` (2 Sep) and `v0.34.0`
   (5 Sep, **Latest**) both shipped *before* the 2026-09-07 report, which stated v0.33.2 was Latest.
   v0.33.3 adds **"Honor GGUF model defined default parameters"** — i.e. sampler settings embedded in
   GGUF metadata are now applied unless overridden. That is precisely the gap last week's
   "set temperature 0.6 / top_p 0.95 / top_k 20 manually" instruction was working around.
2. **The first hands-on agent-loop write-up of Ornith-1.5-35B on the GGUF path landed (11 Sep)**, and
   it carries one genuinely actionable finding this repo did not have: **Ornith emits `<tool_call>`
   XML that a server-side parser has to convert**, and on Ollama that conversion depends on the
   template embedded in the GGUF. If it misfires, `run.py`'s `get_weather` task fails as a *model*
   failure when it is a template failure. Two-minute pre-check below.
3. **The DFlash 2 merge dispute from last week is resolved: it merged into llama.cpp on 2026-08-27.**
   Multiple independent trackers now corroborate it. Ollama's port is still not in a tagged release
   (absent from both v0.33.3 and v0.34.0 notes), so the verdict — park it — does not change.

Carried-over, still-untested queue: **Ornith-1.5-35B-A3B**, **Qwen3.8-27B**, **Nemotron 3.5
Lightning 30B-A3B** (deprioritised), **North Mini Code 1.0**. See `candidates-2026-08-24.md`.

`baseline.md` is still stale on the environment line (records Ollama 0.30.10 / macOS 26.5.1; the
2026-08-11 run recorded 0.32.8; **Latest is now 0.34.0**). Worth refreshing when you next update it.

## Headline: **the run is now cheaper to do correctly than it was last week**

Last week's report ended with two mandatory pre-run configuration changes and four things to record
by hand. One of those two is now handled by the runtime (sampling defaults, via v0.33.3), and a new
one appeared that costs about two minutes (the tool-call template check). Net, the barrier to getting
a *trustworthy* first number for Ornith on this chip went down, not up.

Nothing else moved. That is the honest summary of week nine.

## Recommended to test now

### 1. Ornith-1.5-35B-A3B — unchanged as the top pick; three new operational details

Substance from `candidates-2026-08-24.md` and `-09-07.md` stands: DeepReinforce / ornith-ai, released
**2026-08-19**, **MIT licence**, **34.7B total / ~3B active MoE**, **262,144-token context**, vendor
**79.0 SWE-bench Verified** (vs the champion's ~50.3), 59.6 SWE-bench Pro, 67.8 Terminal-Bench 2.1
(Terminus-2) / 68.5 via Claude Code.

**Ollama tag re-verified today and unchanged:** `ornith-1.5:35b`, **23 GB**, 256K, Text + Image,
digest `9f3b89b25219`, "3 weeks ago". Still three tags only (`9b` / `35b` / `397b`), still **no
`:latest`**, still **no `-mlx`**. Downloads **292.7K → 312K** — growth has flattened sharply after
last week's ~11× spike, which is what you would expect once the launch wave passes.

**What is new this week:**

- **⚠️ Tool-call template check — do this before the run, it is the cheapest insurance here.**
  A 11 Sep setup-and-performance write-up (BetterClaw) that ran the model through an agent loop
  reports: Ornith emits `<tool_call>` blocks which a **server-side parser** converts into
  OpenAI-style `tool_calls`. On vLLM that is `--tool-call-parser qwen3_xml`; **Ollama relies on the
  template embedded in the GGUF**, described as "usually fine for this architecture, but verify".
  The stated failure signature is exact and easy to test for:

  > structured `tool_calls` field in the response = good; raw `<tool_call>` text inside `content` =
  > template problem, not a model problem (fix with a Modelfile override).

  This matters because `run.py` scores `get_weather` on whether a valid tool call came back. A
  template misfire would be recorded as Ornith failing the tool-use category. **Send one tools
  request by hand first.**
- **Full quant table from the official GGUF repo** (same source, file sizes as published):

  | Quant | File size | Comment for a 48 GB machine |
  |---|---|---|
  | Q4_K_M | 21.7 GB | what the Ollama `:35b` tag is; lots of headroom left unused |
  | Q5_K_M | 25.3 GB | "better quality for very little extra cost" |
  | Q6_K | 29.2 GB | "near-lossless for most agent work" |
  | Q8_0 | **37.8 GB** | top of this repo's 32–38 GB daily-driver band, before KV cache |
  | BF16 | 71.1 GB | does not fit |

  These line up with the AtomicChat quantization-quality study cited last week (AD-Q6_K 29.1 GB at
  95.31% top-1 vs stock Q4_K_M 21.2 GB at 91.01%), from a different publisher — mild corroboration
  that the 4-bit tag is the weakest quality-per-byte option available for this model.
- **A cleaner Hugging Face pull route, from the model's own org rather than a third party:**
  `ollama run hf.co/ornith-ai/Ornith-1.5-35B-A3B-GGUF:Q4_K_M` (swap the tag for any quant above).
  Last week's route went through `AtomicChat/...`; this one is first-party and keeps `run.py` usable.
- **Benchmark methodology detail not previously recorded:** the model card's 79.0 was produced with
  **git history stripped and network access disabled** to block reward hacking, averaged over five
  runs. That is a better-specified protocol than "vendor-published" implies — it is still
  vendor-run, but it is not an unguarded number.
- **Sampling: the manual step from last week is probably no longer needed, but verify rather than
  assume.** Ollama v0.33.3 honours GGUF-embedded default parameters. Whether *this* GGUF carries
  temperature 0.6 / top_p 0.95 / top_k 20 in its metadata is unconfirmed. Cheapest path: upgrade,
  then `ollama show ornith-1.5:35b --parameters` and record what comes back.
- **⚠️ The Metal long-context bug could not be verified at source this week.** llama.cpp issue
  **#27442** (empty output past ~16K on Metal) is still cited only by AtomicChat; the issue page
  could not be reached for this report and neither of the two Ornith guides published since mentions
  it. **Keep the ≤16,384 context cap anyway** — it costs nothing for a 7-task suite, and the
  independent guide separately recommends 32K rather than 256K for its own (VRAM) reasons.
- **Unchanged risks:** the 23 GB tag is ~22 GB of language model plus a ~903 MB BF16 vision
  projector, and whether Ollama loads it eagerly is still unanswered (Muse Glimmer went 14.4 → 3.67
  tok/s when its projector loaded — **suspect this first if tok/s is absurdly low**). Thinking is on
  by default; `think: false` in the API or `/nothink` in the system prompt disables it, "at some cost
  to multi-step quality".
- **Provenance, honestly:** the 11 Sep write-up is a hands-on account and the most useful independent
  material to appear on this model, but it is published by a commercial agent-hosting product and
  ends in a sales pitch. Treat the *mechanics* (template, quant sizes, pull route) as reliable and
  the verdict ("best local coding-agent model I've run on a 24GB card, and it isn't close") as an
  opinion. Its one Apple Silicon figure — "roughly 12 tok/s at 4-bit" for the comparable Qwen3.6-35B
  MoE — names no machine and conflicts with other estimates; ignore it.

```bash
# 0. Upgrade first — v0.34.0 is Latest (the 2026-08-11 run recorded 0.32.8)
ollama --version                    # expect >= 0.34.0

ollama pull ornith-1.5:35b          # 23 GB — no :latest tag, no -mlx tag

# 1. Two-minute pre-check: does the embedded template produce structured tool calls?
curl localhost:11434/api/chat -d '{
  "model": "ornith-1.5:35b",
  "messages": [{"role":"user","content":"What is the weather in Paris?"}],
  "tools": [{"type":"function","function":{"name":"get_weather",
    "parameters":{"type":"object","properties":{"city":{"type":"string"}},"required":["city"]}}}],
  "stream": false
}'
# -> message.tool_calls present  = good, proceed
# -> "<tool_call>" text in message.content = template problem; fix before blaming the model

# 2. Record what sampling defaults the runtime actually picked up (new in v0.33.3)
ollama show ornith-1.5:35b --parameters

# 3. Run it
cd benchmark
python3 run.py --models ornith-1.5:35b,qwen3-coder:30b
#   keep context <= 16384 (precautionary; see Metal note above)
```

### 2. Qwen3.8-27B `27b-mlx` — unchanged, and there is now a data point for this exact machine

Nothing new on the model itself. Carried forward: 27B dense, Apache 2.0, 262K native, Gated DeltaNet
linear attention, vendor Terminal-Bench 2.1 **73.0** / SWE-bench Pro **61.7** / LiveCodeBench v6
**90.3**, no SWE-bench Verified published.

**New this week:** LLMCheck added a row for **Qwen3.8-27B, Q4_K_M, M4 Pro, 48 GB, Ollama — ~14 tok/s**
(dated 2026-09). It is an **estimate, not a measurement**, and the site labels it as such. But it is
the first figure published against this machine's exact configuration, and it sits close to the
**measured 11.78 tok/s GGUF** number from Ollama issue #17776 on an M4 Pro — while that same issue
measured **20.26–38.36 tok/s on the MLX path**. Two independent sources now point the same way:
**pull the `-mlx` tag, not GGUF, and not `:latest`.**

All carried caveats still apply: **do not pull `:latest` or any `-mtp-` tag** (MTP GGUF drops to
5.14 tok/s); reasoning effort defaults to **`xhigh`** and `run.py` sets nothing;
`preserve_thinking` accumulates think blocks across turns; the 1M context is static YaRN; a vision
projector (~0.9 GB) is bundled.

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

### DFlash 2 — merge dispute resolved (it merged), verdict unchanged (park it)

Last week this report flagged a conflict: a third-party tracker said llama.cpp PR **#27342** merged
on **2026-08-27**, while the PR page still read "Open". **The merge is now corroborated by several
independent sources**, including two write-ups of the merge itself and a build guide that fetches it
from master. Treat it as merged.

What has *not* changed is the part that decides this for the repo:

- **Ollama's port (PR #17865) is still not in a tagged release.** DFlash 2 appears in neither the
  v0.33.3 nor the v0.34.0 changelog. `run.py` goes through Ollama.
- **The honest multiplier is still ~1.8×, not the vendor's 2.7–3.4×.** The PR author's own Apple
  M5 Pro table (Qwen3.8-27B Q4_K_M): autoregressive 10.42 → DFlash2 18.43–19.31 tok/s, acceptance
  ~5 tokens/draft. A separate third-party measurement (llama-benchy 0.4.0 on Qwen3.8-27B, **hardware
  not stated in the source**) reports 11.81 → 26.39 tok/s, i.e. ~2.2× — so the multiplier is
  somewhere in 1.8–2.2× depending on setup, and the one figure that *is* pinned to Apple Silicon
  still lands **below plain Ollama-MLX** on the same model.
  DFlash 2 fixes llama.cpp's poor Metal autoregressive baseline; it does not beat the MLX path.

**Park it.** The Muse-Glimmer-plus-DFlash-2 hypothetical stays the most interesting untestable thing
on this list.

### Ornith-1.5-35B-A3B at a better quant — unchanged, and now with first-party file sizes

The case from last week stands and the official GGUF repo's own table (above) makes it easier to act
on. On 48 GB the interesting rows are **Q6_K at 29.2 GB** (near-lossless per the publisher) and
**Q5_K_M at 25.3 GB** (conservative step up from the Ollama tag). Both are pullable first-party:

```bash
ollama run hf.co/ornith-ai/Ornith-1.5-35B-A3B-GGUF:Q6_K
```

**Only worth the bandwidth after the 23 GB tag has been through the harness.** Standing limitation
unchanged: with the 7-task suite saturated at 7/7, this repo cannot measure a 2-point quality
difference. It *can* measure what the extra 7 GB costs in tok/s, which is the answerable half.

### Laguna XS 2.1 — seventh week, still blocked on macOS; the 10-second MLX check is still free

- 33B total / 3B active MoE, OpenMDW-1.1, 262K context, 40 layers (10 global + 30 SWA at a 512-token
  window), FP8 KV cache, 256 experts + 1 shared. 70.9% SWE-bench Verified / 63.1% Multilingual /
  47.6% SWE-bench Pro / 37.5% Terminal-Bench 2.0 — vendor-published but under a real agentic harness
  (Laude Harbor + Poolside's `pool`, 500-step cap, sandboxed, mean pass@1 over 2–5 attempts, with a
  post-hoc reward-hack judge). Still behind Ornith on every comparable axis.
- **Page re-verified today: "Updated 1 week ago", 110.3K downloads (was 105.7K), and both the page
  banner and the in-readme macOS/Metal warning are present verbatim** — *"On macOS/Metal it may
  currently return empty output; the root cause is not yet fully understood and we're investigating
  it with the Ollama team."* Seven weeks unresolved.
- Tag dates: `:mxfp8` MLX **40 GB** now 1 week old (was 5 days); `:nvfp4` MLX **20 GB** 3 weeks;
  GGUF tags (`:latest` / `:q4_K_M` 20 GB, `:q8_0` 36 GB, `:bf16` 67 GB) 1 month; `:mlx-bf16` 68 GB.
- The third-party diagnosis (Metal f16 overflow in the MoE down-projection, fix pending in
  `ggml-org/llama.cpp#25389`) is still uncorroborated by Poolside or Ollama. MLX is a different
  backend, which is why the `nvfp4` probe remains the right test:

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

### New in the window, and neither is a candidate

- **DeepSeek-V4.1-Flash** (10 Sep, **MIT open weights**, on Hugging Face) — the week's significant
  open-weights release and far out of reach: **552B total**, activating ~**8B per token during
  prefill and ~16B during decode**, 1M context, a new causal encoder-decoder architecture, natively
  multimodal (no separate vision encoder), trained on 45T mixed text+image tokens, 48 safetensors
  shards, $0.15 per million input tokens hosted. Not a candidate at any quant on 48 GB. Worth
  tracking only because the active-parameter budget is the interesting part of the design.
- **Sakana AI Fugu Max + Fugu Ultra v2** (11 Sep) — **not a model and not open weights.** Fugu is an
  orchestrator: a hosted, OpenAI-compatible endpoint that routes each task across a pool of other
  models (including open-weight ones such as NVIDIA's Nemotron family). **Hosted API only, no
  weights to self-host**, and not available in the EU/EEA. Out of scope for this repo entirely, and
  noted here only so next week's run does not re-investigate it.

### Correction to last week's report

- **GLM-5.3's open weights did land** — 28 Aug, under a bespoke licence, 753B, after a two-week hold
  Z.ai attributed to safety evaluation of faster-than-expected cyber capability. Last week's report
  recorded sources as conflicting on whether the weights had shipped. Immaterial to this machine
  either way (far over the ceiling), but the ledger should be right.

### Carried from last week, unchanged
- **GLM-5.3-Flash** (320B/A18B, MIT, 26 Aug) — ~328 GB native FP8; realistic local floor ~100–128 GB.
- **Tencent Hy4 preview** (770B / 49B active) and **Qwen3.8-Flash-Next** (125B / 6B active, 105 GB
  MLX tag, ~75 GB floor) — both over the ceiling. `qwen4_exp` remains the architecture to watch.
- **Gemma 4 31B** (`ollama pull gemma4`, ~19 GB Q4) — fits, wrong axis: ~52.0 SWE-bench Verified
  (a wash with the champion) and the lowest Terminal-Bench 2.1 in Ornith's comparison table.
  Strong dense generalist, not a coding-agent challenger. Its stock did rise slightly in the window
  on a different axis — v0.33.3 gave it image **and audio** support on Ollama's MLX engine — which is
  irrelevant to this repo.
- **Ornith-1.5-9B** (6.6 GB) — failed an independent agentic hands-on outright. Benchmark-gap
  cautionary tale. A community MLX build (`frob/ornith-1.5:9b-mlx`) exists; verdict unchanged.
- **Ornith-1.5-397B** (242 GB), **Qwen3.6-35B-A3B** (fallback; beaten on every published row by
  Ornith at the same shape), **Muse Glimmer 30B** (settled 2026-08-11; re-enters only via DFlash 2),
  **North Mini Code 1.0** (67.6 / 40.2 / 36.0 — below both top picks), **KAT-Coder-V2.5**
  (35B-A3B, 69.40 SWE-bench Verified, still no official Ollama library tag),
  **Qwen3-Coder-Next**, **Pokee-Isaac 28B** (weights unpublished), **MiniMax H3** (fits, wrong job,
  licence excludes US/EU commercial use), **OX Alpha** (resolved as GLM-5.3-Flash).

### Over the memory ceiling (unchanged)
**Laguna S 2.1 (118B-A8B)**, **Kimi K2.6 / K3**, **GLM-5.1 / 5.2 / 5.3**, **MAI-Code-1-Flash (137B)**,
**MiniMax M3 (428B)**, **DeepSeek V4 / V4.5 / V4-Pro / V4-Flash**, **Mistral Small 4 (119B/22B)**,
**Qwen3.8-Max (2.4T-A95B)**, **Qwen3.5-397B**. See `candidates-2026-07-27.md` and later.

## Environment: the two Ollama releases last week's report missed

Both predate the 2026-09-07 report but were not in it, so they are recorded here.

- **v0.33.3 (2 Sep)** — **"Honor GGUF model defined default parameters"** (sampler settings embedded
  in GGUF KV metadata are applied unless explicitly overridden — the fix for last week's manual
  sampling instruction); **gemma4 images and audio on the MLX engine**; **report cached prompt
  tokens**; MLX, MLX-C and llama.cpp updates.
- **v0.34.0 (5 Sep, Latest)** — Ollama models usable directly in **ChatGPT Desktop** (setup from the
  macOS app); **improved structured-output performance on Apple Silicon** (relevant: the harness's
  `json_only` and `get_weather` tasks both exercise structured output); support for
  **OpenAI-compatible client tool search and response compaction**.

**No new fit-able model architecture shipped in either.** Ornith runs on existing Qwen3.5-MoE support
(`qwen35moe`), so version risk for candidate 1 stays low — but upgrade anyway and re-record the
version in the run report.

## Suggested next step

Same shape as last week, with one step added and one removed:

```bash
# 1. Upgrade — v0.34.0 is Latest (the 2026-08-11 run recorded 0.32.8)
ollama --version                    # expect >= 0.34.0

# 2. Pull the two candidates
ollama pull ornith-1.5:35b          # 23 GB — MoE 34.7B/A3B, GGUF only (no -mlx tag exists)
ollama pull qwen3.8:27b-mlx         # 18 GB — MLX; do NOT pull :latest or any -mtp- tag

# 3. NEW: verify Ornith's tool-call template before trusting the tool_use score (see candidate 1)

# 4. Three-way against the champion
cd benchmark
python3 run.py --models ornith-1.5:35b,qwen3.8:27b-mlx,qwen3-coder:30b
```

**Configuration, revised from last week:**

1. **Cap context at 16,384.** Precautionary rather than confirmed — the Metal empty-output report
   (llama.cpp #27442) could not be verified at source this week. Costs nothing for this suite; an
   empty completion would otherwise read as a task failure and be misattributed to the model.
2. **Sampling: no longer a manual step, but a recorded one.** v0.33.3 honours GGUF-embedded defaults.
   Run `ollama show ornith-1.5:35b --parameters` and put the result in the run notes rather than
   setting values blind.

If bandwidth is tight, **drop Qwen3.8-27B, not Ornith** — Qwen's speed on this chip now has two
converging sources (measured #17776, estimated LLMCheck) and it published no SWE-bench Verified, so
that arm mostly confirms a known number. Ornith's GGUF speed on Apple Silicon is still unmeasured by
anyone.

Four things to record that `run.py` does not capture:

1. **Sampling parameters and context length actually used** (see above).
2. **Whether the Ornith build loads its vision projector eagerly** — the 14.4 → 3.67 tok/s failure
   mode.
3. **The thinking/reasoning default each model used.** Ornith: thinking on by default. Qwen3.8:
   `xhigh`. These dominate TTFT and token count and are not comparable across models.
4. **Whether any completion came back empty**, and at what prompt length.

## What this report cannot tell you

- **Ornith will almost certainly score 7/7**, as every model in the last three runs has. A tie is not
  evidence of equivalence; it is evidence the suite is out of range of a model carrying +28.7 points
  of published SWE-bench Verified. `benchmark/tasks/README.md` → "Ideas for expanding the dataset"
  remains the binding constraint on this whole exercise. **Nine weeks of scouting have now produced
  a queue the harness cannot rank.** If one thing gets done before the next report, it should be
  harder tasks, not more scouting.
- **The GGUF-vs-MLX gap for Ornith is still unmeasured by anyone.** MLX figures (55–74 tok/s on an
  M2 Max, 59.8 on an M4 Max for the same-shape 1.0) are community-reported; the GGUF figures
  (~31 tok/s modelled for an M4 Pro 48 GB) are explicitly estimates. One command settles it, and
  since there is no `-mlx` tag, the GGUF path is what `run.py` will measure.
- **Every quality number here remains vendor-published.** The independent base after nine weeks: one
  24 GB-M4-Pro llama.cpp write-up of Muse Glimmer, two A100 hands-ons of Ornith (one pass, one fail),
  one agent-loop setup guide with a commercial interest, one M4 Pro throughput bug report, several
  Apple-Silicon speed estimates, one quantization-fidelity study with published logs, and two
  speculative-decoding tables. Nothing from a lab.
- **Coding leaderboards remain useless for this size class — ninth week running.** The Aider polyglot
  leaderboard was checked again: still 22 models, top open-weight entry **DeepSeek-V3.2-Exp at
  0.745**, and no row for any candidate in this report.

## Sources

- [Release v0.34.0 — ollama/ollama (released 5 Sep, **Latest**; ChatGPT Desktop integration, improved structured-output performance on Apple Silicon, OpenAI-compatible client tool search and response compaction)](https://github.com/ollama/ollama/releases/tag/v0.34.0)
- [Release v0.33.3 — ollama/ollama (released 2 Sep; **"Honor GGUF model defined default parameters"**, gemma4 images+audio on MLX engine, report cached prompt tokens, MLX/MLX-C/llama.cpp update)](https://github.com/ollama/ollama/releases/tag/v0.33.3)
- [llama: introduce support for model-embedded sampling parameters — ggml-org/llama.cpp PR #17120 (the same mechanism upstream, and the likely source of the v0.33.3 line though Ollama does not say so: sampler params set from GGUF KV metadata unless overridden by CLI flags)](https://github.com/ggml-org/llama.cpp/pull/17120)
- [Ornith-1.5-35B-A3B for AI Agents: Setup and Performance — BetterClaw, 2026-09-11 (**hands-on agent-loop write-up**; `<tool_call>` XML parser requirement and the Ollama template check; official GGUF quant sizes Q4_K_M 21.7 / Q5_K_M 25.3 / Q6_K 29.2 / Q8_0 37.8 / BF16 71.1 GB; first-party `hf.co/ornith-ai/...` pull route; evaluation with git history stripped and network disabled. **Commercial publisher — treat the verdict as opinion**)](https://www.betterclaw.io/blog/ornith-1-5-35b-agent-setup-guide)
- [Tags · ornith-1.5 — Ollama library (re-verified 2026-09-14: **312K downloads**, still 3 tags, `35b` = 23 GB / 256K / Text+Image / digest `9f3b89b25219`, "3 weeks ago", no `:latest`, no `-mlx`)](https://ollama.com/library/ornith-1.5/tags)
- [ornith-ai/Ornith-1.5-35B-A3B — Hugging Face model card (MIT, 262,144 context, `qwen3_5_moe`)](https://huggingface.co/ornith-ai/Ornith-1.5-35B-A3B)
- [How to Run Ornith 1.5 35B Locally — Atomic Chat (quantization-quality table with KL divergence and top-1 match; recommended sampling temp 0.6 / top_p 0.95 / top_k 20; the **llama.cpp #27442** Metal empty-output claim — **source page for a claim this report could not verify at the issue itself**)](https://atomic.chat/blog/guides/how-to-run-ornith-1-5-35b-locally)
- [laguna-xs-2.1 — Ollama library (re-verified 2026-09-14: "Updated 1 week ago", **110.3K downloads**; macOS/Metal empty-output warning present in both the page banner and the readme, verbatim; `:mxfp8` MLX 40 GB 1 week, `:nvfp4` MLX 20 GB 3 weeks, GGUF tags 1 month, `:mlx-bf16` 68 GB; full vendor benchmark table and Harbor/`pool` methodology)](https://ollama.com/library/laguna-xs-2.1)
- [spec: add DFlash2 support — ggml-org/llama.cpp PR #27342 (author's measured Apple M5 Pro table: autoregressive 10.42 → DFlash2 18.43–19.31 tok/s, acceptance ~5)](https://github.com/ggml-org/llama.cpp/pull/27342)
- [Feat: DFlash2 support — Leo00703/llama-monitor issue #54 (states #27342 **merged 2026-08-27**, verified against master `docs/speculative.md`; auto-detected under `--spec-type draft-dflash`; pre-27-Aug drafts must be reconverted)](https://github.com/Leo00703/llama-monitor/issues/54)
- [llama.cpp Merges DFlash 2 Support — LLMs Blog (independent corroboration of the 27 Aug merge; llama-benchy 0.4.0 on Qwen3.8-27B: **11.81 → 26.39 tok/s**)](https://www.llms.blog/posts/llama-cpp-merges-dflash-2-support-for-up-to-2x-faster-speculative-decoding-across-long-contexts)
- [Jian Chen on X (Ollama DFlash2 port, PR #17865: 44 tok/s on Qwen3.8-27B on an M5 Pro; **still not in a tagged Ollama release**)](https://x.com/jianchen1799/status/2089998615146348759)
- [Apple Silicon LLM Benchmarks, M1–M6 — LLMCheck (**new row: Qwen3.8-27B, Q4_K_M, M4 Pro 48 GB, Ollama, ~14 tok/s, dated 2026-09 — an estimate, not a measurement**; also Laguna XS 2.1 and Nemotron 3.5 Lightning rows)](https://llmcheck.net/benchmarks)
- [Qwen3.8-27B MTP variants are 2× slower than non-MTP on Apple Silicon — ollama/ollama issue #17776 (M4 Pro **measured**: GGUF 11.78, MTP-GGUF 5.14, MLX-nvfp4 38.36/20.26 tok/s, with negative control)](https://github.com/ollama/ollama/issues/17776)
- [DeepSeek-V4.1-Flash: MIT open weights at $0.15 per million — DataNorth (2026-09-10 release, 1M context, MIT on Hugging Face)](https://datanorth.ai/news/deepseek-releases-deepseek-v4-1-flash)
- [DeepSeek V4.1 Flash open weights — Humphrey Theodore K. Ng'ambi (552B backbone, ~8B active per token at prefill / 16B at decode; causal encoder-decoder; 45T mixed text+image training tokens; 48 safetensors shards)](https://humphreytheodore.com/writing/deepseek-v4-1-flash-open-weight-ai-552b-2026)
- [Introducing Fugu Max and Fugu Ultra v2 — Sakana AI (2026-09-11; an orchestrator over a pool of other models, **hosted API only, no open weights**, not available in the EU/EEA)](https://sakana.ai/fugu-max-release/)
- [Sakana AI Launches Fugu Max and Fugu Ultra v2 — MarkTechPost (independent coverage; pricing and orchestration-pool detail incl. NVIDIA Nemotron family)](https://www.marktechpost.com/2026/09/10/sakana-ai-launches-fugu-max-and-fugu-ultra-v2-for-cheaper-stronger-multi-agent-orchestration/amp/)
- [AI Model Releases: September 2026 Tracker and Dated Ledger — Digital Applied (vendor-dated ledger; confirms **GLM-5.3 753B open weights released 28 Aug under a bespoke licence** after a safety hold, GLM-5.3-Flash 26 Aug MIT, Qwen3.8-Flash 26 Aug, Tencent Hy4 preview 28 Aug)](https://www.digitalapplied.com/blog/ai-model-releases-september-2026-tracker)
- [Aider-Polyglot leaderboard — llm-stats (checked 2026-09-14; still 22 models, top open-weight entry DeepSeek-V3.2-Exp at 0.745, no row for any candidate in this report)](https://llm-stats.com/benchmarks/aider-polyglot)
- [Kwaipilot/KAT-Coder-V2.5-Dev — Hugging Face (35B total / 3B active, 69.40 SWE-bench Verified, built on Qwen3.6-35B-A3B; community GGUFs only, no official Ollama library tag)](https://huggingface.co/Kwaipilot/KAT-Coder-V2.5-Dev)
