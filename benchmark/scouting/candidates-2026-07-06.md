# Candidate scouting report — 2026-07-06

Baseline: `qwen3-coder:30b` (~50.3% SWE-bench Verified, ~18-19 GB, 67.0 tok/s / 1.40s TTFT on
this machine). See `baseline.md`. Devstral Small 2 and GLM-4.7-Flash were pulled and
benchmarked on 2026-07-03 and did not displace it (tied 7/7 on the local harness, lost on
speed).

## Headline: no genuinely new release since 2026-07-03 fits this machine

Only three days have passed since the last report, which isn't long on a normal model
release cadence, but the big-ticket open-weight releases this cycle (GLM-5.2, MiniMax M3,
Kimi K2.7 Code — all technically released in the weeks *before* 2026-07-03 but not covered
in last week's report) are frontier, cloud-scale models, not this-machine candidates. None
of them clear even the stretch-tier bar. See "Not recommended" below for why.

The one candidate worth surfacing this week wasn't missed because it's new — it's because
last week's scouting run didn't check NVIDIA's org page. It has been out since March 2026
but sits in the exact same footprint class as the champion and outscores it on SWE-bench,
so it earns a slot now.

## Recommended to test now

### 1. Nemotron-Cascade-2-30B-A3B (NVIDIA) — same-class swap, worth a real run

- NVIDIA, 30B total / 3B active MoE, built on Nemotron-Nano-V3, released 2026-03-19 (not a
  new release — a gap in prior scouting, not a new-this-week candidate)
- **69.2% SWE-bench Verified (OpenHands, agentic)** — well above `qwen3-coder:30b`'s 50.3%
  and roughly on par with Devstral Small 2's 68.0%, but in an MoE (3B active) rather than
  dense architecture, so it shouldn't carry Devstral's tok/s penalty
- Also gold-medal on IMO 2025, IOI 2025, and ICPC World Finals, and leads
  Qwen3.5-35B-A3B on LiveCodeBench v6 (87.2 vs 74.6) — independently-reported numbers, not
  just an NVIDIA blog post (see VentureBeat and the arXiv paper in Sources)
- Official Ollama library support confirmed directly:
  `ollama run nemotron-cascade-2` (or `ollama pull nemotron-cascade-2:30b`) — 24 GB
  download, 256K context, 130K downloads, updated ~3 months ago. Ready to test today, no
  community GGUF needed
- Supports thinking and instruct modes, native tool-calling (ChatML-style tool_response
  blocks) — matches the harness's tool-use task
- Footprint (~24 GB) is close to `qwen3-coder:30b`'s ~18-19 GB but still comfortably inside
  the 32-38 GB daily-driver budget
- Risk: no independent Apple Silicon / Ollama-specific write-up found yet (no known bugs,
  but also no confirmation of clean behavior on this hardware specifically) — the harness
  run will be the first real signal either way
- Risk: SWE-bench number is scaffold-dependent (OpenHands), and this repo's harness is
  currently saturated at 7/7 for every installed model — expect another tie unless the
  task set gets harder (see `baseline.md` → "Caveat: the local harness is saturated")

## Stretch tier

No changes since last week. `Qwen3-Coder-Next` (80B-A3B) is still the best raw-quality
number on paper (70.6% SWE-bench Verified) but still doesn't fit comfortably: one source
this week put Q4_K_M at ~52 GB (up from the ~46 GB figure cited last week — treat either
as an estimate, not a hard number, until actually pulled), which leaves negative-to-thin
headroom on a 48 GB machine. Official Ollama support is reportedly available behind a
recent release/pre-release, but exact version requirements are inconsistent across
sources. Verdict unchanged: watch, don't adopt.

## Not recommended right now

### GLM-5.2 (Z.ai) — too large for any tier

- 744B total / 40B active MoE, released 2026-06-13. Currently the top-ranked open-weight
  model on Artificial Analysis, SWE-bench Pro (62.1), and LiveBench — genuinely
  best-in-class, just not for this machine. Even Q4 weights alone would need ~370+ GB.
  No Air/Flash-sized variant exists yet (community is asking for one on the HF discussion
  page). Revisit if Z.ai ships a GLM-5.2-Air.

### MiniMax M3 — too large for any tier

- 428B total / 22B active MoE, released 2026-06-01, 1M context, native multimodal. 59% SWE-
  bench Pro. Q4 weights alone are well past 200 GB. Not viable on 48 GB even at aggressive
  quantization.

### Kimi K2.7 Code (Moonshot) — too large for any tier

- 1T total / 32B active MoE, released 2026-06-12, +21.8% over K2.6 on Kimi Code Bench v2.
  Moonshot's coding-specialist release this cycle, but at 1T total parameters it's built
  for cloud/multi-GPU serving, not a 48 GB unified-memory Mac. Not stretch-tier — not
  fit-able at all.

### Qwen3.5-Coder (community port) — hold off

- Unofficial community re-tag of Qwen 3.5's 35B-A3B MoE tuned for coding
  (`mdq100/qwen3.5-coder` on Ollama, not an official Qwen org build) — extra setup risk per
  the scouting criteria's Ollama-availability bar
- Open GitHub issue against Ollama (ollama/ollama#14493) reports tool-calling completely
  non-functional and repetition penalties silently ignored on Qwen 3.5 27B as of this
  writing — a direct hit against this repo's #2 priority (tool-calling reliability).
  Worth revisiting once that's fixed or an official Qwen3.5-Coder Ollama build lands.

## Suggested next step

```bash
ollama pull nemotron-cascade-2:30b
cd benchmark
python3 run.py --models nemotron-cascade-2:30b,qwen3-coder:30b
```

If it matches or beats `qwen3-coder:30b` on speed while passing the same 7/7, it's a
serious contender for champion — its SWE-bench and LiveCodeBench numbers already clear
Devstral Small 2's bar without Devstral's dense-model speed penalty. As with last week,
a real quality gap won't show up until the task suite gets harder (see
`benchmark/tasks/README.md`).

## Sources

- [nemotron-cascade-2 — Ollama library](https://ollama.com/library/nemotron-cascade-2)
- [nvidia/Nemotron-Cascade-2-30B-A3B — Hugging Face](https://huggingface.co/nvidia/Nemotron-Cascade-2-30B-A3B)
- [Nemotron-Cascade 2: Post-Training LLMs with Cascade RL and Multi-Domain On-Policy Distillation — arXiv](https://arxiv.org/html/2603.19220v2)
- [NVIDIA's Nemotron-Cascade 2 wins math and coding gold medals — VentureBeat](https://venturebeat.com/orchestration/nvidias-nemotron-cascade-2-wins-math-and-coding-gold-medals-with-3b-active)
- [NVIDIA Releases Nemotron-Cascade 2 — MarkTechPost](https://www.marktechpost.com/2026/03/20/nvidia-releases-nemotron-cascade-2-an-open-30b-moe-with-3b-active-parameters-delivering-better-reasoning-and-strong-agentic-capabilities/)
- [zai-org/GLM-5.2 — Hugging Face](https://huggingface.co/zai-org/GLM-5.2)
- [GLM-5.2 is the new leading open weights model — Artificial Analysis](https://artificialanalysis.ai/articles/glm-5-2-is-the-new-leading-open-weights-model-on-the-artificial-analysis-intelligence-index)
- [We need some Air or at least some Flash — zai-org/GLM-5.2 discussion](https://huggingface.co/zai-org/GLM-5.2/discussions/3)
- [MiniMax-M3 — MiniMax](https://www.minimax.io/blog/minimax-m3)
- [MiniMax M3 Local AI Hardware Guide 2026 — RunAIHome](https://www.runaihome.com/blog/minimax-m3-local-ai-vram-hardware-guide-2026/)
- [Moonshot AI Releases Kimi K2.7-Code — MarkTechPost](https://www.marktechpost.com/2026/06/12/moonshot-ai-releases-kimi-k2-7-code-a-coding-model-reporting-21-8-on-kimi-code-bench-v2-over-k2-6/)
- [Kimi K2.7 Code — Unsloth Documentation](https://unsloth.ai/docs/models/kimi-k2.7-code)
- [Qwen 3.5: The Complete Guide — techie007](https://techie007.substack.com/p/qwen-35-the-complete-guide-benchmarks)
- [mdq100/qwen3.5-coder — Ollama](https://ollama.com/mdq100/qwen3.5-coder)
- [Qwen 3.5 27B: Tool calling completely non-functional — ollama/ollama#14493](https://github.com/ollama/ollama/issues/14493)
- [Qwen3-Coder-Next Local Deployment Guide — SitePoint](https://www.sitepoint.com/qwen3codernext-local-deployment-a-complete-developer-guide-2026/)
- [Qwen3-Coder-Next (Local Model Request) — ollama/ollama#14049](https://github.com/ollama/ollama/issues/14049)
