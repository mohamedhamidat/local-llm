# Candidate scouting report — 2026-09-07

Baseline: `qwen3-coder:30b` (~50.3% SWE-bench Verified, ~18 GB, 69.4 tok/s / 1.63s TTFT on the
2026-08-11 run). Still champion — nothing has been pulled or benchmarked since. See `baseline.md`.

**Two-week window** (the last report is dated 2026-08-24, not 2026-08-31). **Nothing was tested
locally in it**, and no new model that fits this machine was released in it either. What changed is
the evidence on the models already in the queue, and it changed in four ways that matter:

1. **Ornith-1.5-35B-A3B finally has Apple Silicon throughput numbers — and they split hard by
   engine.** On MLX it runs at champion-adjacent speed (55–74 tok/s on an M2 Max; 59.8 tok/s for the
   same-shape Ornith-1.0-35B on an M4 Max). On the GGUF path the only figures available are
   *model-estimated*, not measured, and they put an M4 Pro 48 GB at ~31 tok/s. **Ollama still has no
   `-mlx` tag for this model**, so `run.py` will measure the slower path. Details in candidate 1.
2. **A new, concrete Apple Silicon bug on Ornith's architecture:** llama.cpp issue **#27442** —
   prompts past roughly **16K tokens return empty output on Metal**, reproduced across current
   builds. That is a `run.py` configuration constraint, not a footnote. Keep context ≤ 16,384.
3. **Someone independently measured Ornith's quantizations against the BF16 reference** (KL
   divergence + top-1 agreement, public calibration corpus, published logs). The finding that
   matters here: the stock Q4_K_M recipe the Ollama `:35b` tag ships is the **worst quality-per-byte**
   of the nearby builds — 91.01% top-1 at 21.2 GB, against 92.71% at 20.1 GB for a mixed build. On a
   48 GB machine you have room to do better, and there is a `hf.co/...` pull route that reaches it.
4. **DFlash 2 moved — but not on the path this repo uses, and the real multiplier is half the
   advertised one.** The llama.cpp PR now carries the author's own **Apple Silicon** table:
   1.77–1.85× on Qwen3.8-27B, not the vendor's 2.7–3.4×. Merge status is genuinely contested (see
   Stretch tier). Ollama's port is still not in any tagged release through **v0.33.2**.

Ollama shipped three releases in the window — **v0.33.0 (21 Aug), v0.33.1 (26 Aug), v0.33.2 (27 Aug,
Latest)**. The only model-support change is **MLX Qwen3.8-Flash-Next** in 0.33.1 (125B/A6B, over the
ceiling). Everything else is caching, MLX runtime fixes and desktop plumbing — see "Environment"
below. Nothing new and fit-able reached the library.

Carried-over, still-untested queue: **Ornith-1.5-35B-A3B**, **Qwen3.8-27B**, **Nemotron 3.5
Lightning 30B-A3B** (deprioritised), **North Mini Code 1.0**. See `candidates-2026-08-24.md`.

`baseline.md` is still stale on the environment line (records Ollama 0.30.10 / macOS 26.5.1; the
2026-08-11 run recorded 0.32.8 / 26.5.2; Latest is now 0.33.2). Worth refreshing when you next
update it.

## Headline: **the MoE-shape question from the last five reports has a provisional answer — and it is "yes, but on MLX"**

`candidates-2026-08-24.md` ended by saying the run would answer one thing: *"does a 3B-active MoE
hold champion-class throughput on this machine when it is not the champion?"*

There are now numbers, from third parties, on Apple Silicon, for this exact model:

| Path | Hardware | Measured? | tok/s | Source |
|---|---|---|---|---|
| MLX 4-bit | M2 Max | measured (oMLX) | **55–74** | community hands-on |
| MLX (Ornith-1.0-35B, same shape/dims) | M4 Max 40c 128 GB | measured (oMLX) | **59.8** TG / 1,670 PP | oMLX benchmark |
| GGUF Q4_K_M | **MacBook Pro M4 Pro 48 GB** | **estimated** | ~31.2 (flagged "Tight") | WillItRunAI model |
| GGUF Q4_K_M | Mac mini M4 (base) 64 GB | **estimated** | ~12.8, 15.1s TTFT | WillItRunAI model |

**Provenance caveat on the two MLX rows:** both are single community posts reporting oMLX runs, and
neither page could be loaded directly for this report — they are cited from search-index summaries,
so the figures should be treated as reported-but-unconfirmed rather than as verified measurements.
No throughput number, on any engine, comes from a lab or from a controlled comparison.

So the shape claim survives — a 3B-active MoE really does run at 55–74 tok/s on Apple Silicon,
which is champion territory. The catch is that every measured figure above is **MLX**, and
`ornith-1.5` has no `-mlx` tag on Ollama. The GGUF figures are the ones `run.py` will reproduce, and
they are **not measured by anyone** — the WillItRunAI numbers come from a site that states plainly
that "all estimates are approximations based on mathematical models and public specifications."
Treat ~31 tok/s as a modelled guess with wide error bars, not a result.

