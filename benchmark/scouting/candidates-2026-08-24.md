# Candidate scouting report — 2026-08-24

Baseline: `qwen3-coder:30b` (~50.3% SWE-bench Verified, ~18 GB, 69.4 tok/s / 1.63s TTFT on the
2026-08-11 run). Still champion — nothing has been pulled or benchmarked since. See `baseline.md`.

**Nothing was tested locally this week**, so last week's open questions are all still open. What
changed instead is the evidence, and it changed in three ways that matter:

1. **A new candidate landed that is the exact shape this repo has been waiting for.**
   **Ornith-1.5-35B-A3B** (2026-08-19, MIT) is a 35B-total / **3B-active MoE** — the same
   architecture class as the champion — and its published coding numbers are above every
   locally-fitting model this report has covered, including Qwen3.8-27B on the rows where they
   overlap. It is on Ollama at **23 GB**. See below.
2. **Someone measured the Qwen3.8-27B Ollama tags on an M4 Pro.** An Ollama bug report filed on
   2026-08-15 (issue #17776) gives real numbers on this exact chip, and they **correct last week's
   pull command**: the MTP GGUF tags are a net loss on Apple Silicon, and the MLX tag lands at
   **20–38 tok/s**, above last week's "15–25" guess. Details in candidate 2.
3. **DFlash 2 shipped (2026-08-18) with drafters for Qwen3.8-27B *and* Muse Glimmer** — the latter
   already installed on this machine. Vendor claims 2.7–3.4× and 3.1–4.6× throughput respectively.
   But the Ollama and llama.cpp paths are both unmerged PRs, and the one independent Apple-Silicon
   test found it *losing* to plain Ollama-MLX. Stretch tier, not "test now."

No new Ollama model support shipped in the window: **v0.32.15 (19 Aug) is Latest** and its changelog
is desktop onboarding, a metadata cache that halves TTFT (~995 ms → ~524 ms), a parser-wedge fix, and
Qwen 3.8 system-message normalisation. Nothing else fit-able reached the library.

Carried-over, still-untested queue: **Qwen3.8-27B**, **Qwen3.6-35B-A3B** (now arguably superseded —
see "Remove from the queue"), **Nemotron 3.5 Lightning 30B-A3B**, **North Mini Code 1.0**. See
`candidates-2026-08-17.md` and earlier.

`baseline.md` is still stale on the environment line (records Ollama 0.30.10 / macOS 26.5.1; the
2026-08-11 run recorded 0.32.8 / 26.5.2). Worth refreshing when you next update it.

## Headline: **Ornith-1.5-35B-A3B is the first candidate that is both MoE-shaped and top of the published table** — 35B/A3B, MIT, 23 GB on Ollama, 79.0 SWE-bench Verified

Last week's report ended with this: *"whether an MoE like Qwen3.6-35B-A3B holds champion-class
throughput while carrying a +23-point SWE-bench Verified advantage — that is the only path to
actually replacing the champion rather than trading against it."*

Ornith-1.5-35B-A3B is that path, with a bigger advantage. Same 35B/A3B shape, **+28.7 points of
published SWE-bench Verified over the champion** (79.0 vs ~50.3), and it beats Qwen3.6-35B-A3B —
the incumbent queue leader with the identical parameter shape — on **every single row** of the
vendor's comparison table. It also beats Muse Glimmer 30B (measured here at 25.0 tok/s on MLX) on
SWE-bench Verified, SWE-bench Pro and Terminal-Bench while being MoE rather than dense.

The catch is provenance, and it is the same catch as every week: all numbers are vendor-run, and the
only third-party tracker with a profile marks the whole family unranked pending independent
coverage. But unlike Qwen3.8-27B, there *is* already an independent hands-on of this specific model
(and of its 9B sibling, which failed badly — the contrast is informative). Details below.

## Recommended to test now

### 1. Ornith-1.5-35B-A3B — new top pick; MoE-shaped, MIT, 23 GB, and the best published coding numbers of anything that fits here

- Ornith AI (the group behind Ornith-1.0, GrandCode and CUDA-L2; the model cards link out to
  `deep-reinforce.com`, and coverage also refers to the lab as **DeepReinforce**), released
  **2026-08-19**, **MIT licence** — the most permissive licence of
  any candidate in this report's history. **35B total / ~3B active MoE**, **262,144-token context**
  (YaRN for longer). Hugging Face lists the architecture as **`qwen3_5_moe`** and the repo as
  image-text-to-text + text-generation across 16 safetensors shards — i.e. it is a Qwen3.5-MoE
  derivative with a vision encoder, continued pretraining, mid-training and RL post-training on top.
- **Why the architecture matters here, again:** every candidate this repo has actually measured has
  been dense, and every one lost on speed (Devstral 15.4, Muse Glimmer 13.7 GGUF / 25.0 MLX, against
  the champion's 69.4). The champion is a 3.3B-active MoE. This is a 3B-active MoE. It is the first
  candidate whose *shape* predicts champion-class throughput rather than a two-thirds haircut.
- **Ollama availability — confirmed on the live library page (3 tags, "Updated 4 days ago", 25.8K
  downloads):**
  - `ornith-1.5:35b` — **23 GB**, 256K context, Text + Image, manifest `9f3b89b25219`. This is the
    one to pull.
  - `ornith-1.5:9b` — 6.6 GB. **Do not bother** — see "Not recommended."
  - `ornith-1.5:397b` — 242 GB. Far over the ceiling.
  - **Two gaps worth knowing before you type the command.** There is **no `:latest` tag**, so
    `ollama run ornith-1.5` will not resolve — you must specify `:35b`. And there is **no `-mlx`
    tag**, so on Ollama this is the GGUF/llama.cpp path only. Given this repo's own measurement that
    MLX is worth ~1.8× over GGUF on a dense 30B, that is a real handicap — though it may matter far
    less for a 3B-active MoE, since the champion posts 69.4 tok/s on a plain GGUF tag. Official MLX
    builds do exist on Hugging Face but would need `mlx-lm` rather than `run.py` — and **mind the
    repo name**: `ornith-ai/Ornith-1.5-35B-A3B-MLX` is the **BF16 build at 69.3 GB** and will not
    fit here. The usable ones are the separate `-MLX-4bit` / `-MLX-6bit` / `-MLX-8bit` repos.
  - Official GGUF repo carries BF16, Q4_K_M, Q5_K_M, Q6_K, Q8_0. The vision encoder is a **separate
    artefact**: the Ollama `:35b` manifest reads 22 GB of Q4_K_M language model + a **903 MB / 447M-
    parameter BF16 CLIP projector**. Whether Ollama loads that projector eagerly is the same question
    this report raised for Muse Glimmer, where an independent llama.cpp run saw 14.4 → 3.67 tok/s
    once the projector was loaded. **Watch for this in the harness numbers.**
- **Ollama version risk is low, unusually.** Because the arch is `qwen3_5_moe`, existing Qwen3.5-MoE
  support should cover it — no new architecture was added in v0.32.15, and the model is already
  serving in the library (the `:35b` manifest reports arch `qwen35moe`, 35.5B params). Contrast with
  Nemotron's `nemotron_h_moe` (needed 0.32.9) and Qwen3.8 (needed 0.32.12 and then **three**
  consecutive template/renderer fixes in 0.32.13, 0.32.14 and 0.32.15).
- **Published coding/agentic scores — all vendor (Ornith AI), averaged over 5 runs.** Against
  Qwen3.6-35B-A3B (the same-shape incumbent) and Muse Glimmer 30B (the dense model measured here):

  | Benchmark | Ornith-1.5-35B-A3B | Qwen3.6-35B-A3B | Muse Glimmer 30B | Champion |
  |---|---|---|---|---|
  | SWE-bench Verified | **79.0** | 73.4 | 76.0 | ~50.3 |
  | SWE-bench Pro | **59.6** | 49.5 | 51.2 | — |
  | SWE-bench Multilingual | **71.4** | 67.2 | — | — |
  | Terminal-Bench 2.1 (Terminus-2) | **67.8** | 52.5 | 51.7 | — |
  | Terminal-Bench 2.1 (Claude Code) | **68.5** | 49.2 | — | — |
  | MCP-Atlas | 70.2 | 62.8 | **75.5** | — |
  | GPQA Diamond | **89.2** | 86.0 | 83.5 | — |
  | NL2Repo | **46.2** | 29.4 | — | — |
  | DeepSWE | **22.0** | 0 | — | — |

  - The **Terminal-Bench margin is the striking one**: +15.3 over Qwen3.6-35B-A3B and +16.1 over
    Muse Glimmer on the same 2.1 version. For reference, Qwen3.8-27B's vendor-published
    Terminal-Bench 2.1 is 73.0 — still ahead, but Qwen published no SWE-bench Verified at all, so
    Ornith is the only candidate offering a **directly comparable** number against the champion.
  - **Muse Glimmer still wins MCP-Atlas (75.5 vs 70.2)** — tool orchestration is the one axis where
    the model already installed here is ahead. Given that tool-calling reliability is priority #2 in
    `scouting/README.md`, that is worth keeping in view rather than dismissing.
- **Provenance warnings, and there are four:**
  1. **Every number is Ornith-run.** BenchLM's profile for the 397B flagship marks **all 18
     benchmark rows provider-reported** and states the model "does not yet have enough sourced
     coverage for a verified position." No lab has published a controlled run of any Ornith-1.5
     model.
  2. **They modified the chat template for their own evaluations.** The footnotes state plainly:
     *"We adjust the Qwen chat template to ensure consistency between training and inference"* for
     both Terminal-Bench variants, and modified Harbor to align with vLLM's `reasoning_content` key.
     That is a defensible engineering choice and also a reason the numbers may not reproduce under
     an unmodified template — which is exactly what `run.py` will use.
  3. **Harnesses are mixed across the table.** The 397B's headline 86.1 is Terminus-2; the 35B's
     68.5 is Claude Code. Different harnesses are different games.
  4. The vendor's own DeepSWE row (22.0 vs 0 for Qwen3.6-35B-A3B) and Frontier-Bench row (5.1 vs
     1.4) are the kind of near-zero-baseline comparisons that flatter whoever ran them.
