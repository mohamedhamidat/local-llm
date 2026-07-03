#!/usr/bin/env python3
"""Local LLM coding benchmark — CLI entrypoint.

Runs the task dataset against one or more Ollama models and writes a JSON result
file plus a markdown report to results/.

Examples:
    python3 run.py                                    # all installed models, all tasks
    python3 run.py --models qwen3-coder:30b
    python3 run.py --models qwen3-coder:30b,gemma4:e4b --category coding
    python3 run.py --tasks tasks --repeat 3           # pass@1 averaged over repeats
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
from pathlib import Path

import html_report
import ollama_client
import report
import runner
import sysinfo

HERE = Path(__file__).parent


def main() -> int:
    ap = argparse.ArgumentParser(description="Local LLM coding benchmark")
    ap.add_argument("--models", help="comma-separated model names (default: all installed)")
    ap.add_argument("--tasks", default=str(HERE / "tasks"), help="tasks directory")
    ap.add_argument("--category", help="only run tasks in this category")
    ap.add_argument("--host", default=ollama_client.DEFAULT_HOST)
    ap.add_argument("--repeat", type=int, default=1, help="runs per task (results de-duped per attempt)")
    ap.add_argument("--out", default=str(HERE / "results"))
    args = ap.parse_args()

    installed = ollama_client.list_models(args.host)
    if not installed:
        print(f"✗ No Ollama server reachable at {args.host}. Is `ollama serve` running?")
        return 1

    models = args.models.split(",") if args.models else installed
    unknown = [m for m in models if m not in installed]
    if unknown:
        print(f"✗ Not installed: {unknown}\n  Installed: {installed}")
        return 1

    tasks = runner.load_tasks(Path(args.tasks))
    if args.category:
        tasks = [t for t in tasks if t.get("category") == args.category]
    if not tasks:
        print("✗ No tasks matched.")
        return 1

    print(f"Running {len(tasks)} task(s) × {len(models)} model(s) × {args.repeat} repeat(s)\n")
    results = []
    for model in models:
        for task in tasks:
            for attempt in range(args.repeat):
                r = runner.run_task(task, model, args.host)
                mark = "✅" if r.passed else "❌"
                suffix = f" (attempt {attempt+1})" if args.repeat > 1 else ""
                print(f"  {mark} {model:<20} {task['id']:<24} "
                      f"{r.tokens_per_s:5.0f} tok/s  {r.total_s:5.1f}s{suffix}")
                results.append(runner.to_dict(r))

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    specs = sysinfo.collect(args.host)
    meta = {"timestamp": stamp, "host": args.host, "n_tasks": len(tasks), "system": specs}

    (out_dir / f"run-{stamp}.json").write_text(
        json.dumps({"meta": meta, "results": results}, indent=2))
    md = report.render(results, meta)
    (out_dir / f"report-{stamp}.md").write_text(md)
    html_path = out_dir / f"report-{stamp}.html"
    html_path.write_text(html_report.render(results, meta, specs))

    print("\n" + md.split("## Detail")[0])
    print(f"HTML report: {html_path}")
    print(f"  open {html_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