That makes the run *more* worth doing than last week, not less: it is now the only way to get a real
GGUF number for this model on this chip, and the gap between the MLX measurements and the GGUF
estimates (55–74 vs ~31) is exactly the size of the decision.

## Recommended to test now

### 1. Ornith-1.5-35B-A3B — still the top pick, and the case is stronger and better specified than last week

Substance from `candidates-2026-08-24.md` stands: DeepReinforce / Ornith AI, released **2026-08-19**,
**MIT licence**, **~3B active MoE**, **262,144-token context**, vendor-published **79.0 SWE-bench
Verified** (vs the champion's ~50.3), 59.6 SWE-bench Pro, 67.8 Terminal-Bench 2.1 (Terminus-2),
70.2 MCP-Atlas, 89.2 GPQA Diamond. Ollama tag confirmed unchanged today: **`ornith-1.5:35b`, 23 GB,
256K, Text + Image, digest `9f3b89b25219`**. Still **no `:latest`** and still **no `-mlx`** tag.

**What is new this week:**

- **Adoption went vertical.** Ollama downloads for the family: **25.8K → 292.7K in two weeks**
  (~11×). Hugging Face shows 88.1K downloads / 483 likes on the 35B repo. That does not make the
  benchmarks true, but it does mean bug reports will now surface fast.
- **Corrected architecture details** (from the model card, more precise than last week's figures):
  **34.7B total** parameters (the Ollama manifest's "35.5B" includes the projector), plus a
  **1.9B Multi-Token Prediction head shipped separately** — *not* inside the GGUF builds, so no
  speculative decoding from them. **40 layers: 30 linear-attention + 10 full-attention.** Router
  picks **8 of 256 routed experts plus 1 shared expert**.
  - The hybrid-attention detail is a real advantage for long-context agent loops: only 10 of 40
    layers keep a growing KV cache, so context costs far less memory here than on a conventional
    35B. That is also why the 23 GB tag leaves so much headroom on 48 GB.
- **⚠️ Metal long-context bug — the most actionable finding in this report.**
  **llama.cpp issue #27442**: on Metal, prompts past roughly **16K tokens can return an empty
  response on this architecture**, reproduced across current builds. Until it is fixed, keep context
  **at or below 16,384** on Apple Silicon. Note the resemblance to the Laguna XS 2.1 macOS/Metal
  empty-output bug (also a Metal MoE defect) — this looks like a family of ggml/Metal problems in
  3B-active MoE models, not a one-off.
- **⚠️ Sampling defaults will not be picked up, and the failure mode is rambling.** DeepReinforce
  recommends **temperature 0.6, top_p 0.95, top_k 20**; llama.cpp (and therefore Ollama) falls back
  to its own defaults, and the documented symptom is output that "rambles or never quite stops."
  The vendor's own benchmark runs used **temperature 1.0** — so the published 79.0 was not produced
  at the recommended settings either. Whatever `run.py` sends is what gets measured; **record it.**
- **Independent quantization-quality measurements now exist, and they argue against the Ollama tag.**
  AtomicChat rebuilt the model from BF16 and measured every quant against the unquantized reference
  (public calibration corpus, raw logs published):

  | Build | Size | KL divergence | Top-1 match |
  |---|---|---|---|
  | Q8_0 | 36.9 GB | 0.0116 | 95.64% |
  | AD-Q6_K | 29.1 GB | 0.0130 | 95.31% |
  | AD-Q6_K-Q5_K | 26.2 GB | 0.0158 | 94.85% |
  | AD-Q5_K-Q4_K | 22.1 GB | 0.0251 | 93.52% |
  | **Q4_K_M (stock — what Ollama ships)** | **21.2 GB** | **0.0477** | **91.01%** |
  | AD-Q4_K-IQ4_XS | 20.1 GB | 0.0315 | 92.71% |

  - Read the last two rows together: the mixed build is **1.1 GB smaller and 1.7 points more
    accurate** than the stock Q4_K_M recipe. The Ollama `:35b` tag is a stock-Q4_K_M-class build, so
    it is the weakest quality-per-byte option available for this model — and on a 48 GB machine you
    have the headroom to go two rows higher.
  - Also worth knowing: **three publishers ship a file called "Q4_K_M" at three different sizes**
    (official 21.7 GB, bartowski 21.9 GB, AtomicChat 21.2 GB). A quant name is a request, not a spec.
- **The 23 GB tag is 22 GB of Q4_K_M language model + a 903 MB / 447M-parameter BF16 CLIP
  projector** (unchanged). Whether Ollama loads the projector eagerly is still unanswered — Muse
  Glimmer's independent llama.cpp run went 14.4 → 3.67 tok/s once its projector loaded. **If tok/s
  comes in absurdly low for a 3B-active MoE, suspect this before suspecting the model.**
- **Provenance is unchanged and still the weak point.** BenchLM now publishes a numeric position —
  **53.4 / 100, #118 of 231** — but explicitly marks **all 18 benchmark rows provider-reported** and
  the family **unranked** "pending independent coverage." No lab has published a controlled run of
  any Ornith-1.5 model. The vendor also **modified the Qwen chat template** for its own evaluations,
  which `run.py` will not do.
- Independent hands-on evidence is unchanged from last week: one A100/vLLM agentic build task that
  went well (MindStudio, 2026-08-20), and the same tester's **9B** run that failed badly. The 9B
  failure is the 9B's — do not carry it against the 35B.

```bash
# Prerequisite: Ollama >= 0.33.2 (the 2026-08-11 run recorded 0.32.8)
ollama --version

ollama pull ornith-1.5:35b          # 23 GB — no :latest tag, no -mlx tag
cd benchmark
python3 run.py --models ornith-1.5:35b,qwen3-coder:30b

# Set these before the run, or the numbers measure llama.cpp's defaults rather than the model:
#   temperature 0.6, top_p 0.95, top_k 20   (vendor recommendation)
#   context <= 16384                        (Metal empty-output bug, llama.cpp #27442)
```

**Optional A/B outside `run.py`**, now that the MLX numbers are the interesting ones — official
4/6/8-bit MLX builds exist (`ornith-ai/Ornith-1.5-35B-A3B-MLX-4bit` etc.; **note the plain
`-MLX` repo is BF16 at 69.3 GB and will not fit**), and community MLX builds are on
`mlx-community`. This needs `mlx-lm` or oMLX, not Ollama, so the numbers are not directly
comparable to the harness — but if GGUF lands near 31 and MLX lands near 55, that is the finding.

### 2. Qwen3.8-27B `27b-mlx` — unchanged, and still the right dense control arm

Nothing new on the model itself this week. Carried from `candidates-2026-08-24.md`: 27B dense,
Apache 2.0, 262K native, Gated DeltaNet linear attention, vendor Terminal-Bench 2.1 **73.0** /
SWE-bench Pro **61.7** / LiveCodeBench v6 **90.3**, no SWE-bench Verified published. Measured
**20.26–38.36 tok/s on an M4 Pro** via Ollama issue #17776.

All the carried caveats still apply and are still the likely sources of trouble: **do not pull
`:latest` or any `-mtp-` tag** (the MTP GGUF build drops to 5.14 tok/s on rejected drafts — 2.3×
*slower* than no speculation); reasoning effort defaults to **`xhigh`** and `run.py` sets nothing;
`preserve_thinking` accumulates think blocks across turns; the 1M context is static YaRN, not
native; a vision projector (~0.9 GB) is bundled.

One genuinely relevant environment change: **v0.33.1 shipped an MLX + llama.cpp update, mlxrunner
structured-output support, and a fix for Metal GPU timeouts when loading models from slow storage.**
The last of those is worth knowing if a first load ever timed out on you.

```bash
ollama pull qwen3.8:27b-mlx     # 18 GB — NOT :latest, NOT any -mtp- tag
python3 run.py --models qwen3.8:27b-mlx,qwen3-coder:30b
```

### 3. Nemotron 3.5 Lightning 30B-A3B — control arm only; drop it first if bandwidth is tight

Unchanged and still deprioritised for the reasons in `candidates-2026-08-24.md`: SWE-bench Verified
51.56/52.80 is a wash with the champion, Terminal-Bench 2.1 of 24.58 is the lowest of any candidate
here, and NVIDIA positions it as an *execution-layer* model beneath a smarter orchestrator. Its
diagnostic value (a second 3B-active MoE arm) is now duplicated by Ornith. Tags unchanged:
`nemotron-3.5-lightning:30b-mlx` / `30b-a3b-mlx` / `30b-a3b-nvfp4` = 23 GB, 256K
(digest `8b1474be6e54`); `:latest` / `:30b` = 25 GB, 1M context. Requires Ollama ≥ 0.32.9.

## Stretch tier

### DFlash 2 — moved this week, but not onto the path this repo uses, and the honest multiplier is ~1.8× not ~3×

Two real developments, and one conflict you should resolve locally rather than trust either source on.

- **The llama.cpp PR now carries measured Apple Silicon numbers, from the author.** PR #27342's
  description (Apple **M5 Pro 64 GB**, Qwen3.8-27B at **Q4_K_M**, first 8 GSM8K problems,
  temperature 1.0 / top_p 0.95 / top_k 20, default `xhigh` reasoning, 2,048 max new tokens):

  | Method | Draft quant | Block | Decode tok/s | Speedup | Acceptance |
  |---|---|---|---|---|---|
  | Autoregressive | — | — | 10.42 | 1.00× | — |
  | DFlash2 | BF16 | 8 | **19.31** | **1.85×** | 4.92 |
  | DFlash2 | Q8_0 | 8 | 18.43 | 1.77× | 5.08 |
  | DFlash2 | Q4_K_M | 8 | 18.89 | 1.81× | 5.03 |

  - **1.77–1.85×, against Inco's advertised 2.7–3.4×.** The acceptance lengths (~5 tokens/draft) are
    the credible part; the vendor's throughput multipliers are not reproducing.
  - **And note the absolute numbers.** 19.31 tok/s on an M5 Pro is *below* plain Ollama-MLX on
    Qwen3.8-27B (24–56 tok/s on an M5 Max; 20–38 on an M4 Pro per #17776). DFlash 2 is a real
    speedup **within llama.cpp**, whose autoregressive Metal baseline (10.42) is simply poor. It does
    not currently beat the MLX path — which reconciles this table with last week's M5 Max hands-on
    that found DFlash 2 "losing": both are right, they were comparing different things.
  - Useful mechanics if you do try it: DFlash2 is **auto-detected from the GGUF** (no new
    `--spec-type` value; use the existing `--spec-type draft-dflash -md <draft>`), and **drafts
    converted before 2026-08-27 must be reconverted.**
- **⚠️ Merge status is contested — verify locally, don't trust either source.** A third-party
  tracker states the PR was **merged 2026-08-27** and cites commit-level detail (`--spec-draft-p-min`
  added in `1deefcc`, master `docs/speculative.md` updated). The **PR page itself still reads
  "Open"**, with "at least 2 approving reviews are required" and its last event dated 18 Aug. One of
  the two is stale. If you care, check your own build: `llama-server --help | grep dflash`.
- **Ollama's port is still not shipped.** PR #17865 remains the only route, and DFlash 2 appears in
  **none** of the v0.33.0 / v0.33.1 / v0.33.2 changelogs. Its author reports **44 tok/s on
  Qwen3.8-27B on an M5 Pro** from the Ollama port, with the draft KV cache bounded at 40 MiB even at
  256K context — attractive, and still not installable from a tagged release.

**Verdict unchanged: park it.** `run.py` goes through Ollama, and Ollama has not shipped it. The
Muse-Glimmer-plus-DFlash-2 hypothetical (a model already on this disk reaching champion speed at
76.0 published SWE-bench Verified) stays the most interesting thing on this list, and stays
untestable through a supported path.

### Ornith-1.5-35B-A3B at a better quant — newly worth considering *because* of the quality table

This is new this week and specific to this machine. The quantization measurements above show real
quality left on the table at 4-bit, and 48 GB has the headroom:

- **AD-Q6_K, 29.1 GB, 95.31% top-1** — two rows below Q8_0 in quality, 7.8 GB smaller. The Atomic
  Chat guide's own recommendation for a 48 GB Mac.
- **AD-Q5_K-Q4_K, 22.1 GB, 93.52%** — smaller than stock Q5_K_M *and* more accurate; the
  conservative step up from the Ollama tag at almost identical size.

Neither is in the Ollama library, but both are pullable through the Hugging Face route, which keeps
`run.py` usable:

```bash
ollama run hf.co/AtomicChat/Ornith-1.5-35B-A3B-GGUF:Q5_K_M   # syntax confirmed by the publisher
```

**Only worth the bandwidth after the 23 GB tag has been through the harness.** And note the standing
limitation: with the current 7-task suite saturated at 7/7, this repo **cannot measure a 2-point
top-1 quality difference**. What it *can* measure is the tok/s cost of the extra 6–7 GB, which is
the useful half of the question.

### Laguna XS 2.1 — sixth week, still blocked on macOS; the 10-second MLX check is still worth doing

- 33B total / 3B active MoE, OpenMDW-1.1, 262K context, 40 layers (10 global + 30 SWA at a 512-token
  window), FP8 KV cache, 256 experts + 1 shared. 70.9% SWE-bench Verified / 63.1% Multilingual /
  47.6% SWE-bench Pro / 37.5% Terminal-Bench 2.0 — vendor-published, but under a genuine agentic
  harness (Laude Harbor + Poolside's `pool`, 500-step cap, sandboxed, mean pass@1 over 2–5 attempts,
  with a post-hoc reward-hack judge). Still clearly behind Ornith on every comparable axis.
- **Page re-verified today: "Updated 5 days ago", and the macOS/Metal banner is still there,
  verbatim** — *"On macOS/Metal it may currently return empty output; the root cause is not yet fully
  understood and we're investigating it with the Ollama team."* Six weeks unresolved.
- Tag dates moved slightly: `:mxfp8` MLX **40 GB** refreshed 5 days ago; `:nvfp4` MLX **20 GB** now
  2 weeks old; GGUF tags (`:latest` / `:q4_K_M` 20 GB, `:q8_0` 36 GB, `:bf16` 67 GB) still a month
  old. The page now also advertises `ollama launch pool` (and claude / opencode / hermes / openclaw).
- The third-party diagnosis is unchanged and still uncorroborated by Poolside or Ollama: a **Metal
  f16 overflow in the MoE down-projection**, fix pending in `ggml-org/llama.cpp#25389`. That is a
  ggml/Metal defect, and MLX is a different backend — which is why the `nvfp4` test is still the
  right one:

```bash
ollama pull laguna-xs-2.1:nvfp4
ollama run laguna-xs-2.1:nvfp4 "write a python function that reverses a string"
# Real output => promote to "test now" next week. Empty output => leave it here.
```

  The official `"raw": true` workaround remains useless for this repo — it bypasses the chat
  template, so it would not exercise the tool-call path `run.py` tests.

### Qwen3.8-27B at q8_0 / mxfp8 — 30–32 GB, unchanged, still parked

`27b-q8_0` / `27b-mtp-q8_0` = 30 GB; `27b-mxfp8` (MLX) = 32 GB. Top of the ~32–38 GB daily-driver
band before KV cache. Only worth the bandwidth if the 4-bit build wins the harness and you want to
isolate quantization quality — and, as above, this suite cannot answer that.

## Not recommended right now

### New in the window, and all far over the ceiling
- **GLM-5.3-Flash** (Z.ai, 2026-08-26, **MIT**) — the week's most interesting release and completely
  out of reach: **320B total / 18B active**, 45 layers, 8 of 288 experts, hybrid KDA linear-attention
  + NoPE sparse MLA, 1M context, natively multimodal. Native FP8 weights are **~328 GB on disk**;
  the realistic local floor is **~100 GB combined RAM+VRAM at 1-bit** and ~128 GB for a usable
  3-bit build. Community reports of it "running locally" are on **128 GB** Macs. Artificial Analysis
  Intelligence Index 57 at ~$0.045/task on the launch promo (which ends 9 Sep). Not a candidate at
  any quant on 48 GB.
- **Tencent Hy4 preview** (2026-08-28, Apache 2.0) — 770B / 49B active, 1M context. Early testing
  puts it near GLM-5.3. Nowhere near this machine.
- **Qwen3.8-Flash-Next** — 125B / **6B active**, 262K, built on the new **`qwen4_exp`** architecture.
  The active-parameter count is tantalising and the total is not: the Ollama `125b-a6b-nvfp4` MLX tag
  is **105 GB**, and the practical floor is ~75 GB of unified memory. **Ollama v0.33.1 added MLX
  support for it** — the only new model support in the window, and not for this machine. Worth
  tracking only because `qwen4_exp` is where the next fit-able Qwen will likely come from.
- **GLM-5.3** (744B / ~40B active) — sources conflict on whether the open weights have landed
  (one tracker says they are live at `zai-org/GLM-5.3`, another expected them mid-to-late September).
  Immaterial here: over the ceiling either way.
- **Claude Fable 5.1 + Mythos 5.1** (Sep 1), **OpenAI Astra** (announced Sep 1, unreleased),
  **Gemini 3.8 Flash + Flash Cyber** (Sep 2), **Muse Spark 1.3** (Sep 2) — the four frontier
  launches of the window. All closed / API-only. Out of scope. (Meta has signalled a Muse Spark
  open-weights release on its roadmap; Muse Spark 1.2's weights, announced open on 10 Aug, are
  **still not published**.)

### Considered and rejected on the wrong axis
- **Gemma 4 31B** (`ollama pull gemma4`, ~19 GB Q4) — surfaced by BenchLM's 4 Sep Ollama ranking at
  **58.69**, above Qwen3.6-27B (52.72) and Qwen3.6-35B-A3B (48.34), and it fits comfortably. But
  BenchLM's score is a general composite, and on the axis this repo cares about it is weak:
  **Ornith's comparison table puts its SWE-bench Verified at 52.0** — roughly a wash with the
  champion — against 79.0 for Ornith and 73.4 for Qwen3.6-35B-A3B, and its Terminal-Bench 2.1 of
  42.1 is the lowest in that table. Strong dense generalist, not a coding-agent challenger. Noted
  explicitly because this repo dropped `gemma4:e4b` on 2026-07-03, and that was a far smaller
  variant — the 31B is a different model, just not a useful one here.

### Carried from last week, unchanged
- **Ornith-1.5-9B** (6.6 GB) — the independent 2026-08-20 hands-on failed it outright (~43K tokens
  without completing step one, shell-tool failure, hallucinated Chinese). A community MLX build now
  exists (`frob/ornith-1.5:9b-mlx`); it does not change the verdict. Benchmark-gap cautionary tale.
- **Ornith-1.5-397B** — 242 GB on Ollama. Not in the conversation.
- **Qwen3.6-35B-A3B** — demoted to fallback last week (same shape as Ornith, beaten on every
  published row, never pulled in five weeks of being #1 or #2). Unchanged. BenchLM scores it 48.34.
- **Muse Glimmer 30B** — settled 2026-08-11 (7/7, 25.0 tok/s MLX, 26.5s TTFT). Re-enters only via
  DFlash 2.
- **North Mini Code 1.0** (67.6% SWE-bench Verified, 40.2% SWE-bench Pro, 36.0% Terminal-Bench 2.0)
  — still below both top picks on every axis. Not worth a pull this cycle.
- **Qwen3-Coder-Next** — a seventh week of secondary sources conflicting on the basics. Verify the
  Ollama tag directly before spending bandwidth.
- **Pokee-Isaac 28B** — weights still not published, on-prem API licence only.
- **MiniMax H3** (33B omni-modal) — fits, wrong job (video/audio generative), licence excludes
  US/EU commercial use.
- **OX Alpha** — the anonymous OpenRouter preview from last week; fingerprinted to a Zhipu GLM-5.x
  flagship at ~744B/40B active, preview expected to end ~27 Aug. GLM-5.3-Flash's 26 Aug launch is
  the plausible resolution. No weights at a fit-able size either way.

### Over the memory ceiling (unchanged)
- **Laguna S 2.1 (118B-A8B)**, **Kimi K2.6 (~1T/32B active, ~600 GB at Q4) / K3 (2.8T)**,
  **GLM-5.1 / 5.2 (744B)**, **MAI-Code-1-Flash (137B)**, **MiniMax M3 (428B)**,
  **DeepSeek V4 / V4.5 / V4-Pro-0813 (1.6T/49B) / V4-Flash-0731 (284B/13B)**,
  **Mistral Small 4 (119B/22B active)**, **Qwen3.8-Max (2.4T-A95B)**, **Qwen3.8-2.4T-A95B**,
  **Qwen3.5-397B** — all still far too large. See `candidates-2026-07-27.md` and later.

## Environment: what the three Ollama releases in this window actually changed

Worth reading before the run, because two of these touch agent workloads directly.

- **v0.33.0 (21 Aug)** — Claude Desktop can now be configured to use Ollama as a third-party gateway
  provider. Caching: fixed a hang when agent clients cancel long prefills; prefill restore points are
  now trustworthy by construction, so a cancelled prefill keeps every restore point it crossed
  (previously, on models with recurrent layers, a request matching 46k of 47k tokens could reprocess
  **from zero**); and **Claude Code's "tokens left" countdown system message is now disabled**,
  because Ollama moved it to the front of the prompt and broke the KV cache on every request.
- **v0.33.1 (26 Aug)** — **MLX: Qwen3.8-Flash-Next support**; MLX and llama.cpp update; mlxrunner
  structured-output support; mlxrunner now avoids Metal GPU timeouts when loading models from slow
  storage.
- **v0.33.2 (27 Aug, Latest)** — app follows system appearance again (dark mode); macOS app hands off
  to an already-running instance instead of starting a second one; the Claude Desktop proxy no longer
  interrupts in-flight requests when the model catalog updates.

**No new fit-able model architecture shipped.** Ornith runs on existing Qwen3.5-MoE support
(arch `qwen35moe`), so the version risk for candidate 1 remains low — but upgrade anyway, and
re-record the version in the run report.

## Suggested next step

Unchanged in shape from last week — two pulls, one three-way run — but now with the settings the
week's findings say you need:

```bash
# 1. Upgrade — v0.33.2 is Latest (the 2026-08-11 run recorded 0.32.8)
ollama --version                    # expect >= 0.33.2

# 2. Pull the two candidates
ollama pull ornith-1.5:35b          # 23 GB — MoE 34.7B/A3B, GGUF only (no -mlx tag exists)
ollama pull qwen3.8:27b-mlx         # 18 GB — MLX; do NOT pull :latest or any -mtp- tag

# 3. Three-way against the champion
cd benchmark
python3 run.py --models ornith-1.5:35b,qwen3.8:27b-mlx,qwen3-coder:30b
```

**Two configuration changes to make before the run, both new this week:**

1. **Cap context at 16,384.** llama.cpp #27442 returns empty output past ~16K on Metal for Ornith's
   architecture. An empty completion would read as a task failure in the harness and you would
   misattribute it to the model.
2. **Set sampling explicitly: temperature 0.6, top_p 0.95, top_k 20.** llama.cpp does not adopt the
   model's own recommended values, and the documented failure mode is non-termination — which in a
   timed harness looks like terrible throughput rather than a config problem.

If bandwidth is tight, **drop Qwen3.8-27B, not Ornith** — Qwen's speed on this chip is already
characterised by #17776 and it published no SWE-bench Verified, so that arm mostly confirms a known
number. Ornith's GGUF speed on Apple Silicon is unmeasured by anyone.

Four things to record that `run.py` does not currently capture:

1. **The sampling parameters and context length actually used** (see above). Without these the run is
   not reproducible and not comparable to next week's.
2. **Whether the Ornith build loads its vision projector eagerly.** Muse Glimmer's independent
   llama.cpp run went 14.4 → 3.67 tok/s once the projector loaded.
3. **The thinking/reasoning default each model actually used.** Ornith has thinking **on by default**
   and can be switched off; Qwen3.8 defaults to `xhigh`. These dominate both TTFT and token count and
   are not comparable across models.
4. **Whether any completion came back empty**, and at what prompt length. That is the #27442 signal.

## What this report cannot tell you

- **Ornith will almost certainly score 7/7.** Three consecutive runs have produced 7/7 for every
  model tested. A tie with the champion is not evidence of equivalence; it is evidence the suite is
  out of range of a model carrying +28.7 points of published SWE-bench Verified.
  `benchmark/tasks/README.md` → "Ideas for expanding the dataset" remains the actual fix, and it is
  now the binding constraint on this whole exercise: the scouting process can keep finding better
  models, but the harness can no longer tell you whether they are better.
- **The MoE-shape question is answered for MLX and still open for GGUF.** 55–74 tok/s on an M2 Max is
  a real measurement of a real 3B-active MoE. Whether Ollama's GGUF path delivers ~31 (the estimate)
  or ~13 (what the projector-loading failure mode would look like) is what one command will settle.
- **Every quality number in this report is still vendor-published.** The independent evidence base
  for this size class after two more weeks: one 24 GB-M4-Pro llama.cpp write-up of Muse Glimmer, two
  A100 hands-ons of Ornith (one pass, one fail), one M4 Pro throughput bug report, three
  Apple-Silicon speed posts, one third-party quantization-quality study with published logs, and
  one M5 Pro speculative-decoding table from a PR author. The quantization study is the first piece
  of genuinely rigorous independent measurement to appear in nine weeks of these reports — and it
  measures fidelity to the original weights, not capability.
- **Coding leaderboards remain useless for this size class.** The Aider polyglot leaderboard was
  checked again; its open-weight entries are generations behind the models in this report and it
  carries no row for any candidate here.

## Sources

- [ornith-1.5 tags — Ollama library (re-verified 2026-09-07: 292.7K downloads, still 3 tags, 35b = 23 GB / 256K / Text+Image / digest `9f3b89b25219`, no `:latest`, no `-mlx`)](https://ollama.com/library/ornith-1.5/tags)
- [How to Run Ornith 1.5 35B Locally: GGUF, Hardware and Benchmarks — Atomic Chat (34.7B + separate 1.9B MTP head; 40 layers = 30 linear + 10 full attention; 8/256 experts + 1 shared; measured quantization table with KL divergence and top-1 match; recommended sampling temp 0.6 / top_p 0.95 / top_k 20; **llama.cpp #27442 Metal empty-output past ~16K context**; three publishers' differing "Q4_K_M" sizes; `hf.co/...` Ollama pull route)](https://atomic.chat/blog/guides/how-to-run-ornith-1-5-35b-locally)
- [Chris Wozniczek on X (2026-08-30ish; **Ornith 1.5 35B 4-bit MLX at 55–74 tok/s on an M2 Max**, no MTP, numbers from oMLX)](https://x.com/Chris_Wozniczek/status/2090180233684988350)
- [Ornith-1.0-35B on M4 Max (40c) — oMLX benchmark (same shape and dimensions as 1.5: **59.8 TG tok/s**, 1,670 PP tok/s, 128 GB)](https://omlx.ai/benchmarks/7iiaet6g)
- [Ornith 1.5 35B A3B VRAM requirements — WillItRunAI (**modelled estimates, not measurements** — the site states all figures are approximations from mathematical models: MacBook Pro M4 Pro 48 GB ~31.2 tok/s "Tight"; M4 Max 64/128 GB 46.5; quant-by-quant VRAM table)](https://willitrunai.com/models/ornith-1.5-35b-a3b)
- [Ornith 1.5 35B A3B on Mac mini M4 64GB — WillItRunAI (**estimated** 11.8–12.8 tok/s, 15.1s TTFT warm, 31.0 GB of 46.1 GB usable, "bottleneck: memory bandwidth")](https://willitrunai.com/can-run/ornith-1.5-35b-a3b-on-m4-mini-64gb)
- [Ornith-1.5-35B-A3B — BenchLM (score **53.4 / 100, #118 of 231**; all 18 benchmark rows provider-reported; family unranked pending independent coverage)](https://benchlm.ai/models/ornith-1-5-35b-a3b)
- [Ornith 1.5 35B-A3B benchmarks vs Qwen3.6 — MindStudio (vendor table incl. **Gemma 4 31B at 52.0 SWE-bench Verified / 42.1 Terminal-Bench 2.1**)](https://www.mindstudio.ai/blog/ornith-1-5-35b-a3b-benchmarks)
- [ornith-ai/Ornith-1.5-35B-A3B — Hugging Face model card (MIT, 262,144 context, `qwen3_5_moe`, 88.1K downloads)](https://huggingface.co/ornith-ai/Ornith-1.5-35B-A3B)
- [ornith-ai/Ornith-1.5-35B-A3B-MLX-4bit — Hugging Face (the usable MLX build; the plain `-MLX` repo is BF16 at 69.3 GB)](https://huggingface.co/ornith-ai/Ornith-1.5-35B-A3B-MLX-4bit)
- [spec: add DFlash2 support — ggml-org/llama.cpp PR #27342 (**author's measured Apple M5 Pro 64 GB table: autoregressive 10.42 → DFlash2 18.43–19.31 tok/s, 1.77–1.85×, acceptance ~5**; page state reads **Open**, awaiting 2 approving reviews, last event 18 Aug)](https://github.com/ggml-org/llama.cpp/pull/27342)
- [Feat: DFlash2 support — Leo00703/llama-monitor issue #54 (2026-09-01; states #27342 **merged 2026-08-27**, verified against master `docs/speculative.md`; auto-detected from GGUF under `--spec-type draft-dflash`, `--spec-draft-p-min` added in `1deefcc`, pre-27-Aug drafts must be reconverted — **conflicts with the PR page above**)](https://github.com/Leo00703/llama-monitor/issues/54)
- [Jian Chen on X (Ollama DFlash2 port, PR #17865: **44 tok/s on Qwen3.8-27B on an M5 Pro**, draft KV cache bounded at 40 MiB at 256K context; still not in a tagged release)](https://x.com/jianchen1799/status/2089998615146348759)
- [DFlash 2: Keep Drafting Parallel — Inco AI (vendor claims 2.7–3.4× on Qwen3.8-27B and 3.1–4.6× on Muse Glimmer; acceptance-length tables)](https://inco.ai/blog/dflash2/)
- [Release v0.33.0 — ollama/ollama (21 Aug; Claude Desktop gateway config; prefill-cancel hang fix; restore points trustworthy by construction — 46k-of-47k reprocess-from-zero bug; Claude Code token-countdown message disabled for breaking the KV cache)](https://github.com/ollama/ollama/releases/tag/v0.33.0)
- [Release v0.33.1 — ollama/ollama (26 Aug; **MLX Qwen3.8-Flash-Next support**, MLX + llama.cpp update, mlxrunner structured output, Metal GPU timeout fix on slow storage)](https://github.com/ollama/ollama/releases/tag/v0.33.1)
- [Release v0.33.2 — ollama/ollama (27 Aug, Latest; dark mode restored, macOS single-instance handoff, Claude Desktop proxy no longer interrupts in-flight requests on catalog update)](https://github.com/ollama/ollama/releases/tag/v0.33.2)
- [laguna-xs-2.1 — Ollama library (re-verified 2026-09-07: "Updated 5 days ago", 105.7K downloads; **macOS/Metal empty-output banner still present verbatim**; `:mxfp8` MLX 40 GB 5 days ago, `:nvfp4` MLX 20 GB 2 weeks ago, GGUF tags 1 month old; full vendor benchmark table and methodology; `ollama launch pool`)](https://ollama.com/library/laguna-xs-2.1)
- [Qwen3.8-27B MTP variants are 2× slower than non-MTP on Apple Silicon — ollama/ollama issue #17776 (M4 Pro: GGUF 11.78, MTP-GGUF 5.14, MLX-nvfp4 38.36/20.26 tok/s, with negative control)](https://github.com/ollama/ollama/issues/17776)
- [GLM-5.3-Flash — zai-org on Hugging Face (MIT open weights, 2026-08-26; 320B total / 18B active)](https://huggingface.co/zai-org/GLM-5.3-Flash)
- [GLM 5.3 Flash parameters and size: 320B-A18B, 328 GB, MIT weights (45 layers, 8 of 288 experts, KDA linear attention + NoPE sparse MLA; FP8 checkpoint ~328 GB)](https://glm5.app/blog/glm-5-3-flash-parameters)
- [How to Run GLM-5.3-Flash Locally — Atomic Chat (practical floor ~100 GB at 1-bit, ~128 GB for a usable 3-bit build)](https://atomic.chat/blog/guides/how-to-run-glm-5-3-flash-locally)
- [qwen3.8-flash-next:125b-a6b-nvfp4 — Ollama library (125B / 6B active, `qwen4_exp`, MLX build at **105 GB**, 256K context)](https://ollama.com/library/qwen3.8-flash-next:125b-a6b-nvfp4)
- [Qwen3.8-Flash-Next: How to Run Locally — Unsloth (125B total / 6B active, ~75 GB RAM floor; Ollama and LM Studio must ship updated llama.cpp for `qwen4_exp`)](https://unsloth.ai/docs/models/qwen3.8-next)
- [September 2026 AI Model Updates: The Full Dispatch — Local AI Zone (2026-09-03; window release timeline — GLM-5.3-Flash 26 Aug, Tencent Hy4 770B/49B 28 Aug, Fable 5.1 + Astra 1 Sep, Gemini 3.8 Flash + Muse Spark 1.3 2 Sep; open-weights table with parameter counts; notes Muse Spark 1.2 weights still unpublished and GLM-5.3 weights expected mid-to-late Sep)](https://local-ai-zone.github.io/blog/September_2026_AI_Model_Updates.html)
- [Best Ollama Models (September 2026) — BenchLM (data verified 4 Sep; **Gemma 4 31B 58.69 / ~19 GB**, Qwen3.6-27B 52.72, Qwen3.6-35B-A3B 48.34, Kimi K2.6 65.3 / ~600 GB at Q4; no row for any Ornith model)](https://benchlm.ai/best/ollama-models)
- [Aider-Polyglot leaderboard — llm-stats (checked 2026-09-07; 22 models, no entry for any candidate in this report)](https://llm-stats.com/benchmarks/aider-polyglot)
