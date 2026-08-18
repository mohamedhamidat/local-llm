# Candidate scouting report — 2026-08-17

Baseline: `qwen3-coder:30b` (~50.3% SWE-bench Verified, ~18 GB). Still champion.

**Change since the last report: Muse Glimmer was actually pulled and benchmarked.** The
2026-08-11 harness run (`benchmark/results/report-20260811-155301.md`) settled last week's open
question and it went the way `baseline.md` would have predicted:

| Model | Pass | Avg TTFT | Avg tok/s |
|---|---|---|---|
| `qwen3-coder:30b` | 7/7 | 1.63s | **69.4** |
| `muse-glimmer:30b-mlx` | 7/7 | 26.54s | 25.0 |
| `muse-glimmer:30b` (GGUF) | 7/7 | 39.42s | 13.7 |

Three things that report tells us and that shape this week's ranking:

1. The MLX path is worth ~1.8× over GGUF on this machine (25.0 vs 13.7 tok/s) — always pull the
   `-mlx` tag when one exists.
2. **Dense 30B on an M4 Pro costs roughly two-thirds of the champion's throughput and ~25s of
   TTFT**, even on the good engine. That is now measured twice (Devstral 15.4, Muse Glimmer 25.0).
   Treat "dense ~30B" as a known speed penalty, not an open question.
3. The harness is saturated for the third consecutive run — 7/7 across all three models. The
   correctness axis is currently blind. See "What this report cannot tell you" below.

Note also that `baseline.md` is stale on the environment line: it records Ollama 0.30.10 / macOS
26.5.1, but the 2026-08-11 run recorded **Ollama 0.32.8 / macOS 26.5.2**. Worth refreshing when
you next update it.

Carried-over, still-untested queue: **Qwen3.6-35B-A3B**, **North Mini Code 1.0**,
**Nemotron-Cascade-2-30B-A3B**. See `candidates-2026-08-10.md` and earlier.

## Headline: **Qwen3.8-27B is real.** Last week's report called it "vapour" — it shipped on 2026-08-14, three days later, and it is the strongest published coding-agent model that fits this machine

The 2026-08-11 report's "Surfaced but unverifiable" section said of Qwen3.8-27B: *"An independent
tester looking for it on 2026-08-10 found no official model card or release page… Treat as vapour
until an official page exists."* That was correct at the time and is now wrong. Alibaba released
`Qwen/Qwen3.8-27B` on **2026-08-14 at 15:00 UTC**, Apache 2.0, and Ollama shipped it in **v0.32.12**
the same day with an Apple-Silicon-optimised MLX tag.

Its published Terminal-Bench 2.1 (73.0) and SWE-bench Pro (61.7) are the best numbers any
locally-fitting model has posted in the ten weeks this report has been running — including Muse
Glimmer, which Qwen's own table beats on every overlapping text row.

## Recommended to test now

### 1. Qwen3.8-27B — new top pick on published quality; dense, so budget for the speed hit you already measured

- Alibaba Qwen, released **2026-08-14** (some secondary sources say 15 Aug; Ollama v0.32.12 landed
  14 Aug 16:37 UTC), **Apache 2.0**. Card says **27B**; HF sidebar rounds to 28B; Ollama's manifest
  reads 27.3B language model + a 461M CLIP projector (~0.9 GB BF16 on disk). Text + image +
  **video** in, text out. **262,144-token native context** (extendable to 1M via YaRN — see
  caveat). Thinking on by default.
- **Architecture matters here, and it cuts in your favour:** 64 decoder layers in a 3:1 hybrid —
  **48 Gated DeltaNet linear-attention layers + 16 full-attention layers**. Only the 16
  full-attention layers keep a conventional KV cache, so cache cost is ~64 KB/token, roughly a
  quarter of a conventional 64-layer dense model. That is not the same as being fast per token, but
  it does mean long contexts are cheaper here than the parameter count suggests.
