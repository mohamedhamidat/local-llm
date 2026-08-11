# Candidate scouting report — 2026-07-13

Baseline: `qwen3-coder:30b` (~50.3% SWE-bench Verified, ~18-19 GB, 67.0 tok/s / 1.40s TTFT on
this machine). Still champion — Devstral Small 2 and GLM-4.7-Flash lost on speed
(2026-07-03), and Nemotron-Cascade-2-30B-A3B (recommended 2026-07-06) hasn't been pulled
and benchmarked yet, so it remains an open, untested recommendation rather than a new
finding. See `baseline.md`.

## Headline: a same-footprint Qwen refresh beats the champion on paper, and it's an MoE

Alibaba shipped the Qwen3.6 family in April 2026 (Apache 2.0) — a month before the last two
scouting runs, so this is the same kind of "gap in prior scouting" catch as last week's
Nemotron find, not a brand-new release. Two variants matter here: a dense 27B and a
35B-A3B MoE. Both clear the champion's SWE-bench score by a wide margin; the MoE variant
also matches the champion's architecture class (small active-parameter count), so it
shouldn't carry the dense-model speed penalty that sank Devstral Small 2 in the 2026-07-03
round.

## Recommended to test now

### 1. Qwen3.6-35B-A3B (Alibaba) — top pick, same architecture class as the champion

- 35B total / 3B active MoE, Apache 2.0, released 2026-04-16
- **73.4% SWE-bench Verified**, 51.5 Terminal-Bench 2.0 — both well above `qwen3-coder:30b`'s
  50.3%
- MCP tool-use benchmark: 37.0% vs Gemma 4's 18.1% — an independent review (DEV Community,
  not just the Alibaba blog post), suggests real training investment in tool-use rather
  than a benchmaxed single number
- Q4_K_M ≈ 21 GB (multiple independent hardware guides agree on ~21-22 GB) — near-identical
  footprint to the champion, comfortably inside the 32-38 GB daily-driver budget
- Official Ollama support confirmed at launch: `ollama pull qwen3.6:35b-a3b`
- Real-world Apple Silicon report: on an M1 Max 64GB, the MoE variant ran 3.7x faster than
  the dense 27B (see Sources) — directionally the architecture is working as intended on
  this hardware family, though no M4 Pro-specific number was found yet
- Caveat found in the wild: IQ3 quantization reportedly breaks function-call JSON on this
  model — stick to Q4_K_M/IQ4 or better (which is the plan here anyway) to avoid the
  tool-calling risk
- Risk: no Apple-Silicon-specific agentic-loop write-up (Codex CLI / Claude Code / Cline)
  found yet, same caveat as last week's Nemotron pick — the harness run will be the first
  real signal on this exact machine

### 2. Qwen3.6-27B (Alibaba) — highest raw quality, but expect a dense-model speed hit

- Dense 27B, Apache 2.0, released 2026-04-22
- **77.2% SWE-bench Verified** — the best number found this week, beating even the MoE
  sibling above, and beating Alibaba's own much larger Qwen3.5 (397B MoE) on agentic coding
- Q4_K_M ≈ 16.8 GB — smaller download than the MoE variant, plenty of headroom
- Official Ollama support: `ollama pull qwen3.6:27b`
- Risk (the important one): published Apple Silicon numbers cluster around 16-22 tok/s on
  M4 Max for this dense 27B — likely similar or slightly worse on this machine's M4 Pro.
  That's in the same range that sank Devstral Small 2 (15.4 tok/s) against the champion's
  67 tok/s. Worth running through the harness for the correctness number, but don't expect
  it to win on speed.

## Stretch tier

### Meta CWM (Code World Model, 32B dense) — interesting, but not ready-to-test today

- 32.6B dense, released as a research model (world-model-based code generation), pass@1
  65.8% SWE-bench Verified *with test-time scaling* (the single-pass number is likely
  lower — not found), 68.6% LiveCodeBench
- Q4_0 GGUF ≈ 18.5 GB — genuinely fits the daily-driver budget, and Q4_0 specifically is
  one of the few GGUF quant types Ollama's Apple Silicon (MLX) backend reads natively
  without silently upcasting to FP16, which is a good compatibility sign
- No official Ollama library page found — only community GGUF quantizers (`abhijithmallya`,
  `PsiPi` on Hugging Face). Per this repo's Ollama-availability bar, that's extra setup
  effort, not "ready to test today"
