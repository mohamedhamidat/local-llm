# Model scouting process

Goal: find open-weight local models that could beat the current champions (see
[`baseline.md`](./baseline.md)) for the coding-agent use case on this machine, and keep
that search running weekly with no manual effort.

## Hardware ceiling

- 48 GB unified memory total — macOS, Ollama, model weights, and KV cache all share this
  one pool.
- Practical ceiling for a **daily-driver** model: ~32-38 GB of weights, leaving 10-16 GB
  for the OS, context/KV cache, and other apps.
- Anything needing >42 GB of weights (e.g. an 80B-class MoE at Q4) is **stretch tier** —
  it fits on paper but leaves almost no headroom. Flag it, don't auto-adopt it.

## What "coding-agent fit" means here

In priority order (per repo owner's preference):

1. **Correctness** on real coding tasks — SWE-bench Verified, Aider polyglot, and this
   repo's own harness.
2. **Tool-calling reliability** — clean, parseable tool calls under an actual agent
   scaffold (Codex CLI, Claude Code, Cline), not just an isolated single-turn test.
3. **Speed on this hardware** (tok/s, TTFT) — the tiebreaker once correctness and
   tool-use are comparable.

Single-turn published benchmarks (tau2-bench, HumanEval) are a first filter, not the
final word. Real agentic-loop write-ups matter more, since MoE speed doesn't help if the
model needs three times the retries to get a task right.

## Sources checked each run

- Hugging Face trending models + org pages (Qwen, Mistral, Zhipu/GLM, Google/Gemma,
  DeepSeek, Moonshot/Kimi)
- Ollama library (ollama.com/library) — a model only counts as "ready to test today" if
  it has an official or well-maintained community Ollama build; anything needing raw
  llama.cpp/Unsloth GGUFs is flagged as more setup effort
- Coding leaderboards — Aider polyglot leaderboard, SWE-bench Verified/Pro,
  LiveCodeBench
- Real-world write-ups (blog posts, gists, r/LocalLLaMA) for agentic-loop quality —
  these catch bugs, retries, and messy tool calls that leaderboard numbers hide

## Weekly process

1. Read `benchmark/scouting/baseline.md` and the most recent file in
   `benchmark/results/` to know the current champions and their stats.
2. Search the sources above for models released or updated since the last run.
3. Filter to models that plausibly fit under the memory ceiling above.
4. For each surviving candidate, collect: parameter count (total + active if MoE),
   quantized memory footprint, published coding/agentic benchmark scores, Ollama
   availability, and any known bugs/caveats on Apple Silicon or Ollama specifically.
5. Compare against the current champions.
6. Write `benchmark/scouting/candidates-<date>.md` with a ranked shortlist: model name,
   why it might beat the champion, memory footprint, exact `ollama pull` command, and a
   one-line risk/caveat.
7. Do **not** edit `baseline.md` automatically — only update it after the repo owner has
   actually run the new model through `benchmark/run.py` and decided to adopt it.

## After a candidate report lands

Pull the top candidate and run it through the existing harness for a real,
apples-to-apples number on this machine:

```bash
ollama pull <model>
cd benchmark
python3 run.py --models <model>,qwen3-coder:30b,gemma4:e4b
```

If it wins on this repo's own tasks (not just published benchmarks), update
`benchmark/scouting/baseline.md` so it becomes the new champion for future runs.
