# Candidate scouting report — 2026-11-02

Baseline: `qwen3-coder:30b` (~50.3% SWE-bench Verified, ~18 GB, 69.4 tok/s / 1.63s TTFT on the
2026-08-11 run). Still champion — nothing has been pulled or benchmarked since. See `baseline.md`.

Window covered: **2026-10-19 → 2026-11-02** (two weeks; no 10-26 report exists).

**Something genuinely new: Recursive Flint (released 2026-10-21).** A 39.8B / ~2.5B-active MoE,
Apache 2.0, with an official Ollama tag, a 22.9 GB footprint that fits this machine, vendor 74.2%
SWE-bench Verified, and vendor-claimed ~125-131 tok/s on an M4 Pro. On paper it is the first
candidate that could beat the champion on *both* correctness and speed. It is the new top pick.

**Research caveats:** search was limited to WebSearch/WebFetch summaries; ollama.com and
huggingface.co were not fetched directly. All benchmark numbers are vendor-published unless stated.
The speed claims come from Recursive's own `rec` engine, which is *not* what Ollama runs. Not
re-verified this week: Ornith/Laguna tags, Ollama version (articles mention v0.40.8/v0.40.9 for Flint).

## Recommended to test now

### 1. Recursive Flint — NEW, top pick

39.8B total / ~2.5B active MoE (49 layers, 256 routed experts, 6 active + 1 shared), Apache 2.0,
262K context, text-only, reasoning always on. Vendor (model card): SWE-bench Verified 74.2%,
Terminal-Bench 2.1 54.9%, SWE-bench Pro v2 89.7%. Ollama default build is a 22.9 GB NVFP4 GGUF;
KV cache is small (~1 GB at 32K, ~7.5 GB at 262K per one article's estimate), so it fits 48 GB with
headroom. vs. champion: ~24 points higher vendor SWE-bench Verified, ~5 GB larger, claimed faster.

Caveats:
- **Speed is unverified under Ollama.** The 125-131 tok/s figures are from Recursive's `rec` engine;
  llama.cpp path is reportedly 1.4-2.6x slower, and one source says the llama.cpp expert workaround
  costs 10-30% throughput. Expect something nearer to champion speed than 2x it.
- Reasoning is always on and shares the output window; the card recommends >=32K output tokens. TTFT
  and total time per task may be worse than the tok/s suggests (cf. GLM-4.7-Flash's 17s TTFT).
- Recursive says it needs more explicit guidance than big paid assistants; break tasks into steps.
- TechCrunch: Qwen3.8-27B beats Flint on Recursive's own six-benchmark average.
- Independent evidence is thin: one Wired reviewer on a 48 GB Mac, small programs only.
- Ollama support: v0.40.8 was macOS-only, v0.40.9 added Linux/Windows; use >= 0.40.9 (repo's last
  recorded Ollama is 0.32.8, so **upgrade Ollama first**).
- Sampling: temp 1.0 / top_p 0.95 / top_k 20 / min_p 0; preserve `reasoning_content` across turns.

```bash
ollama pull flint                    # ~22.9 GB NVFP4 (default tag)
# alternates (tags per secondary sources, unverified): flint:40b-a2b-qat-int4
# or: ollama run hf.co/RecursiveSI/flint-int4-gguf:Q4_1   # 26 GB
```

### 2. Ornith-1.5-35B-A3B (carried)

34.7B / ~3B active MoE, MIT, 262K ctx, vendor 79.0% SWE-bench Verified. Must check structured
`tool_calls` under Ollama. Still zero local runs.

```bash
ollama pull ornith-1.5:35b           # ~23 GB; fallback: hf.co/ornith-ai/Ornith-1.5-35B-A3B-GGUF
```

### 3. Laguna XS 2.1 `nvfp4` (carried)

33B / 3B active, ~20 GB, vendor 70.9% SWE-bench Verified; Metal empty-output bug believed fixed in
newer Ollama (not re-verified).

```bash
ollama pull laguna-xs-2.1:nvfp4
```

### 4. Qwen3.8-27B — NEW to this report (released 2026-08-14), second-tier

27B dense VLM, Apache 2.0, 262K ctx. Vendor: SWE-bench Pro 61.7 (corrected task set), Terminal-Bench
2.1 73.0 (beats Flint's 54.9 on that benchmark). ~14-18 GB at Q4. Dense => expect Devstral-like
speed (roughly 15-25 tok/s on this machine, an estimate), thinking on by default. Worth running as a
quality reference since it out-scores Flint on Recursive's average, but unlikely to win on speed.

```bash
ollama pull qwen3.8:27b
```

### 5. Lower priority (carried): JetBrains Mellum 2.1 Thinking, Nex-N2.5-mini

Unchanged from 2026-10-19: small/fast sidecar options, vendor SWE-bench Verified ~47 (Mellum), no
confirmed Ollama tags.

## Stretch tier

- **NVIDIA Nemotron 3.5 Bolt 74B-A9B (2026-10-15)** — 74B / 9B active, ~22 GB GGUF (+1.7 GB vision
  projector) at ~2-bit-class quant, 256K ctx, small KV cache. Listed in Ollama as
  `nemotron-3.5-bolt:74b-a9b` (25 GB, per morphllm; unconfirmed directly). Fits on paper, but: no
  Bolt-specific coding benchmarks published, an r/unsloth tester saw 4/4 long tool-loop failures past
  100K context, and the license (OpenMDW-1.1) is not OSI-listed — check with legal before any
  PortSwigger use. Low-bit quantisation of a 74B model is a quality risk.
  `ollama pull nemotron-3.5-bolt:74b-a9b`

## Not recommended right now

- **Nemotron 3.5 Super VL 120B-A12B** — 80-90 GB; over ceiling.
- **Ornith-1.5-397B, Qwen3.8-Flash-Next 125B-A6B (120 GB), Mistral Large 4 (1T), Muse Spark Open
  (816B), Reflection Beam (501B)** — far over the memory ceiling or cloud-only.
- **Bonsai-2 (27B ternary, 8.3 GB / 9B, 3.2 GB)** — tiny, no coding benchmarks found.
- **pplx-decider:27b, clef:27b, embeddinggemma-2** — decision/embedding models, not coders.
- **Carried:** LFM2.5-24B-A2B (no caching, license), Granite Switch 4.1, ColGrep-Agent, Lumma-Fev-27B,
  Xing4.0-29B-A4B / Ternary Bonsai 2 27B, Kimi K3, GLM-5.x, MiniMax M3, DeepSeek V4, Ling 3.1 Flash.

## Suggested next step

The bottleneck is still running anything locally (16+ weeks, zero runs). Upgrade Ollama, then:

```bash
brew upgrade ollama   # or update the app; need >= 0.40.9 for Flint
ollama pull flint
ollama pull ornith-1.5:35b
cd benchmark
python3 run.py --models flint,ornith-1.5:35b,qwen3-coder:30b
```

Record: tok/s and TTFT under Ollama (vs. the vendor 125+ claim), reasoning-token overhead, structured
tool-call success, empty completions. Add `qwen3.8:27b` as a quality reference if time allows. Expand
the saturated 7-task harness before trusting any 7/7 result.

## What this report cannot tell you

- All scores are vendor-published; the only independent Flint data point is one anecdotal Wired review.
- Flint's speed headline is for a non-Ollama engine; Ollama numbers are unknown.
- Ollama tags other than `flint` were not confirmed directly on ollama.com.
- Flint and Qwen3.8 benchmark versions/harnesses differ, so cross-model numbers are not comparable.

## Sources

- [Flint on Ollama — Developers Digest](https://www.developersdigest.tech/blog/recursive-flint-ollama-local-coding-model-claude-code-2026)
- [Recursive Flint Explained — Miraflow](https://miraflow.ai/blog/recursive-flint-explained-laptop-coding-model-moe-2026)
- [Recursive launches Flint (TechCrunch coverage) — BeyondTmrw](https://beyondtmrw.org/article/recursive-launches-flint-a-laptop-coding-model-it-says-was-largely-built-by-ai)
- [Flint Mac memory requirements — ModelFit](https://modelfit.io/blog/recursive-flint-mac-memory-requirements/)
- [RecursiveSI/flint-int4-gguf — Hugging Face](https://huggingface.co/RecursiveSI/flint-int4-gguf)
- [Qwen 3.8 27B — Morph](https://www.morphllm.com/qwen-3-8)
- [Best Ollama Models (October 2026) — Morph](https://www.morphllm.com/best-ollama-models)
- [Best Ollama Models — BenchLM](https://benchlm.ai/best/ollama-models)
- [NVIDIA Nemotron 3.5 — BuildMVPFast](https://www.buildmvpfast.com/blog/nvidia-nemotron-3-5-super-vl-bolt-open-models-2026)
- Prior reports: `candidates-2026-10-19.md`, `candidates-2026-10-12.md`