- **Ollama availability confirmed on the live tags page (12 tags, "Updated 2 days ago"):**
  - `qwen3.8:27b-mlx` — **18 GB**, MLX engine, 256K context. Same digest (`5642e97495e1`) as
    `27b-nvfp4`. This is the Apple Silicon path.
  - `qwen3.8:latest` / `:27b` / `:27b-mtp-q4_K_M` — **18 GB**, all three share digest
    `22130167c4c2`. **Note: the default tag is the MTP build.**
  - `qwen3.8:27b-q4_K_M` — 18 GB but a *different* digest (`25b843619e94`), i.e. the non-MTP GGUF.
  - `27b-q8_0` / `27b-mtp-q8_0` — 30 GB; `27b-mxfp8` (MLX) — 32 GB; `27b-bf16` / `27b-mlx-bf16` — 56 GB.
  - The 18 GB tags sit exactly where the champion sits. No memory argument against trying this.
- **Published coding/agentic scores — all vendor (Qwen), from the launch model card:**
  - Terminal-Bench 2.1 **73.0** (Qwen3.6-27B 63.4, Muse Glimmer-30B 51.7, Opus4.6 Max 78.2)
  - SWE-bench Pro **61.7** (Qwen3.6-27B 53.5, Muse Glimmer 51.2) — on Qwen's *refined* task set
  - DeepSWE 1.1 **42.2** (from 13.3), LiveCodeBench v6 **90.3** (from 83.9), IFBench **79.5**
  - OSWorld-Verified **84.3** (Muse Glimmer 65.9), SWE-MM **38.6**, GPQA Diamond 89.2
  - Qwen did **not** publish a SWE-bench Verified number, so there is no direct like-for-like
    against the champion's ~50.3. The Pro and Terminal-Bench deltas are the usable signal.
  - **Provenance warning, and it's a sharp one.** Every number is Qwen-run. Three of the strongest
    rows (QwenSWEBench, CoWorkBench, RecreationBench) are Qwen's *own* in-house benchmarks with
    Qwen-designed graders. The SWE-bench Pro row imports Opus's separately-published official score
    rather than rerunning it. MathVision prompting is asymmetric — Qwen3.8 used one fixed prompt
    while comparison models got the better of two variants. Qwen manually corrected some MathVision
    and CharXiv labels. The clean signal is the **predecessor comparison** (3.8 beats 3.6-27B on
    every displayed row, same published decoder shape); the cross-vendor rows are much softer.
- **Independent verification: essentially none yet.** Kingy.ai's launch-day review explicitly
  searched and found no independent reproduction as of 2026-08-14 18:00 UTC. The only third-party
  speed measurement found is a **Mac mini M4 (base chip, 32 GB) running the 4-bit MLX build at
  ~5–6 tok/s** — reported second-hand by OrcaRouter, single tester, no methodology published.
  An M4 Pro has roughly 2× the memory bandwidth of a base M4, and your own MLX numbers for a dense
  30B came in at 25.0 tok/s, so **~15–25 tok/s is the honest expectation band here** — a real
  interactive regression against 69.4, bought for a large on-paper quality jump. Same trade as
  Muse Glimmer, but with a much better quality case.
