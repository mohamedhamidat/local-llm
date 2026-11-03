# Candidate scouting report — 2026-10-12

Baseline: `qwen3-coder:30b` (~50.3% SWE-bench Verified, ~18 GB, 69.4 tok/s / 1.63s TTFT on the
2026-08-11 run). Still champion — nothing has been pulled or benchmarked since. See `baseline.md`.

Window covered: **2026-10-05 → 2026-10-12**.

**Quiet week: nothing genuinely new that fits the 48 GB ceiling.** Searches for new open-weight
coding models, new Qwen coder releases, and the Kilo new-open-weight tracker surfaced no release
dated after 5 Oct. The carried queue in `candidates-2026-10-05.md` is unchanged.

**Research caveats:** search indexing lags (the Kilo tracker snapshot returned only goes to early
Aug), and huggingface.co / ollama.com / github.com could not be fetched directly. Absence of
news here is weak evidence, not proof. Not re-verified: Ollama version newer than v0.34.4, Laguna
Metal fix, llama.cpp PR #29012 (Xing4.0), Nex-N2.5-mini Ollama tag.

## Recommended to test now

Unchanged from last week — still zero local runs in 13+ weeks.

### 1. Ornith-1.5-35B-A3B (top pick)

34.7B total / ~3B active MoE, MIT, 262K ctx, vendor 79.0 SWE-bench Verified (vendor-published, not
independently reproduced). New this week: model card recommends temp 0.6 / top_p 0.95 / top_k 20;
its serving recipes rely on a tool-call parser (vLLM `qwen3_xml`, SGLang `qwen3_coder`) and I found
**no Ollama-specific tool-calling test**, so the structured-`tool_calls` check remains mandatory.
An HF GGUF route is documented (`ollama run hf.co/ornith-ai/Ornith-1.5-35B-A3B-GGUF`); the
previously noted library tag may be easier if it exists.

```bash
ollama pull ornith-1.5:35b          # ~23 GB; fallback: hf.co/ornith-ai/Ornith-1.5-35B-A3B-GGUF
# tool-call check: message.tool_calls present, not raw "<tool_call>" text in content
cd benchmark
python3 run.py --models ornith-1.5:35b,qwen3-coder:30b
```

### 2. Laguna XS 2.1 `nvfp4`

33B / 3B-active MoE, 20 GB, vendor 70.9% SWE-bench Verified. Metal empty-output bug believed fixed
in Ollama v0.34.4 (not re-verified).

```bash
ollama pull laguna-xs-2.1:nvfp4
ollama run laguna-xs-2.1:nvfp4 "write a python function that reverses a string"
```

### 3. Nex-N2.5-mini (lower priority)

~35B / 3B-active MoE, Apache-2.0, vendor-only numbers, no confirmed Ollama tag (community GGUF
needed). See `candidates-2026-10-05.md`.

## Stretch tier

Nothing qualifies this week.

## Not recommended right now

- **Qwen 3.8-Flash-Next (28 Aug)** — described as an experimental preview of the Qwen4 architecture;
  not seen with a stable Ollama build. Watch for Qwen4 / a Qwen4 Coder (none announced; third-party
  blogs say no release date).
- **Xing4.0-29B-A4B, Ternary Bonsai 2 27B** — still need unmerged llama.cpp support. Watch.
- **Kimi K3, GLM-5.x, MiniMax M3, DeepSeek V4 family, Ling 3.1 Flash, Qwen3.8 Max** — far over the
  ceiling or hosted-only.
- **Carried, unchanged:** the remaining lists in `candidates-2026-09-28.md`.

## Suggested next step

```bash
ollama pull ornith-1.5:35b
ollama pull laguna-xs-2.1:nvfp4
cd benchmark
python3 run.py --models ornith-1.5:35b,laguna-xs-2.1:nvfp4,qwen3-coder:30b
```

Record sampling params, structured tool-call success, empty completions, thinking defaults.

## What this report cannot tell you

- The 7-task harness is saturated (7/7 for all); expanding it is the real bottleneck.
- All benchmark numbers are vendor-published.

## Sources

- [Ornith 1.5 35B-A3B — Interfaze (Ollama command, sampling)](https://interfaze.ai/models/ornith-aiornith-15-35b-a3b)
- [Ornith 1.5 35B — Hugging Face model card](https://huggingface.co/ornith-ai/Ornith-1.5-35B)
- [BenchLM — Ornith 1.5 35B A3B](https://www.benchlm.ai/models/ornith-1-5-35b-a3b)
- [Kilo new open-weight models tracker (stale snapshot)](https://kilo.ai/new-open-weight-models)
- [Qwen 4 release date — Yotta Labs](https://www.yottalabs.ai/post/qwen-4-release-date-what-is-known-how-to-prepare-2026.md)
- Prior report: `candidates-2026-10-05.md`
