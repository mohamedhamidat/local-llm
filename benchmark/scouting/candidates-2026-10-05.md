# Candidate scouting report — 2026-10-05

Baseline: `qwen3-coder:30b` (~50.3% SWE-bench Verified, ~18 GB, 69.4 tok/s / 1.63s TTFT on the
2026-08-11 run). Still champion — nothing has been pulled or benchmarked since. See `baseline.md`.

Window covered: **2026-09-28 → 2026-10-05**.

**Quiet week: one genuinely new fit-able model (Nex-N2.5-mini, released 8 Sep but not previously
tracked in this series), nothing else.** The Kilo/OpenRouter new-open-weight catalogue (newest entry
2 Oct) shows only hosted/large releases besides it. The carried queue is unchanged; the top pick is
still **Ornith-1.5-35B-A3B**, now for the fifth-plus week running with zero local runs.

**Research caveats (this run):** several searches (Laguna/Ornith status, Ollama release notes) were
cut off or returned no content, and github.com / huggingface.co / ollama.com pages could not be
fetched directly. So this week I could **not re-verify**: whether an Ollama release newer than
v0.34.4 exists, whether Laguna XS 2.1's Metal fix is confirmed working, whether the Ornith tool-call
template is fixed, or whether llama.cpp PR #29012 (Xing4.0) merged. Treat all of those as
"unchanged from `candidates-2026-09-28.md`", not as "confirmed unchanged".

## Recommended to test now

### 1. Ornith-1.5-35B-A3B — unchanged top pick (no new information found this week)

34.7B total / ~3B active MoE (`qwen3_5_moe`), MIT, 262K context, vendor 79.0 SWE-bench Verified
(vendor-published, no independent reproduction). Independent M4 Max data from last week (37-72
tok/s decode; upper bound for M4 Pro). Mandatory tool-call check still applies (chat-template bug
reported against 1.0; unconfirmed fixed for 1.5).

```bash
ollama --version                    # expect >= 0.34.4
ollama pull ornith-1.5:35b          # 23 GB
# tool-call check: message.tool_calls must be present, not raw "<tool_call>" text in content
cd benchmark
python3 run.py --models ornith-1.5:35b,qwen3-coder:30b
```

### 2. Laguna XS 2.1 `nvfp4` — still the cheap "go find out" test

33B / 3B-active MoE, 20 GB, vendor 70.9% SWE-bench Verified. The Metal empty-output bug likely fixed by
llama.cpp PR #26223 (merged 16 Sep) → shipped in Ollama v0.34.4. Not re-verified this week.

```bash
ollama pull laguna-xs-2.1:nvfp4
ollama run laguna-xs-2.1:nvfp4 "write a python function that reverses a string"
# real output => run through run.py; still empty => park again
```

### 3. Nex-N2.5-mini — NEW to this series (released 2026-09-08), Qwen3.5-MoE lineage