- **Independent evidence — thin, but it exists, and it splits by model size.** MindStudio ran the
  35B-A3B on 2026-08-20 (single A100 80 GB, vLLM, BF16, ~74 GB VRAM including KV cache) on an
  open-ended agentic build task: add a real-time price-alert feature to a live Dockerised FastAPI +
  WebSocket + Redis crypto dashboard, with no step-by-step instructions. It **planned, explored the
  codebase, implemented, wrote and ran its own tests, and self-verified before stopping** — and
  noticed that a port it wanted was occupied by vLLM itself and adjusted. That is a genuine agentic
  loop, not a single-turn benchmark, and it went well.
  The **same tester's 9B run failed hard** on the same day (see "Not recommended"), and concluded
  *"parameter count and architecture still matter more than training methodology alone."* Single
  tester, single task, not on Apple Silicon, no throughput published — directional only.
- **Risks/caveats, in order of how likely they are to bite:**
  - **No MLX tag on Ollama.** GGUF only through `run.py`. This is the biggest unknown and the main
    thing the run will answer.
  - **Vision projector bundled** (mmproj in the GGUF repo, "Text, Image" on the Ollama tag). Same
    concern as Muse Glimmer: a text-only harness may be paying for a capability it never uses.
  - **Reasoning/thinking behaviour is undocumented on the Ollama page** — the README there is three
    benchmark images and no usage guidance at all. Whatever the template default is, that is what
    the harness measures. Record it.
  - Third-party notes report the router selects **8 of 256 experts per token**, so all experts must
    stay resident — normal MoE behaviour, but it means the 23 GB is genuinely 23 GB of weights, not
    a streaming trick.
  - Model card serving requirements (Transformers ≥ 5.8.1, vLLM ≥ 0.19.1, SGLang ≥ 0.5.9) are for
    the non-Ollama paths; noted in case you want to A/B the MLX build outside `run.py`.
  - **"Self-improving" describes the training loop, not the artefact.** The downloaded weights do
    not retrain themselves. Ignore the marketing framing.
  - No technical report beyond the launch blog, no knowledge cutoff, no safety report.