- **Risks/caveats, in order of how likely they are to bite:**
  - **Reasoning effort defaults to `xhigh`.** The released chat template's default is the most
    expensive setting. `run.py` doesn't set `reasoning_effort`, so the harness will measure `xhigh`
    unless you change something. Expect inflated TTFT and token counts. `medium` and `low` exist.
  - **Think blocks accumulate across turns — and this is by design, with a documented off switch.**
    Third-party testing in the first 48 hours reported that in multi-turn agent loops the think
    blocks nest and history truncates, which presents as amnesia. It reads like a bug but isn't:
    the model card documents **`preserve_thinking` as enabled by default**, retaining reasoning
    blocks from all historical messages because Qwen considers it "especially beneficial for agent
    scenarios." Turn it off per request with
    `chat_template_kwargs: {"preserve_thinking": False}` rather than waiting for an upstream
    template patch. Combined with the `xhigh` default, this is the most likely cause of any
    runaway context or latency you see in the harness.
  - **Ollama is actively churning on this model.** v0.32.12 added it (14 Aug), v0.32.13 added
    "qwen3.8: support developer instructions" (14 Aug), v0.32.14 added "renderers/qwen: tolerate
    non-leading system messages" (15 Aug). Two template/renderer fixes in two days. **Install
    ≥ 0.32.14**, and re-record the version in the run report.
  - A live GitHub issue reports `qwen3.8:27b-mlx` rejecting the `developer` role on `/v1/responses`,
    breaking `ollama launch codex` for this model; direct `ollama run` is unaffected. v0.32.13's
    changelog line looks like the fix but this was not confirmed end-to-end.
  - **The 1M context claim is YaRN, not native.** Native is 262K. Qwen warns that open serving
    frameworks generally implement *static* YaRN, so the scaling factor stays active on short
    prompts and can degrade them. Don't enable extension for a coding harness.
  - Vision encoder is bundled (~0.9 GB projector). Same concern flagged for Muse Glimmer applies:
    a text-only harness may be paying for a capability it never uses.
  - No technical report, no training-token count, no knowledge cutoff, no safety report published.

```bash
# Prerequisite: Ollama >= 0.32.14 (the 2026-08-11 run recorded 0.32.8)
ollama --version
ollama pull qwen3.8:27b-mlx
cd benchmark
python3 run.py --models qwen3.8:27b-mlx,qwen3-coder:30b
```

### 2. Qwen3.6-35B-A3B — promote it and run it in the same batch; it is the only candidate that could keep champion-class speed

This has been sitting in the queue for three weeks and the 2026-08-11 results are the argument for
finally pulling it. Every candidate tested so far has been dense and every one has lost on speed.
Qwen3.6-35B-A3B is **35B total / ~3B active MoE** — architecturally the same shape as the champion,
which is the one shape that has actually gone fast on this machine (69.4 tok/s at 3.3B active).