Nex-AGI (Shanghai consortium). **~35.1B total / ~3B active MoE**, 256 routed experts / 8 active,
40 layers, `Qwen3_5MoeForConditionalGeneration` (post-trained from Qwen3.5 variants — same
architecture family as Ornith, so llama.cpp/Ollama architecture support should exist), **Apache-2.0**,
262,144 context, multimodal (image+text in). BF16 repo is ~70 GB, so expect ~20-22 GB at Q4 — fits the
daily-driver band. Vendor-reported (Nex-AGI's own NexAU harness, **no independent run found**):
Terminal-Bench 2.1 73.4, SWE-Bench Pro 43.8, DeepSWE v1.1 36.1, Toolathlon Verified 54.6,
OSWorld-Verified 71.2. No SWE-bench Verified number found, so it isn't directly comparable to the
champion's 50.3 or Ornith's 79.0. Recommended sampling: temp 0.7, top_p 0.95, top_k 40; supports a
`reasoning_effort` control (`none` / `medium` default / `high`) — use `none` or `medium` for
interactive speed. Tool calling uses the `qwen3_coder` parser upstream.

**Caveats:** no confirmed official Ollama tag (I could not verify one) — you'd need a community GGUF
import from Hugging Face (more setup effort, tool-call template unverified under Ollama). The launch is
computer-use-focused rather than coding-focused. Single-digit downloads and no third-party eval as of
the sources I found. Lower priority than #1 and #2; worth a look only if Ornith's template bug proves
unfixable (similar architecture, different post-training).

```bash
ollama search nex-n2.5          # check whether a library tag has appeared first
# otherwise: community GGUF import via Modelfile (verify tool-call template before trusting runs)
```

## Stretch tier

Nothing qualifies this week.

## Not recommended right now

- **Xing4.0-29B-A4B** — still no stock llama.cpp/Ollama support (PR #29012, opened 17 Sep, listed
  unmerged in this week's search; needs a fork). ~18.7 GiB at 4-bit would fit. Watch.
- **Ternary Bonsai 2 27B** — llama.cpp ternary PR #29077 is CPU-only; Ollama can't import (#18521). Watch.
- **Ling 3.1 Flash (inclusionAI, 2 Oct)** — new this week. Only the 3.0 sibling's specs were found
  (~127.5B total / 5.1B active MoE, MIT, ~128 GB at FP8); 3.1 likely similar → far over the ceiling.
  Not verified for 3.1 specifically.
- **GLM 5.3 Prime / FlashX, Qwen3.8 Max Prime, NVIDIA Switchyard, MiMo-V2.6 family (Sep 18-23)** —
  hosted/large; no evidence of a sub-42 GB open-weight build.
- **Carried, unchanged:** Qwen3.8-27B `27b-mlx` (no `:latest`, no `-mtp-` tags), Nemotron 3.5 Lightning
  30B-A3B, North Mini Code 1.0, DeepSeek-V4.1-Flash, GLM-5.3-Flash, Gemma 4 31B, Qwen3.6-35B-A3B and the
  rest of the lists in `candidates-2026-09-28.md` — none had a status change found this week.
- **Over the ceiling (unchanged):** Laguna S 2.1, Kimi K2.6/K3, GLM-5.x, MiniMax M3, DeepSeek V4 family,
  Mistral Small 4, Qwen3.8-Max, Nex-N2.5-Pro/Max, MiMo-V2.6.

## Suggested next step

Same as last week — the binding constraint is that nothing has been benchmarked locally in 12+ weeks:

```bash
ollama pull ornith-1.5:35b
ollama pull laguna-xs-2.1:nvfp4
cd benchmark
python3 run.py --models ornith-1.5:35b,laguna-xs-2.1:nvfp4,qwen3-coder:30b
```

Record: sampling params/context used, whether Ornith's tool calls came back structured, whether Laguna
produced non-empty output, thinking defaults, any empty completions.

## What this report cannot tell you

- The 7-task harness is saturated (7/7 for every model); any candidate scoring 7/7 is "not yet
  distinguished", not equal. Expanding the task set remains the real bottleneck.
- All SWE-bench/Terminal-Bench numbers above are vendor-published; none independently verified.
- Several status checks (Ollama release, Laguna fix, Ornith template, Xing4.0 merge) were not
  re-verifiable this run — see caveats at the top.

## Sources

- [New Open-Weight AI Coding Models — Kilo catalogue tracker (newest entry 2 Oct 2026)](https://kilo.ai/new-open-weight-models)
- [Nex-N2.5 Mini unpacked — OrcaRouter (specs from HF config; benchmarks vendor-reported)](https://www.orcarouter.ai/blog/nex-n2-5-mini-open-weights-release)
- [Nex-N2.5-mini — LLM Reference](https://www.llmreference.com/model/nex-n2.5-mini)
- [Nex AGI releases Nex-N2.5-mini 35B open weights model](https://0dev.duckdns.org/en/posts/nex-agi-releases-nex-n2-5-mini-35b-open-weights-model)
- [Ling-3.0-flash weights under MIT (sibling of Ling 3.1 Flash)](https://0dev.duckdns.org/en/posts/inclusionai-releases-ling-3-0-flash-weights-under-mit-license-on-hugging)
- [Xing4.0 29B A4B — Hugging Face (search snippet: not in stock llama.cpp/Ollama; PR #29012 open)](https://huggingface.co/21g/Xing4.0-29B-A4B)
- [run xing4 29b a4b locally — MindStudio](https://www.mindstudio.ai/blog/run-xing4-29b-a4b-locally)
- [Best Ollama Models 2026 — Morph (September 2026)](https://www.morphllm.com/best-ollama-models)
- Prior report: `candidates-2026-09-28.md` (Ollama v0.34.4, llama.cpp PR #26223, chengyixu/ornith-256k, etc.)