```bash
# Prerequisite: Ollama >= 0.32.15 (the 2026-08-11 run recorded 0.32.8)
ollama --version
ollama pull ornith-1.5:35b          # 23 GB — note: no :latest tag, no -mlx tag
cd benchmark
python3 run.py --models ornith-1.5:35b,qwen3-coder:30b
```

### 2. Qwen3.8-27B — still worth running, and now with real M4 Pro numbers. **Change the tag from last week's command.**

Substance unchanged from `candidates-2026-08-17.md` (27B dense, Apache 2.0, 262K native, hybrid
Gated DeltaNet 48+16 layers, Terminal-Bench 2.1 **73.0** / SWE-bench Pro **61.7** / LiveCodeBench v6
**90.3**, all vendor, no SWE-bench Verified published). What is new is measurement, and it is on this
chip.

- **Ollama issue #17776, filed 2026-08-15 on an Apple M4 Pro / macOS / Ollama 0.32.13, still open
  and labelled `bug`.** Two prompts × 200 tokens, temperature 0, three reps, with a proper negative
  control (a no-MTP build, to prove the protocol measures speculation and not vocabulary):

  | Tag | MTP heads | Predictable | Unpredictable |
  |---|---|---|---|
  | `27b-q4_K_M` (GGUF) | no | 11.91 tok/s | 11.78 tok/s |
  | `27b-mtp-q4_K_M` (GGUF) | yes | 11.40 tok/s | **5.14 tok/s** |
  | `27b-nvfp4` (MLX) | yes | **38.36 tok/s** | 20.26 tok/s |

