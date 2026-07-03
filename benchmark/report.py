"""Render benchmark results as a human-readable markdown report."""

from __future__ import annotations

from collections import defaultdict


def _avg(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else 0.0


def render(results: list[dict], meta: dict) -> str:
    models = sorted({r["model"] for r in results})
    by_model = defaultdict(list)
    for r in results:
        by_model[r["model"]].append(r)

    lines = ["# Benchmark report", ""]
    lines.append(f"- Run: {meta['timestamp']}")
    lines.append(f"- Host: {meta['host']}")
    lines.append(f"- Tasks: {meta['n_tasks']}  |  Models: {', '.join(models)}")
    sysinfo = meta.get("system") or {}
    if sysinfo:
        spec = " | ".join(f"{k}: {sysinfo[k]}" for k in
                          ["chip", "cpu_cores", "memory", "os", "ollama"] if sysinfo.get(k))
        lines.append(f"- System: {spec}")
    lines.append("")

    # Leaderboard
    lines += ["## Leaderboard", "",
              "| Model | Pass | Pass rate | Avg TTFT | Avg tok/s | Avg total |",
              "|---|---|---|---|---|---|"]
    for m in models:
        rs = by_model[m]
        passed = sum(1 for r in rs if r["passed"])
        lines.append(
            f"| `{m}` | {passed}/{len(rs)} | {passed/len(rs)*100:.0f}% | "
            f"{_avg([r['ttft_s'] for r in rs]):.2f}s | "
            f"{_avg([r['tokens_per_s'] for r in rs]):.1f} | "
            f"{_avg([r['total_s'] for r in rs]):.1f}s |"
        )
    lines.append("")

    # Per-category pass rate
    cats = sorted({r["category"] for r in results})
    lines += ["## Pass rate by category", "",
              "| Category | " + " | ".join(f"`{m}`" for m in models) + " |",
              "|---|" + "---|" * len(models)]
    for c in cats:
        row = [f"| {c} "]
        for m in models:
            rs = [r for r in by_model[m] if r["category"] == c]
            passed = sum(1 for r in rs if r["passed"])
            row.append(f"| {passed}/{len(rs)} ")
        lines.append("".join(row) + "|")
    lines.append("")

    # Per-task detail
    lines += ["## Detail", ""]
    task_ids = sorted({r["task_id"] for r in results})
    for tid in task_ids:
        lines.append(f"### {tid}")
        for m in models:
            r = next((x for x in by_model[m] if x["task_id"] == tid), None)
            if not r:
                continue
            mark = "✅" if r["passed"] else "❌"
            lines.append(f"- {mark} `{m}` — {r['tokens_per_s']:.0f} tok/s, "
                         f"{r['total_s']:.1f}s — {r['detail'].splitlines()[0][:120]}")
        lines.append("")

    return "\n".join(lines)
