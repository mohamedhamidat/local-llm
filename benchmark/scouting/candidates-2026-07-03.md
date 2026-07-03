# Candidate scouting report — 2026-07-03

Baseline: `qwen3-coder:30b` (~50.3% SWE-bench Verified, ~19 GB, 65.8 tok/s on this
machine) and `gemma4:e4b` (8B, 50 tok/s). See `baseline.md`. Both already saturate the
local 7-task harness, so "beats the champion" below is judged on published/real-world
benchmarks, not this repo's own numbers yet.

## Recommended to test now

### 1. Devstral Small 2 (24B dense) — top pick

- Mistral, dense 24B, Q4_K_M ≈ 14 GB
- **68.0% SWE-bench Verified** — the largest jump over `qwen3-coder:30b`'s 50.3% of
  anything found this week
- Purpose-built for agentic coding scaffolds; native tool-calling
- Official Ollama support: `ollama pull devstral-small-2:24b` (confirm exact tag at
  ollama.com/library/devstral-small-2)
- Footprint (~14 GB) leaves huge headroom in the 48 GB budget — safest of the three to
  actually run
- Risk: dense, not MoE, so expect lower tok/s than `qwen3-coder:30b`'s 65.8 — worth
  checking whether TTFT stays comfortable for interactive use

### 2. GLM-4.7-Flash (30B-A3B MoE) — same-class swap

- Zhipu, MIT license, released Jan 2026, 31B total / 3B active — nearly identical
  footprint to `qwen3-coder:30b` (Q4 ≈ 18-19 GB)
- 59.2% SWE-bench Verified (vendor-published), reported as ~3x the original
  Qwen3-30B-A3B's score
- Built explicitly for consumer-hardware local deployment
- Ollama availability: check `ollama.com/search?q=glm` for the current GLM-4.7-Flash tag
  (community builds exist for the GLM-4.x family; confirm before pulling)
- Risk: vendor-published number only, no independent agentic-loop write-up found yet —
  treat with the same skepticism as any vendor benchmark

## Stretch tier — technically fits, thin margins

### 3. Qwen3-Coder-Next (80B-A3B MoE)

- Alibaba, Feb 2026, 3B active out of 80B total
- **70.6% SWE-bench Verified** — best raw quality found, beats both picks above
- Needs **~46 GB of unified memory** just for Q4 weights on this 48 GB machine — about
  2 GB left for macOS, context, and everything else. Not realistic as a daily driver;
  expect trouble past a couple thousand tokens of context.
- Needs a recent Ollama release candidate (0.15.5+) or llama.cpp directly for the
  MoE/SSM architecture — official Ollama support is still young
  ([ollama/ollama#14049](https://github.com/ollama/ollama/issues/14049))
- If curious: the 3-bit `UD-IQ3_XXS` Unsloth quant reportedly comes close to BF16
  quality on the Aider Polyglot benchmark and would free up real headroom — worth trying
  before the full Q4
- Verdict: watch, don't adopt on this hardware yet

## Not recommended right now

### Gemma 4 26B-A4B (the larger sibling of your installed `gemma4:e4b`)

- Big tau2-bench tool-calling jump on paper (86.4% vs Gemma 3's 6.6%)
- A real agentic-loop test (Codex CLI, M4 Pro, llama.cpp) found messy tool calls, syntax
  errors introduced via shell heredoc quoting, dead code left in place, and five retries
  to get tests passing — worse practical quality than a dense 31B comparison model
  despite generating tokens ~5x faster
- Known bugs specifically on **Ollama + Apple Silicon**: a streaming bug in Ollama 0.20.3
  misroutes tool calls into the reasoning field, and a Flash Attention freeze hangs on
  prompts over ~500 tokens. Your Ollama is 0.30.10 — worth a quick check if this has been
  fixed, but it wasn't as of the report this is sourced from.
- Verdict: skip via Ollama for now; if curious, test through llama.cpp directly, not
  Ollama

### GPT-OSS-20B

- Mid-pack on both general coding (#156 of 314 models) and agentic tool-use (#80 of 123)
  leaderboards
- No signal it beats a coding specialist like `qwen3-coder:30b`
- Verdict: not worth a slot in this week's test queue

## Suggested next step

The local harness already scores both champions 7/7 — it can't separate "good" from
"great" anymore. Before spending download bandwidth on 15-20 GB of new models, consider
adding 2-3 harder tasks (multi-file edit, long-context retrieval, a test-writing task)
per the ideas already listed in `benchmark/tasks/README.md`, so a real quality gap
between Devstral Small 2 / GLM-4.7-Flash / `qwen3-coder:30b` actually shows up in your
own numbers instead of three more 100% scores.

To test the top pick:

```bash
ollama pull devstral-small-2:24b
cd benchmark
python3 run.py --models devstral-small-2:24b,qwen3-coder:30b,gemma4:e4b
```

## Sources

- [Best Ollama Models 2026 — Morph](https://www.morphllm.com/best-ollama-models)
- [Qwen3-Coder-Next — Hugging Face](https://huggingface.co/Qwen/Qwen3-Coder-Next)
- [Qwen3-Coder-Next: How to Run Locally — Unsloth](https://unsloth.ai/docs/models/qwen3-coder-next)
- [Qwen3-Coder-Next local deployment (Local Model Request) — ollama/ollama#14049](https://github.com/ollama/ollama/issues/14049)
- [Gemma 4 Local Agentic Coding Benchmarks — gist](https://gist.github.com/danielvaughan/9c414ce1b49b1940dfc87bb9d7534a55)
- [gemma-4-26B-A4B-it — Hugging Face](https://huggingface.co/google/gemma-4-26B-A4B-it)
- [GPT-OSS 20B Benchmarks 2026 — BenchLM](https://benchlm.ai/models/gpt-oss-20b)
- [GLM-4.7-Flash Review 2026 — TokenMix](https://tokenmix.ai/blog/glm-4-7-flash-review-pricing-benchmark-2026)
- [GLM-4.7-Flash — Hugging Face](https://huggingface.co/zai-org/GLM-4.7-Flash)
- [Devstral 2 — Mistral AI](https://mistral.ai/news/devstral-2-vibe-cli/)
- [Devstral Small 2 Guide](https://www.aimadetools.com/blog/devstral-small-2-guide/)
- [devstral-small-2 — Ollama library](https://ollama.com/library/devstral-small-2)