- **Two conclusions, both actionable:**
  1. **The MTP GGUF tag is a trap on Apple Silicon.** When drafts are rejected it runs at 5.14 tok/s
     — *2.3× slower than no speculation at all* — and when they are accepted it only just matches the
     no-heads baseline. The draft costs more than a full forward pass. **And `qwen3.8:latest` /
     `:27b` are the MTP build** (they share digest `22130167c4c2`; the non-MTP GGUF is the separate
     `27b-q4_K_M`, digest `25b843619e94`). Anyone pulling the obvious default gets the slow one.
     The reporter also saw 5.7 tok/s at temperature 0.7, suggesting sampling degrades acceptance
     further.
  2. **The MLX tag is much better than last week's estimate.** 20.26–38.36 tok/s on an M4 Pro
     against last week's "~15–25 tok/s honest expectation band." `27b-nvfp4` shares digest
     `5642e97495e1` with `27b-mlx`, so this is the tag last week's report already recommended. At
     ~20–38 vs the champion's 69.4 this is still an interactive regression, but it is a
     *defensible* one rather than a Devstral-class one.
- **A second independent Apple-Silicon data point, on a bigger chip.** An M5 Max hands-on
  (2026-08-20) got **24–56 tok/s from plain Ollama-MLX** across thinking levels (56 at `low`, 24–47
  at `xhigh`), and concluded `medium` is the sensible balance. Separately, an M4 Max oMLX recipe
  measured 24.9 tok/s prose / 25.9 code with speculation *off*, rising to 48.0/65.5 with oMLX's
  native MTP at k=3 — note that oMLX's MTP implementation clearly works where Ollama's GGUF one does
  not, which supports reading #17776 as an Ollama implementation cost rather than a model defect.
- **Carried caveats, unchanged and still the most likely sources of trouble:** reasoning effort
  defaults to **`xhigh`** and `run.py` sets nothing; `preserve_thinking` is on by default and
  accumulates think blocks across turns (turn it off with
  `chat_template_kwargs: {"preserve_thinking": False}` rather than waiting for a template patch);
  the 1M context is static YaRN, not native — do not enable it; the vision projector (~0.9 GB) is
  bundled; a GitHub issue reports `27b-mlx` rejecting the `developer` role on `/v1/responses`,
  breaking `ollama launch codex` (direct `ollama run` unaffected). v0.32.15 added another Qwen 3.8
  fix (system-message normalisation), so **install ≥ 0.32.15** and re-record the version.

```bash
ollama pull qwen3.8:27b-mlx     # 18 GB — NOT :latest, NOT any -mtp- tag
python3 run.py --models qwen3.8:27b-mlx,qwen3-coder:30b
```

### 3. Nemotron 3.5 Lightning 30B-A3B — keep as a control arm only, and drop it first if bandwidth is tight

Unchanged from last week and now weaker in relative terms: its SWE-bench Verified of 51.56/52.80 was
already a wash with the champion's ~50.3, and Ornith-1.5-35B-A3B's 79.0 puts a second MoE well
clear of it. Its Terminal-Bench 2.1 of 24.58 is the lowest of any candidate here. NVIDIA is explicit
that it is an *execution-layer* model meant to sit beneath a smarter orchestrator.

The reason to keep it on the list at all is unchanged: it is a 3B-active hybrid Mamba-2/MoE, so if it
lands near 60–70 tok/s it tells you something real about *why* the champion is fast, and it is a
plausible sub-agent model. But with Ornith now supplying a second MoE arm that is also a quality
challenger, Nemotron's diagnostic value is largely duplicated. **Deprioritise.**

- Tags unchanged: `nemotron-3.5-lightning:30b-mlx` / `30b-a3b-mlx` / `30b-a3b-nvfp4` = **23 GB**,
  256K (digest `8b1474be6e54`); `:latest` / `:30b` = 25 GB, 1M context (`e7a64ff15fb1`). Requires
  Ollama ≥ 0.32.9. Licence discrepancy still stands (HF card OpenMDW-1.1, Ollama tags ship the NVIDIA
  Open Model License).

## Stretch tier

### DFlash 2 (2026-08-18) — the largest potential speed win available, and not yet installable through a supported path

Inco AI released DFlash 2 with **official drafters for Qwen3.8-27B and for Meta's Muse Glimmer** —
and Muse Glimmer 30B is *already installed on this machine* from the 2026-08-11 run. Claimed
throughput versus autoregressive decoding: **2.7–3.4× on Qwen3.8-27B**, **3.1–4.6× on Muse
Glimmer**. If the Muse Glimmer figure held on this hardware it would take the measured 25.0 tok/s to
somewhere north of 75 — i.e. champion-class speed from a model with published SWE-bench Verified of
76.0. That is the single most interesting hypothetical in this report.

Three reasons it is stretch tier and not "test now":

- **No supported install path.** Ollama support exists only as **unmerged PR #17865** ("mlx: add
  DFlash2 support", opened 19 Aug — build from source, `--experimental`, hand-written Modelfile with
  a `DRAFT` line); llama.cpp support only as **unmerged PR #27342** (opened 18 Aug from
  `z-lab:dflash2`, still awaiting two approving reviews). Neither is in a release, and there is no
  `-dflash2` tag in the Ollama library for either target.