- Apache 2.0, 256K context, official Ollama. **73.4% SWE-bench Verified / 67.2% Multilingual /
  49.5% SWE-bench Pro / 51.5% Terminal-Bench 2.0** — re-verified today on Poolside's comparison
  table (vendor-published, but the comparison itself is a third party's).
- That SWE-bench Verified figure is a directly comparable **+23 points over the champion's ~50.3**,
  on the same benchmark, which is more than Qwen3.8-27B gives you (Qwen didn't publish SWE-V).
- Sizes on the live tags page, unchanged from last week's correction: `qwen3.6:35b-a3b` = **24 GB**
  (q4_K_M); `qwen3.6:35b-mlx` / `35b-a3b-nvfp4` = **22 GB**; `35b-a3b-mtp-q4_K_M` = **23 GB**.
- **Still-unverified MTP question:** Ollama v0.32.6 added automatic MTP-head speculative decoding on
  Apple GPUs via MLX, but the changelog names *Qwen3.5*, not Qwen3.6. Whether the Qwen3.6 `-mtp-`
  tags get that acceleration here is unknown and cheap to find out — worth a third arm.
- Caveat: Kingy's 24 GB M4 Pro test had Qwen3.6-27B Q4_K_M (19.10 GB) OOM on first decode. Not
  directly applicable at 48 GB with a 22–24 GB MoE, but "the quant fits" and "it decodes" remain
  different tests.

```bash
ollama pull qwen3.6:35b-mlx
python3 run.py --models qwen3.6:35b-mlx,qwen3-coder:30b
```

### 3. NVIDIA Nemotron 3.5 Lightning 30B-A3B — new, MoE, and fast, but it is not a quality upgrade over the champion

Released **2026-08-11** (the day the last report was written — it landed a few hours after) and added
in Ollama **v0.32.9** the same day. On the surface this is the perfect fit: 30B total / **3B active**
hybrid **Mamba-2 + MoE + attention**, OpenMDW-1.1, 23 GB MLX, built explicitly for agent loops with
MTP/DFlash/DSpark speculative decoding. NVIDIA claims **4× higher throughput** and 30% lower task
completion time versus similar-size open models.

The problem is the quality axis, and NVIDIA's own numbers make the case against it:

- **SWE-bench Verified 51.56 (BF16) / 52.80 (NVFP4)** — that is a wash with the champion's ~50.3.
- **Terminal-Bench 2.1 24.58 / 23.46** — far below Qwen3.8-27B's 73.0 and Muse Glimmer's 51.7.
- In NVIDIA's *own* controlled table, Qwen3.6-35B-A3B beats it on SWE-bench Verified (70.12 vs
  51.56), GPQA Diamond (83.40 vs 75.44), BrowseComp (48.74 vs 36.97) and AA-LCR long context
  (61.06 vs 52.00). Lightning wins only IFBench-loose and near-ties PinchBench while completing it
  30% faster. NVIDIA is explicit that this is an *execution-layer* model designed to sit **beneath**
  a smarter orchestrator, not to be the one model that does everything.
- Kingy.ai reviewed it (2026-08-11) but states plainly: *"Kingy did not run the model, reproduce
  throughput, or independently verify any benchmark."* No independent agentic-loop write-up exists.

**Why test it anyway:** it is the only new release whose architecture matches the profile that
actually goes fast on this hardware, and if it lands near 60–70 tok/s it becomes a useful data point
about *why* the champion is fast — and a plausible sub-agent/executor model even if it never becomes
the daily driver. Run it as a control arm, not a challenger. Deprioritise if bandwidth is limited.

- Tags (live page, "Updated 5 days ago"): `nemotron-3.5-lightning:30b-mlx` / `30b-a3b-mlx` /
  `30b-a3b-nvfp4` = **23 GB**, 256K context (shared digest `8b1474be6e54`);
  `:latest` / `:30b` / `:30b-a3b` / `30b-a3b-q4_K_M` = **25 GB**, **1M context** (digest
  `e7a64ff15fb1`). Note the MLX tags trade the 1M window for 256K.
- Requires Ollama ≥ 0.32.9 (added the Nemotron 3 architecture; Ollama reports the arch as
  `nemotron_h_moe`). The GGUF metadata on `:30b` reports **32.9B** parameters rather than NVIDIA's
  headline "30B total" — a labelling difference, not a fit problem, but don't be surprised by it.
- **Licence discrepancy worth knowing before you rely on it:** the Hugging Face card is
  **OpenMDW-1.1**, but the Ollama tags ship a *different* licence blob — the **NVIDIA Open Model
  License Agreement**. The artefact you'd actually pull carries the NVIDIA terms. Irrelevant for
  local benchmarking, relevant if this ever becomes a daily driver in a work context.
- Caveats: text-only, no vision. Hybrid Mamba-2 backends are new and often need
  architecture-specific kernels and tool-call parser support — NVIDIA's own quickstart pins a
  specific tagged vLLM image (`vllm/vllm-openai:v0.27.1`) and specific `nemotron_v3` / `qwen3_coder`
  parsers, which is a sign the ecosystem is still settling. Six named natural languages, English
  primary.

```bash
ollama pull nemotron-3.5-lightning:30b-mlx
python3 run.py --models nemotron-3.5-lightning:30b-mlx,qwen3-coder:30b
```

## Stretch tier

### Qwen3.8-27B at q8_0 / mxfp8 — 30–32 GB, inside the ceiling but no longer comfortable

`qwen3.8:27b-q8_0` and `27b-mtp-q8_0` are **30 GB**; `27b-mxfp8` (MLX) is **32 GB**. Those sit at the
top of the ~32–38 GB daily-driver band in `scouting/README.md` *before* KV cache. At 64 KB/token,
32K of context is ~2 GB and 128K is ~8 GB on top. A 30 GB weight set plus a 64K window plus macOS is
tight but not absurd on 48 GB. Only worth the download if the 4-bit build wins on the harness and
you want to check whether quantization is costing quality — which is a question the current 7-task
suite cannot answer either. Park it.

### Laguna XS 2.1 — still blocked on macOS/Metal, fourth week running

- 33B total / 3B active MoE, OpenMDW-1.1, 262K context, `q4_K_M` = 20 GB, `nvfp4` (MLX) = 19 GB.
  70.9% SWE-bench Verified / 63.1% Multilingual / 47.6% SWE-bench Pro / 37.5% Terminal-Bench 2.0 —
  vendor-published but under a genuine agentic harness (Laude Harbor + Poolside's `pool` agent,
  500-step cap, sandboxed, mean pass@1 over 2–5 attempts). Now clearly behind Qwen3.8-27B and
  Qwen3.6-35B-A3B on every axis.
- **Re-verified on the live Ollama page today:** still "Updated 3 weeks ago", the *"We are currently
  investigating an issue using Laguna XS 2.1 on macOS"* banner is still there, and the README still
  reads verbatim *"On macOS/Metal it may currently return empty output; the root cause is not yet
  fully understood."* Six Ollama releases have shipped since the last report (v0.32.9–v0.32.14) and
  none of them mentions Laguna.
- **On the workaround and the diagnosis — two different provenance levels.** The
  `/api/generate` + `"raw": true` workaround is **official**: Poolside publishes it in the Ollama
  model page README alongside the "root cause not fully understood" note. It is of no use to this
  repo, though — `"raw": true` bypasses the chat template, so it would not exercise the tool-call
  path `run.py` tests. Separately, a **third-party** setup guide attributes the bug to a *Metal f16
  overflow in the MoE down-projection* with a fix pending in `ggml-org/llama.cpp#25389`. That
  diagnosis is not corroborated by Poolside or Ollama; treat it as unverified.
- Weekly one-line check, unchanged: `ollama run laguna-xs-2.1 "write a python function that reverses
  a string"` — real output means the upstream fix landed.

## Not recommended right now

### New this week, over the memory ceiling
- **Qwen3.8-Max open weights (2026-08-12)** — the large sibling of this week's top pick, and the
  biggest open-weight release in the window. **2.4T total / ~95B active MoE**, on HF as
  `Qwen/Qwen3.8-2.4T-A95B` plus an FP8 variant. Two things worth noting beyond the obvious size
  problem: it is **not Apache 2.0** (custom "Qwen3.8-Max License" with an attribution/revenue-share
  rider, unlike the 27B), and the open-weights drop is **text-only with vision and the 1M context
  stripped** relative to the hosted API model. Context for the 27B headline, not a candidate.
- **GLM-5.3 (Z.ai, 2026-08-14)** — runs on the same **743B** GLM-5.2 base; all gains from
  post-training. Terminal-Bench 3.0 4.6 → 28.3, DeepSWE v1.1 46.2 → 66.9, CyberGym 84.5%. **Weights
  are not published**; Z.ai says roughly two weeks after launch, pending safety hardening. Even when
  they land, a 743B base is nowhere near this machine. Track for the news, not the queue.
- **DeepSeek V4 Pro 0813 (2026-08-13)** — 1.6T total / ~49B active MoE, MIT, 1M context. Reported at
  ~893 GB of weights. Sources conflict on whether the GA weights are actually downloadable yet.
  Either way: not remotely local.

### New this week, wrong category
- **Gemini 3.7 Flash (Google, 2026-08-13)** — closed, API-only. Out of scope.
- **Liquid AI LFM2.5-VL-3B (2026-08-13)** — 3B on-device vision-language model. Too small and wrong
  job.
- **Needle 2 (Cactus Compute, 2026-08-13)** — 45M-parameter tool-calling model, 14 MB binary, 28 MB
  RAM. Genuinely interesting engineering, but three orders of magnitude below the class this repo
  benchmarks.
- **Meta Muse Code** and **DeepSeek Harness** — both are *agent harnesses*, not models. Ollama
  v0.32.11 added `ollama launch muse` and `ollama launch dsh` for them. Not scouting candidates, but
  relevant if you ever want a second agentic scaffold to sanity-check tool-use quality outside
  `run.py`. DeepSeek Harness reportedly passed 135K GitHub stars in four days.

### Now settled — remove from the queue
- **Muse Glimmer 30B** — tested 2026-08-11. 7/7 correctness, 25.0 tok/s / 26.5s TTFT on the MLX tag.
  Does not displace the champion on the current suite. Keep installed if you want an image-input
  model; it is no longer a scouting candidate. `baseline.md` should record this.

### Over the memory ceiling (unchanged)
- **Laguna S 2.1 (118B-A8B)**, **Kimi K2.6 / K3**, **GLM-5.2 (743B)**, **MAI-Code-1-Flash (137B)**,
  **MiniMax M3**, **DeepSeek V4/V4.5/V4 Flash**, **Mistral Small 4 (119B, ~70.8 GB NVFP4)** — all
  still too large. See `candidates-2026-07-27.md` and earlier.

### Surfaced but unverifiable (carried)
- **Qwen3-Coder-Next** — unchanged for a fifth week: secondary sources still conflict on the basics
  and place the release in February 2026. Verify the Ollama tag directly before spending bandwidth.
- **Pokee-Isaac 28B** — unchanged: weights still not published, on-prem API licence only.

## Suggested next step

Ollama first, then a single four-way run. All three candidates have MLX tags and the 2026-08-11
results make MLX the obvious default, so this is one download batch and one command:

```bash
# 1. Upgrade — qwen3.8 needs >= 0.32.12, and .13/.14 both patched its template/renderer
ollama --version           # expect >= 0.32.14

# 2. Pull the three MLX tags (18 + 22 + 23 GB)
ollama pull qwen3.8:27b-mlx
ollama pull qwen3.6:35b-mlx
ollama pull nemotron-3.5-lightning:30b-mlx

# 3. Four-way against the champion
cd benchmark
python3 run.py --models qwen3.8:27b-mlx,qwen3.6:35b-mlx,nemotron-3.5-lightning:30b-mlx,qwen3-coder:30b
```

If bandwidth or time is tight, drop Nemotron — its published SWE-bench Verified is a tie with the
champion, so it is the arm least likely to change a decision.

## What this report cannot tell you

Three runs in a row have now produced 7/7 across every model tested. The suite has stopped being an
evaluation and become a speed test. That matters more this week than last, because:

- **Qwen3.8-27B's entire case is quality.** Its published Terminal-Bench 2.1 (73.0) and SWE-bench
  Pro (61.7) are far above anything else that fits here, and the harness will almost certainly
  report 7/7 — the same 7/7 it gave a model with a third of those scores. A 7/7 tie is not evidence
  the models are equivalent; it is evidence the suite is out of range.
- **The one thing the harness *will* answer well is the dense-vs-MoE speed question**, and that is
  genuinely worth the run: whether Qwen3.8-27B lands nearer 15 (unusable interactively) or 30
  (defensible), and whether an MoE like Qwen3.6-35B-A3B holds champion-class throughput while
  carrying a +23-point SWE-bench Verified advantage. That second outcome is the only path to
  actually replacing the champion rather than trading against it, and no candidate to date has been
  MoE — this is the first week two of them are.
- **Reasoning effort is now a first-class confound.** Qwen3.8 defaults to `xhigh`, Muse Glimmer has
  four levels, Nemotron has an on/off plus thinking budget, Laguna has preserved-thinking. `run.py`
  sets none of them. Whatever each template's default is, that is what gets measured, and the
  defaults are not comparable across models. Worth recording per-model in the run report even
  before it becomes a harness flag.

`benchmark/tasks/README.md` → "Ideas for expanding the dataset" is the actual fix. Until that lands,
treat every correctness result in this repo as "not yet distinguished."

## Sources

- [Qwen/Qwen3.8-27B — Hugging Face model card](https://huggingface.co/Qwen/Qwen3.8-27B)
- [Qwen3.8-27B: Benchmarks, Specs, Local Hardware and Verdict — Kingy AI (2026-08-14, launch-day review; full vendor benchmark table reproduced with footnotes)](https://kingy.ai/blog/qwen3-8-27b-specs-benchmarks-local-hardware/)
- [Qwen3.8-27B with MLX on Apple Silicon — OrcaRouter (2026-08-15; MLX memory ladder, template trap, third-party 5–6 tok/s M4 mini measurement, codex `developer`-role bug)](https://www.orcarouter.ai/blog/qwen-3-8-27b-mlx)
- [qwen3.8 tags — Ollama library (12 tags; 27b-mlx = 18 GB / 256K; q8_0 = 30 GB; mxfp8 = 32 GB; digests confirmed)](https://ollama.com/library/qwen3.8/tags)
- [Release v0.32.12 — ollama/ollama (14 Aug 2026; adds Qwen 3.8 27B + `qwen3.8:27b-mlx`)](https://github.com/ollama/ollama/releases/tag/v0.32.12)
- [Release v0.32.14 — ollama/ollama (15 Aug 2026; marked Latest; `renderers/qwen` fix)](https://github.com/ollama/ollama/releases/tag/v0.32.14)
- [Release v0.32.9 — ollama/ollama (11 Aug 2026; adds the Nemotron 3 architecture)](https://github.com/ollama/ollama/releases/tag/v0.32.9)
- [Release v0.32.11 — ollama/ollama (14 Aug 2026; `ollama launch dsh` / `ollama launch muse`)](https://github.com/ollama/ollama/releases/tag/v0.32.11)
- [nemotron-3.5-lightning tags — Ollama library (11 tags; 30b-mlx = 23 GB / 256K; :latest = 25 GB / 1M)](https://ollama.com/library/nemotron-3.5-lightning/tags)
- [NVIDIA Nemotron 3.5 Lightning — Ollama Blog (2026-08-11)](https://ollama.com/blog/nemotron-3-5-lightning)
- [NVIDIA AI Releases Nemotron 3.5 Lightning + NeMo Switchyard — MarkTechPost (2026-08-11; model-card SWE-bench Verified 51.56/52.80, Terminal-Bench 2.1 24.58/23.46)](https://www.marktechpost.com/2026/08/11/nvidia-ai-releases-nemotron-3-5-lightning-and-nemo-switchyard/)
- [Nemotron 3.5 Lightning Review — Kingy AI (2026-08-11; NVIDIA's controlled table vs Qwen3.6-35B; explicitly no hands-on)](https://kingy.ai/blog/nemotron-3-5-lightning-review/)
- [laguna-xs-2.1 — Ollama library (macOS/Metal empty-output banner still present, re-verified 2026-08-17)](https://ollama.com/library/laguna-xs-2.1)
- [Z.ai Ships GLM-5.3 — MarkTechPost (2026-08-14; 743B base, weights not yet public)](https://www.marktechpost.com/2026/08/14/z-ai-ships-glm-5-3-without-retraining-the-base-model-better-at-complex-coding-and-long-horizon-tasks/)
- [DeepSeek V4 Pro 0813 — Simon Willison (2026-08-12)](https://simonwillison.net/2026/Aug/12/deepseek-v4-pro-0813/)
- [Meet Needle 2 — MarkTechPost (2026-08-13; 45M tool-calling model)](https://www.marktechpost.com/2026/08/13/cactus-compute-needle-2-45m-parameter-tool-calling-model/)
- [NVIDIA-Nemotron-3.5-Lightning-30B-A3B-BF16 model card — Hugging Face (SWE-bench Verified 51.56, Terminal-Bench 2.1 24.58, OpenMDW-1.1, GA 08/11/2026; NVIDIA's controlled comparison table vs Qwen3.6-35B-A3B)](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-BF16)
- [Qwen3.8-Max open weights land on Hugging Face — explainX (2026-08-12; 2.4T-A95B, custom licence)](https://www.explainx.ai/blog/qwen3-8-max-open-weights-live-hugging-face-august-2026)
- [Liquid AI Releases LFM2.5-VL-3B — MarkTechPost (2026-08-13)](https://www.marktechpost.com/2026/08/13/liquid-ai-lfm2-5-vl-3b-on-device-vision-language-model/)
