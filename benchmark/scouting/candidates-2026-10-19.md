# Candidate scouting report — 2026-10-19

Baseline: `qwen3-coder:30b` (~50.3% SWE-bench Verified, ~18 GB, 69.4 tok/s / 1.63s TTFT on the
2026-08-11 run). Still champion — nothing has been pulled or benchmarked since. See `baseline.md`.

Window covered: **2026-10-12 → 2026-10-19**.

**Modest week: a couple of new small releases, none that clearly beats last week's queue.** The big
news (Meta Muse Spark Open, Reflection Beam) is far over the memory ceiling. The new small models
(Mellum 2.1, LFM2.5-24B-A2B) are speed/size plays with *lower* published SWE-bench than the champion
or the queued candidates. The carried queue from `candidates-2026-10-12.md` is unchanged.

**Research caveats:** search was limited to WebSearch/WebFetch summaries; huggingface.co / ollama.com
were not fetched directly, so **no Ollama tags were confirmed for any new model**. All benchmark
numbers below are vendor-published, not independently verified. Not re-verified this week: Ollama
version newer than v0.34.4, Laguna Metal fix, `ornith-1.5:35b` tag, llama.cpp PR #29012.

## Recommended to test now

Carried over unchanged — still zero local runs in 14+ weeks. Nothing new displaces them.

### 1. Ornith-1.5-35B-A3B (still top pick)

34.7B total / ~3B active MoE, MIT, 262K ctx, vendor 79.0 SWE-bench Verified (vendor-published).
Mandatory check: structured `tool_calls` under Ollama (serving recipes rely on vLLM/SGLang parsers;
no Ollama-specific tool-call test found). Sampling: temp 0.6 / top_p 0.95 / top_k 20.

```bash
ollama pull ornith-1.5:35b          # ~23 GB; fallback: ollama run hf.co/ornith-ai/Ornith-1.5-35B-A3B-GGUF
```

### 2. Laguna XS 2.1 `nvfp4`

33B / 3B-active MoE, ~20 GB, vendor 70.9% SWE-bench Verified. Metal empty-output bug believed fixed
in Ollama v0.34.4 (not re-verified).

```bash
ollama pull laguna-xs-2.1:nvfp4
```

### 3. JetBrains Mellum 2.1 Thinking — NEW, low priority / cheap sidecar test

12B total / 2.5B active MoE (64 experts, 8 active), Apache 2.0, 131K ctx, released 2026-10-08.
Vendor numbers: SWE-bench Verified 47.0, SWE-bench Pro 28.0, LiveCodeBench v6 82.0, Terminal-Bench
2.1 17.4. ~9 GB at 6-bit (third-party MLX figure). GGUFs published for llama.cpp/Ollama/LM Studio,
but the exact Ollama tag is **unconfirmed**. vs. champion: slightly *lower* SWE-bench Verified
(47.0 vs ~50.3), much smaller, likely fast; JetBrains' own table shows Qwen3.5 9B ahead on SWE-bench
Verified (50.0). Worth a quick run only as a fast/small option, not as a champion challenger.

```bash
ollama run hf.co/JetBrains/Mellum-2.1-Thinking-GGUF   # repo name unverified — check the HF org page
```

### 4. Nex-N2.5-mini (lowest priority, carried)

~35B / 3B-active MoE, Apache-2.0, vendor-only numbers, no confirmed Ollama tag.

## Stretch tier

Nothing qualifies this week. (Beam and Muse Spark Open are not stretch — they are 6–20x over budget.)

## Not recommended right now

- **Meta Muse Spark Open (2026-10-15)** — ~816B total / ~42B active MoE; open weights but needs
  hundreds of GB even quantized. No smaller variant announced.
- **Reflection Beam (2026-10-16)** — 501B total / 23B active, Apache 2.0, 1M ctx; NVFP4 is ~280 GB.
- **LFM2.5-24B-A2B (Liquid AI, 2026-10-13)** — 24B / 2.45B active, ~15–16 GB at Q4_K_M, fast
  (vendor: 184 tok/s on M5 Max). Strong vendor tool-calling numbers (ToolSandbox 80.7, BFCLv4 65.0)
  but vendor SWE-bench Verified only 51.0 vs 66.2 for Qwen3.6-35B-A3B; thinking can't be disabled;
  no confirmed Ollama support; HN report of missing prompt caching making it unusable in an agent
  loop; license restricted above $10M revenue (a concern for PortSwigger-scale use). Revisit if
  Ollama support lands and caching is fixed.
- **IBM Granite Switch 4.1 30B (2026-10-14)** — adapter-routing model with a speech encoder; no coding
  benchmarks published, no Ollama build, no official quantization. Granite 4.2 30B (vendor 57.0
  SWE-bench Verified) is the stronger general model but release/Ollama status not verified this week.
- **LightOn ColGrep-Agent (2B, 2026-10-12)** — code-search helper for agents, not a code generator.
  Interesting only as a possible sidecar.
- **Lumma-Fev-27B (FrontiersMind, 2026-10-14)** — 27B Apache 2.0; no coding focus or benchmarks found.
- **Carried from earlier reports:** Qwen 3.8-Flash-Next (experimental Qwen4-arch preview),
  Xing4.0-29B-A4B / Ternary Bonsai 2 27B (need unmerged llama.cpp), Kimi K3, GLM-5.x, MiniMax M3,
  DeepSeek V4, Ling 3.1 Flash, Qwen3.8 Max (over ceiling or hosted-only).

## Suggested next step

Same as last week — the bottleneck is running anything locally:

```bash
ollama pull ornith-1.5:35b
ollama pull laguna-xs-2.1:nvfp4
cd benchmark
python3 run.py --models ornith-1.5:35b,laguna-xs-2.1:nvfp4,qwen3-coder:30b
```

Record sampling params, structured tool-call success, empty completions, thinking defaults. Add
Mellum 2.1 to the run only if you want a small/fast data point.

## What this report cannot tell you

- The 7-task harness is saturated (7/7 for all models); expanding it is the real bottleneck.
- All benchmark numbers are vendor-published; no independent agentic-loop write-ups found for the new models.
- No Ollama tags were verified this week.

## Sources

- [Open weights go frontier-class — DEV Community (week roundup)](https://dev.to/felipe0liveira/open-weights-go-frontier-class-a-501b-base-model-a-816b-meta-moe-and-gemini-4-argon-land-in-one-4b3b)
- [JetBrains Mellum 2.1 — tech-insider](https://tech-insider.org/jetbrains-mellum-2-1-open-coding-model-2026/)
- [Reflection Beam — Reflection blog](https://reflection.ai/blog/introducing-beam)
- [Muse Spark Open — Meta Research](https://research.meta.ai/blog/muse-spark-open)
- [LFM2.5-24B-A2B vs Qwen3.6-35B-A3B — Developers Digest](https://www.developersdigest.tech/blog/lfm2-5-24b-a2b-vs-qwen3-6-35b-a3b-local-agents-2026)
- [Granite Switch 4.1 30B vs Granite 4.2 30B — OrcaRouter](https://www.orcarouter.ai/blog/granite-switch-4-1-30b-vs-granite-4-2-30b)
- [Ornith 1.5 35B A3B — Interfaze](https://interfaze.ai/models/ornith-aiornith-15-35b-a3b)
- Prior reports: `candidates-2026-10-12.md`, `candidates-2026-10-05.md`