- No agentic tool-calling write-up found — CWM was built for code-generation research, not
  explicitly for agent scaffolds, so tool-call reliability (this repo's #2 priority) is
  unverified
- Verdict: watch for an official Ollama build before spending time on it; the Qwen3.6 pair
  above already clears its benchmark numbers with less setup risk

### Qwen3-Coder-Next (80B-A3B) and Nemotron-Cascade-2-30B-A3B — unchanged, no new information

- `Qwen3-Coder-Next` is still stretch tier on memory (~46-52 GB estimates for Q4_K_M,
  depending on source) with no change this week — see `candidates-2026-07-06.md` for full
  detail.
- `Nemotron-Cascade-2-30B-A3B` (last week's top pick) hasn't been pulled/benchmarked yet.
  Nothing new to report on it — it's still a live, untested recommendation, not superseded
  by this week's Qwen3.6 findings. Worth deciding which of Nemotron-Cascade-2 or
  Qwen3.6-35B-A3B to test first rather than running both blind.

## Not recommended right now

### DeepSeek V4-Flash and V4-Pro — too large for any tier

- V4-Flash: 284B total / 13B active MoE. Even though only 13B is active per token, all
  284B must reside in memory for a MoE — Q4 weights alone land around 150+ GB. V4-Pro
  (1.6T total / ~49B active) is even further out of reach. Neither fits this machine at any
  quantization that would still be usable.

### Mistral Small 4 — too large, and Ollama support unclear

- 119B total / 6B active MoE (128 experts, 4 active), released March 2026. Even Q4
  quantization would land well past the 42 GB stretch-tier cutoff for a model this size.
  Also, at launch, llama.cpp/Ollama compatibility for the new MoE architecture was reported
  as "not yet finalized" — no confirmation found that this has since landed. Skip.

### Grok 4.5 (xAI) — not open-weight

- Released 2026-07-08, API-only. No weights, no GGUF, not eligible for this repo's
  local-only use case regardless of benchmark scores. Checked and ruled out so it doesn't
  need re-checking next week.

### GLM-5.2, MiniMax M3, Kimi K2.7 Code — unchanged from last week

- All three remain frontier-scale cloud models (744B, 428B, and 1T total params
  respectively) with no smaller variant announced. See `candidates-2026-07-06.md` for the
  full writeup — nothing new to add this week.

## Suggested next step

Two same-footprint-class candidates are now queued against the champion (Qwen3.6-35B-A3B)
plus one carried over from last week (Nemotron-Cascade-2-30B-A3B). Rather than pulling all
three blind, test the MoE Qwen3.6 first since it has the most independent verification
(tool-use benchmark, real Apple Silicon speed comparison) of the three:

```bash
ollama pull qwen3.6:35b-a3b
cd benchmark
python3 run.py --models qwen3.6:35b-a3b,qwen3-coder:30b
```

If it wins or ties on speed while beating 7/7 on a harder task set (see
`benchmark/tasks/README.md` — the current suite is still saturated per `baseline.md`), it's
a strong champion candidate. Nemotron-Cascade-2 and Qwen3.6-27B (dense) remain worth a
follow-up run regardless of this result — the dense 27B in particular tests whether its
+3.8 point SWE-bench edge over the MoE is worth the expected speed penalty.

## Sources

- [Qwen3.6-27B — Hugging Face](https://huggingface.co/Qwen/Qwen3.6-27B)
- [Qwen3.6-35B-A3B — Hugging Face](https://huggingface.co/Qwen/Qwen3.6-35B-A3B)
- [Qwen3.6-27B — Qwen blog](https://qwen.ai/blog?id=qwen3.6-27b)
- [Qwen3.6-35B-A3B — Qwen blog](https://qwen.ai/blog?id=qwen3.6-35b-a3b)
- [qwen3.6 — Ollama library](https://ollama.com/library/qwen3.6)
- [qwen3.6:35b-a3b — Ollama library](https://ollama.com/library/qwen3.6:35b-a3b)
- [qwen3.6:27b — Ollama library](https://ollama.com/library/qwen3.6:27b)
- [Qwen3.6-35B-A3B Complete Review — DEV Community](https://dev.to/czmilo/qwen36-35b-a3b-complete-review-alibabas-open-source-coding-model-that-beats-frontier-giants-4382)
- [Qwen3.6-35B-A3B: 73.4% SWE-Bench, Runs Locally — BuildFastWithAI](https://www.buildfastwithai.com/blogs/qwen3-6-35b-a3b-review)
- [Qwen 3.6 on a Mac, Measured — Miya-Gadget](https://miyagadget.page/en/blog/2026/06/03/qwen36-mlx-local-benchmark-en/)
- [Qwen3.6-27B VRAM & Hardware Requirements — Will It Run AI](https://willitrunai.com/blog/qwen-3-6-27b-vram-requirements)
- [Qwen 3.6 on Mac: The 17GB Coder Scoring 77.2 — ModelFit](https://modelfit.io/blog/qwen-36-on-mac/)
- [Qwen3.6-27B Mac benchmark — Silicon Score](https://siliconscore.com/models/qwen3-6-27b/)
- [facebook/cwm — Hugging Face](https://huggingface.co/facebook/cwm)
- [CWM: An Open-Weights LLM for Research on Code Generation with World Models — arXiv](https://arxiv.org/html/2510.02387v1)
- [Meta FAIR Released Code World Model (CWM) — MarkTechPost](https://www.marktechpost.com/2025/09/25/meta-fair-released-code-world-model-cwm-a-32-billion-parameter-open-weights-llm-to-advance-research-on-code-generation-with-world-models/)
- [abhijithmallya/cwm-Q4_0-GGUF — Hugging Face](https://huggingface.co/abhijithmallya/cwm-Q4_0-GGUF)
- [Ollama is now powered by MLX on Apple Silicon in preview — Ollama Blog](https://ollama.com/blog/mlx)
- [DeepSeek V4 Flash: 284B MoE, 1M Context — Morph](https://www.morphllm.com/deepseek-v4-flash)
- [DeepSeek V4 VRAM Requirements — KnightLi](https://knightli.com/en/2026/05/01/deepseek-v4-local-vram-quantization-table/)
- [What Is Mistral Small 4? — MindStudio](https://www.mindstudio.ai/blog/what-is-mistral-small-4)
- [Introducing Mistral Small 4 — Mistral AI](https://mistral.ai/news/mistral-small-4/)
- [Introducing Grok 4.5 — x.ai](https://x.ai/news/grok-4-5)
- [SpaceXAI Releases Grok 4.5 — MarkTechPost](https://www.marktechpost.com/2026/07/08/spacexai-releases-grok-4-5/)