- **The one independent Apple-Silicon test found it losing.** The M5 Max hands-on above ran
  DFlash 2 in llama.cpp (that unmerged PR, GGUF only) against plain Ollama-MLX for Qwen3.8-27B and
  measured **11–35 tok/s for DFlash 2 versus 24–56 tok/s for plain Ollama** — the opposite of the
  advertised direction. Vendor's own headline Apple number (~70 tok/s) is on an **M5 Max**, a chip
  generation and tier above this one.
- **All DFlash 2 speed claims are Inco-published**, mostly on A100/SGLang. The acceptance-length
  tables (the underlying mechanism) are more credible than the throughput multipliers.
- Separately, a third-party M4 Max repo notes DFlash 2's **oMLX** integration was, as of 2026-08-18,
  *not publicly installable* (closed-source fork DMG, private dependency repo).

**Park it, but watch for the merge.** The moment either PR lands in a tagged Ollama release, Muse
Glimmer + DFlash 2 becomes the cheapest possible route to "champion speed at Muse Glimmer quality"
with a model that is already on disk.

### Laguna XS 2.1 — still blocked on macOS, **but new MLX tags landed this week and they are a different code path**

Fifth week on this list, and the first week with something new to test.

- 33B total / 3B active MoE, OpenMDW-1.1, 262K context, 40 layers (10 global + 30 SWA, 512-token
  window), FP8 KV cache. 70.9% SWE-bench Verified / 63.1% Multilingual / 47.6% SWE-bench Pro / 37.5%
  Terminal-Bench 2.0 — vendor-published but under a genuine agentic harness (Laude Harbor +
  Poolside's `pool` agent, 500-step cap, sandboxed, mean pass@1 over 2–5 attempts). Now clearly
  behind Ornith-1.5-35B-A3B on every comparable axis.
- **The macOS banner is still there** — re-verified today, verbatim: *"On macOS/Metal it may
  currently return empty output; the root cause is not yet fully understood and we're investigating
  it with the Ollama team."*
- **But the tags page now reads "Updated 3 days ago"** and carries MLX builds that were not in last
  week's report: `laguna-xs-2.1:nvfp4` **MLX, 20 GB** (3 days ago), `:mxfp8` MLX 40 GB (3 days ago),
  `:mlx-bf16` 68 GB (4 days ago). The GGUF tags (`:latest`, `:q4_K_M` = 20 GB, `:q8_0` = 36 GB,
  `:bf16` = 67 GB) are still "1 month ago" and untouched.
- **Why that is worth ten seconds of your time:** the third-party diagnosis of this bug (uncorroborated
  by Poolside or Ollama) is a **Metal f16 overflow in the MoE down-projection**, with a fix pending in
  `ggml-org/llama.cpp#25389`. That is a *ggml/Metal* defect. The MLX engine is a different backend
  entirely. New MLX tags appearing days ago, while the banner (which predates them) stays up, is
  exactly the situation where the banner may simply be stale for the MLX path.
- **Revised weekly check — test the MLX tag specifically, not the default:**

```bash
ollama pull laguna-xs-2.1:nvfp4
ollama run laguna-xs-2.1:nvfp4 "write a python function that reverses a string"
# Real output => promote to "test now" next week. Empty output => leave it here.
```

  Note the official `"raw": true` workaround remains useless for this repo — it bypasses the chat
  template, so it would not exercise the tool-call path `run.py` tests.

### Qwen3.8-27B at q8_0 / mxfp8 — 30–32 GB, unchanged, still parked

`27b-q8_0` / `27b-mtp-q8_0` = 30 GB; `27b-mxfp8` (MLX) = 32 GB. Top of the ~32–38 GB daily-driver
band before KV cache (~64 KB/token, so ~2 GB at 32K, ~8 GB at 128K). Only worth the bandwidth if the
4-bit build wins the harness and you want to isolate quantization quality — a question the current
7-task suite cannot answer either.

## Not recommended right now

### New this week, but the wrong member of a good family
- **Ornith-1.5-9B** (6.6 GB, `ornith-1.5:9b`) — dense 9B, vendor-published SWE-bench Verified 70.6 /
  Terminal-Bench 2.1 47.0, which on paper would be remarkable at that size. **An independent
  hands-on published 2026-08-20 (A100, vLLM, Hermes-style agent scaffold) failed it outright**: on a
  real AWS CLI provisioning task it burned ~43,000 tokens in ~7 minutes without completing step one,
  made repeated typos in its own commands, could not invoke its shell tool after being unblocked,
  proposed switching to a non-existent browser tool, and then **emitted a stretch of hallucinated
  Chinese instead of a valid command**. A much simpler self-contained-HTML task also produced garbled
  output. The same tester's 35B-A3B run on the same day went well. Treat the 9B as a benchmark-gap
  cautionary tale, not a candidate. *(Note carefully: this failure is the 9B's, not the 35B's — do
  not carry it forward against the top pick.)*
- **Ornith-1.5-397B** — 242 GB on Ollama. Not in the conversation.

### New this week, over the memory ceiling or wrong category
- **OX Alpha / "stealth/ox-alpha" (surfaced 2026-08-20)** — anonymous model on OpenRouter, free
  one-week preview, reported 80% DeepSWE pass@1 and a 1,048,576-token window. Independent
  fingerprinting puts it at ~744B total / ~40B active and attributes it to an unreleased Zhipu
  GLM-5.x multimodal flagship at claimed 99% confidence. **No weights, no attribution, API-only,
  preview expected to end ~27 Aug.** Not a scouting candidate; noted because it is the week's loudest
  story and because it will likely reappear as a GLM weights drop.
- **GLM-5.3 weights (Z.ai)** — the two-week open-weights promise made at the 14 Aug launch points at
  **~28 August**, i.e. plausibly in next week's window. Same **744B / ~40B active** base as GLM-5.2,
  200K context. Nowhere near this machine even at Q4. Track for the news; it will not enter the queue.
- **Muse Spark 1.2 weights (Meta)** — announced open by Zuckerberg on 10 Aug, **still not published**;
  the model remains proprietary on Artificial Analysis. Flagship-scale anyway.
- **DeepSeek V4 Flash Vision (Exp), 2026-08-21** — 284B-class MoE lineage. Too large.
- **GLM-5.2 Turbo (2026-08-17)** — API tier on the 744B base. Too large, no weights.
- **MiniMax H3** — 33B omni-modal, and it *would* fit, but it is a video/audio generative system, not
  a coding agent, and the MiniMax licence excludes US/EU commercial use. Wrong job.
- **Gemini 3.7 Flash**, **Microsoft MAI-Thinking-1**, **ByteDance Seed 2.1 Turbo** — all closed,
  API-only. Out of scope.

### Remove from the queue — superseded, not rejected
- **Qwen3.6-35B-A3B** has been the standing #1 or #2 pick for five weeks and has never been pulled.
  Ornith-1.5-35B-A3B is the **same parameter shape, the same 3B active, a comparable Ollama footprint
  (23 GB vs 22–24 GB), a more permissive licence (MIT vs Apache 2.0), and beats it on every published
  row** — including +5.6 SWE-bench Verified, +10.1 SWE-bench Pro and +15.3 Terminal-Bench 2.1.
  Ornith's table is Ornith's own, so this is not proof; but there is no longer a scenario where you
  would spend 22 GB of bandwidth on Qwen3.6-35B-A3B *before* spending 23 GB on Ornith. **Demote to
  fallback**: pull it only if Ornith's numbers fail to survive contact with the harness. The
  still-unverified Qwen3.6 `-mtp-` question is also now much less interesting given #17776 — MTP on
  Apple Silicon looks like a liability in Ollama's GGUF path, not a free speed win.
- **Muse Glimmer 30B** — settled 2026-08-11 (7/7, 25.0 tok/s MLX, 26.5s TTFT). Not a scouting
  candidate. It re-enters the conversation only via DFlash 2, above.

### Over the memory ceiling (unchanged)
- **Laguna S 2.1 (118B-A8B)**, **Kimi K2.6 / K3 (2.8T)**, **GLM-5.2 (744B)**, **MAI-Code-1-Flash
  (137B)**, **MiniMax M3 (428B)**, **DeepSeek V4/V4.5/V4-Pro/V4-Flash**, **Mistral Small 4 (119B)**,
  **Qwen3.8-Max (2.4T-A95B)**, **Qwen3.5-397B** — all still far too large. See
  `candidates-2026-07-27.md` and later.

### Surfaced but unverifiable (carried)
- **Qwen3-Coder-Next** — unchanged for a sixth week: secondary sources still conflict on the basics
  and place the release in February 2026. Verify the Ollama tag directly before spending bandwidth.
- **Pokee-Isaac 28B** — unchanged: weights still not published, on-prem API licence only.
- **North Mini Code 1.0** — still in the queue on paper (67.6% SWE-bench Verified, 40.2% SWE-bench
  Pro, 36.0% Terminal-Bench 2.0 per Poolside's comparison table), but now below both top picks on
  every axis. Not worth a pull this cycle.

## Suggested next step

One upgrade, two pulls (46 GB), one three-way run. Both picks are the shapes the harness can
actually adjudicate — one MoE, one dense — which makes this the cleanest architecture A/B this
report has been able to propose.

```bash
# 1. Upgrade — v0.32.15 is Latest and patched Qwen 3.8 again; it also halves TTFT via a metadata cache
ollama --version                    # expect >= 0.32.15
                                    # (v0.33.0-rc2 exists as a pre-release — don't benchmark on an rc)

# 2. Pull the two candidates
ollama pull ornith-1.5:35b          # 23 GB — MoE 35B/A3B, GGUF only (no -mlx tag exists)
ollama pull qwen3.8:27b-mlx         # 18 GB — MLX; do NOT pull :latest or any -mtp- tag

# 3. Three-way against the champion
cd benchmark
python3 run.py --models ornith-1.5:35b,qwen3.8:27b-mlx,qwen3-coder:30b
```

If bandwidth is tight, **drop Qwen3.8-27B, not Ornith**. Qwen3.8's speed profile on this chip is now
reasonably well characterised by issue #17776 (~20–38 tok/s on MLX) and it published no SWE-bench
Verified, so the run would mostly confirm a known number. Ornith-1.5-35B-A3B is unmeasured on Apple
Silicon by anyone, on any path, and its whole case rests on a shape claim this harness can test in
one command.

Two things to record in the run report that `run.py` does not currently capture:

1. **Whether the Ornith build loads its vision projector eagerly.** Muse Glimmer's independent
   llama.cpp run went 14.4 → 3.67 tok/s once the projector loaded. If Ornith's tok/s comes in
   absurdly low for a 3B-active MoE, suspect this before suspecting the model.
2. **The thinking/reasoning default each model actually used.** Qwen3.8 defaults to `xhigh`; Ornith's
   Ollama page documents nothing at all. These are not comparable across models and they dominate
   both TTFT and token count.

## What this report cannot tell you

Three consecutive runs have produced 7/7 across every model tested, and this week does not change
that — it sharpens why it matters:

- **Ornith-1.5-35B-A3B will almost certainly score 7/7**, the same 7/7 the suite gave a model with
  29 fewer points of published SWE-bench Verified. A tie is not evidence of equivalence; it is
  evidence the suite is out of range. `benchmark/tasks/README.md` → "Ideas for expanding the dataset"
  remains the actual fix.
- **What the run *will* answer, and it is the question this report has been circling for five
  weeks: does a 3B-active MoE hold champion-class throughput on this machine when it is not the
  champion?** Every dense candidate has landed at 13–25 tok/s. If Ornith lands near 60–70, the
  dense-vs-MoE story is confirmed and the only remaining obstacle to replacing the champion is
  proving the quality claim — which needs a harder task set, not a faster model. If it lands near 25
  on GGUF, the missing `-mlx` tag becomes the story.
- **Every quality number in this report is vendor-published.** Ornith's are vendor-run with a
  modified chat template; Qwen's are vendor-run with in-house graders; Poolside's are vendor-run but
  under a real agentic harness. The independent evidence base for this entire size class is: one
  24 GB-M4-Pro llama.cpp write-up of Muse Glimmer, two A100 hands-ons of Ornith (one pass, one
  fail), one M4 Pro throughput bug report, and two Apple-Silicon speed posts. That is the state of
  the art in verification, and it is thin.

## Sources

- [Ornith-1.5: From Self-Scaffolding to Self-Improvement — Ornith AI launch report (2026-08-19; full vendor benchmark tables for 397B / 35B-A3B / 9B, plus evaluation footnotes incl. the modified Qwen chat template)](https://ornith.ai/ornith_1_5.html)
- [ornith-1.5 — Ollama library (3 tags; 35b = 23 GB / 256K / Text+Image; no `:latest`, no `-mlx`; "Updated 4 days ago")](https://ollama.com/library/ornith-1.5)
- [ornith-1.5 tags — Ollama library (manifest digests: 35b `9f3b89b25219`, 9b `e5df7dcdd8a2`, 397b `337c6db6be12` / 242 GB)](https://ollama.com/library/ornith-1.5/tags)
- [ornith-ai/Ornith-1.5-35B-A3B — Hugging Face model card (MIT, 262,144 context, `qwen3_5_moe`, serving requirements)](https://huggingface.co/ornith-ai/Ornith-1.5-35B-A3B)
- [ornith-ai/Ornith-1.5-35B-A3B-GGUF — Hugging Face (BF16, Q4_K_M, Q5_K_M, Q6_K, Q8_0)](https://huggingface.co/ornith-ai/Ornith-1.5-35B-A3B-GGUF)
- [ornith-ai/Ornith-1.5-35B-A3B-MLX — Hugging Face (**BF16, 69.3 GB** — the quantized MLX builds are the separate `-MLX-4bit` / `-6bit` / `-8bit` repos; none are on Ollama)](https://huggingface.co/ornith-ai/Ornith-1.5-35B-A3B-MLX)
- [ornith-1.5:35b manifest — Ollama (22 GB Q4_K_M language model + 903 MB / 447M-param BF16 CLIP projector; arch `qwen35moe`, 35.5B params)](https://ollama.com/library/ornith-1.5:35b)
- [Ornith-1.5: Open-Weight Family Claims to Beat Claude Opus 4.8 — OrcaRouter (2026-08-19; labels every score vendor-reported, notes BenchLM keeps the family unranked, confirms the 23 GB Ollama build)](https://www.orcarouter.ai/blog/ornith-1-5-open-weights-explained)
- [Ornith 1.5 35B-A3B: Local Deployment, VRAM, and Real-World Tests — MindStudio (2026-08-20; independent A100/vLLM agentic build task, ~74 GB VRAM, model planned/built/tested/self-verified)](https://www.mindstudio.ai/blog/ornith-1-5-35b-a3b-local-run)
- [Ornith 1.5 9B: Local Test Results Expose a Benchmark Gap — MindStudio (2026-08-20; independent 9B failure: ~43K tokens without completing step one, shell-tool failure, hallucinated Chinese)](https://www.mindstudio.ai/blog/ornith-1-5-9b-local-test)
- [Ornith-1.5 35B-A3B Review for Local Coding Agents — WaveSpeed (2026-08-21; explicitly no hands-on benchmark; GGUF file list, 2×80 GB reference serving recipe, test-protocol checklist)](https://wavespeed.ai/blog/ai-models/ornith-1-5-35b-a3b-review/)
- [Qwen3.8-27B MTP variants are 2x slower than non-MTP on Apple Silicon — ollama/ollama issue #17776 (opened 2026-08-15, still open, labelled bug; Apple M4 Pro, Ollama 0.32.13; GGUF 11.78, MTP-GGUF 5.14, MLX-nvfp4 38.36/20.26 tok/s, with negative control)](https://github.com/ollama/ollama/issues/17776)
- [DFlash 2: Keep Drafting Parallel — Inco AI (2026-08-18; drafters for Qwen3.8-27B and Muse Glimmer, 2.7–3.4× / 3.1–4.6× claims, acceptance-length tables, Ollama PR #17865 and llama.cpp PR #27342 install recipes)](https://inco.ai/blog/dflash2/)
- [Qwen3.8-27B: Low vs xHigh Thinking + DFlash2 Speculative Decoding on M5 Max — Execute Automation via daily.dev (2026-08-20; DFlash2/llama.cpp 11–35 tok/s vs plain Ollama-MLX 24–56 tok/s; DFlash 2 unmerged, GGUF-only)](https://daily.dev/posts/qwen3-8-27b-low-vs-xhigh-thinking-dflash2-speculative-decoding-on-m5-max--ud8lzf0bl)
- [Qwen 3.8 27B on Apple Silicon: 48–65 tok/s with oMLX native MTP — Weschera (2026-08-18; M4 Max 128 GB, measured ladder: oMLX baseline 24.9/25.9 tok/s, +native MTP k=3 48.0/65.5; raw JSON published; notes DFlash 2's oMLX build was not publicly installable)](https://github.com/Weschera/Qwen3.8-27B-oMLX-MTP-Mac)
- [Release v0.32.15 — ollama/ollama (19 Aug 2026, marked Latest; metadata cache halves TTFT, parser-wedge fix, Qwen 3.8 system-message normalisation)](https://github.com/ollama/ollama/releases/tag/v0.32.15)
- [laguna-xs-2.1 — Ollama library (re-verified 2026-08-24: macOS/Metal empty-output banner still present; new MLX tags `nvfp4` 20 GB and `mxfp8` 40 GB dated 3 days ago, `mlx-bf16` 68 GB 4 days ago, GGUF tags still 1 month old)](https://ollama.com/library/laguna-xs-2.1)
- [Latest AI Developments: August 2026 Update — Local AI Zone (2026-08-22; OX Alpha fingerprinting to Zhipu GLM-5.x at ~744B/40B active, free preview ending ~27 Aug; month-wide release timeline)](https://local-ai-zone.github.io/blog/ai-updates-august-2026.html)
- [Self-Hosting GLM-5.3: Get Ready for the Open-Weights Drop — apidog (GLM-5.3 weights promised ~28 Aug 2026; 744B total / ~40B active, 200K context)](https://apidog.com/blog/self-host-glm-5-3-open-weights/)
- [Muse Spark 1.2 — Artificial Analysis (weights still proprietary as of this report, despite the 10 Aug open-weights announcement)](https://artificialanalysis.ai/models/muse-spark-1-2)
- [New AI Model Releases — August 2026 Timeline, LLM Gateway (release dating for GLM-5.2 Turbo, 17 Aug, and GLM-5.3, 14 Aug; Ornith 1.5 is **not** on this timeline — its 19 Aug date comes from the vendor blog and OrcaRouter)](https://llmgateway.io/timeline)
