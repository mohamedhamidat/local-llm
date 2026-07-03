"""Render benchmark results as a single self-contained HTML file.

No external assets or JS libraries — inline CSS only, so the file opens the same
anywhere and can be committed or shared as-is.
"""

from __future__ import annotations

import html
from collections import defaultdict


def _avg(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else 0.0


def _esc(s) -> str:
    return html.escape(str(s))


def render(results: list[dict], meta: dict, sysinfo: dict) -> str:
    models = sorted({r["model"] for r in results})
    by_model: dict[str, list] = defaultdict(list)
    for r in results:
        by_model[r["model"]].append(r)
    cats = sorted({r["category"] for r in results})
    task_ids = sorted({r["task_id"] for r in results})

    # ---- system spec cards ----
    spec_order = ["chip", "cpu_cores", "memory", "os", "ollama", "python", "arch"]
    spec_labels = {"chip": "Chip", "cpu_cores": "CPU cores", "memory": "Memory",
                   "os": "OS", "ollama": "Ollama", "python": "Python", "arch": "Arch"}
    spec_cards = "".join(
        f'<div class="spec"><div class="spec-k">{_esc(spec_labels.get(k, k))}</div>'
        f'<div class="spec-v">{_esc(sysinfo.get(k, "—"))}</div></div>'
        for k in spec_order if sysinfo.get(k)
    )

    # ---- leaderboard rows (best pass rate first, then fastest) ----
    board = []
    for m in models:
        rs = by_model[m]
        passed = sum(1 for r in rs if r["passed"])
        board.append({
            "model": m, "passed": passed, "total": len(rs),
            "rate": passed / len(rs) if rs else 0,
            "ttft": _avg([r["ttft_s"] for r in rs]),
            "tps": _avg([r["tokens_per_s"] for r in rs]),
            "total_s": _avg([r["total_s"] for r in rs]),
        })
    board.sort(key=lambda b: (-b["rate"], b["total_s"]))

    board_rows = ""
    for i, b in enumerate(board):
        medal = ["🥇", "🥈", "🥉"][i] if i < 3 else ""
        pct = b["rate"] * 100
        bar_class = "good" if pct >= 80 else "mid" if pct >= 50 else "bad"
        board_rows += (
            f'<tr><td class="rank">{medal}</td>'
            f'<td class="mono">{_esc(b["model"])}</td>'
            f'<td>{b["passed"]}/{b["total"]}</td>'
            f'<td><div class="bar"><div class="bar-fill {bar_class}" style="width:{pct:.0f}%">'
            f'</div><span class="bar-label">{pct:.0f}%</span></div></td>'
            f'<td class="num">{b["ttft"]:.2f}s</td>'
            f'<td class="num">{b["tps"]:.1f}</td>'
            f'<td class="num">{b["total_s"]:.1f}s</td></tr>'
        )

    # ---- category matrix ----
    cat_head = "".join(f'<th class="mono">{_esc(m)}</th>' for m in models)
    cat_rows = ""
    for c in cats:
        cells = ""
        for m in models:
            rs = [r for r in by_model[m] if r["category"] == c]
            passed = sum(1 for r in rs if r["passed"])
            cls = "cell-pass" if passed == len(rs) else "cell-part" if passed else "cell-fail"
            cells += f'<td class="{cls}">{passed}/{len(rs)}</td>'
        cat_rows += f'<tr><td class="cat">{_esc(c)}</td>{cells}</tr>'

    # ---- per-task detail ----
    detail = ""
    for tid in task_ids:
        rows = ""
        for m in models:
            r = next((x for x in by_model[m] if x["task_id"] == tid), None)
            if not r:
                continue
            badge = '<span class="pill pass">PASS</span>' if r["passed"] else '<span class="pill fail">FAIL</span>'
            first = (r["detail"].splitlines() or [""])[0]
            rows += (
                f'<tr><td>{badge}</td><td class="mono">{_esc(m)}</td>'
                f'<td class="num">{r["tokens_per_s"]:.0f} tok/s</td>'
                f'<td class="num">{r["total_s"]:.1f}s</td>'
                f'<td class="detail-txt">{_esc(first[:160])}</td></tr>'
            )
        cat = next((r["category"] for r in results if r["task_id"] == tid), "")
        detail += (
            f'<div class="task"><h3>{_esc(tid)} '
            f'<span class="tag">{_esc(cat)}</span></h3>'
            f'<table class="detail"><thead><tr><th>Result</th><th>Model</th>'
            f'<th>Throughput</th><th>Time</th><th>Notes</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>'
        )

    return _TEMPLATE.format(
        timestamp=_esc(meta["timestamp"]),
        host=_esc(meta["host"]),
        n_tasks=meta["n_tasks"],
        n_models=len(models),
        spec_cards=spec_cards,
        board_rows=board_rows,
        cat_head=cat_head,
        cat_rows=cat_rows,
        detail=detail,
    )


_TEMPLATE = """<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Local LLM Benchmark — {timestamp}</title>
<style>
  :root {{
    --bg:#0d1117; --panel:#161b22; --border:#30363d; --fg:#e6edf3;
    --muted:#8b949e; --accent:#58a6ff; --good:#3fb950; --mid:#d29922; --bad:#f85149;
    --mono:'SF Mono',ui-monospace,'JetBrains Mono',Menlo,Consolas,monospace;
  }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:var(--bg); color:var(--fg);
    font:15px/1.55 -apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif; }}
  .wrap {{ max-width:1000px; margin:0 auto; padding:40px 24px 80px; }}
  h1 {{ font-size:26px; margin:0 0 4px; }}
  h2 {{ font-size:15px; text-transform:uppercase; letter-spacing:.08em;
    color:var(--muted); margin:40px 0 14px; font-weight:600; }}
  h3 {{ font-size:15px; margin:0 0 10px; font-family:var(--mono); }}
  .sub {{ color:var(--muted); font-size:13px; margin-bottom:8px; }}
  .mono {{ font-family:var(--mono); font-size:13px; }}
  .num {{ text-align:right; font-variant-numeric:tabular-nums; font-family:var(--mono); }}
  .specs {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(140px,1fr));
    gap:10px; }}
  .spec {{ background:var(--panel); border:1px solid var(--border);
    border-radius:8px; padding:12px 14px; }}
  .spec-k {{ color:var(--muted); font-size:11px; text-transform:uppercase;
    letter-spacing:.06em; margin-bottom:4px; }}
  .spec-v {{ font-family:var(--mono); font-size:14px; }}
  table {{ width:100%; border-collapse:collapse; background:var(--panel);
    border:1px solid var(--border); border-radius:8px; overflow:hidden; }}
  th,td {{ padding:10px 14px; text-align:left; border-bottom:1px solid var(--border); }}
  th {{ color:var(--muted); font-size:12px; text-transform:uppercase;
    letter-spacing:.05em; font-weight:600; background:#1c2129; }}
  tr:last-child td {{ border-bottom:none; }}
  .rank {{ width:36px; font-size:18px; }}
  .bar {{ position:relative; background:#21262d; border-radius:5px; height:20px;
    min-width:120px; }}
  .bar-fill {{ height:100%; border-radius:5px; }}
  .bar-fill.good {{ background:var(--good); }} .bar-fill.mid {{ background:var(--mid); }}
  .bar-fill.bad {{ background:var(--bad); }}
  .bar-label {{ position:absolute; top:0; left:8px; line-height:20px; font-size:12px;
    font-family:var(--mono); color:#fff; text-shadow:0 1px 2px rgba(0,0,0,.6); }}
  .cat {{ font-family:var(--mono); font-size:13px; }}
  .cell-pass {{ color:var(--good); font-family:var(--mono); }}
  .cell-part {{ color:var(--mid); font-family:var(--mono); }}
  .cell-fail {{ color:var(--bad); font-family:var(--mono); }}
  .task {{ margin-bottom:22px; }}
  .tag {{ font-size:11px; background:#1f6feb33; color:var(--accent);
    padding:2px 8px; border-radius:10px; font-family:var(--mono); margin-left:6px; }}
  .pill {{ font-size:11px; font-weight:700; padding:2px 8px; border-radius:4px;
    font-family:var(--mono); }}
  .pill.pass {{ background:#3fb95022; color:var(--good); }}
  .pill.fail {{ background:#f8514922; color:var(--bad); }}
  .detail-txt {{ color:var(--muted); font-size:12px; font-family:var(--mono); }}
  footer {{ margin-top:50px; color:var(--muted); font-size:12px; text-align:center; }}
  a {{ color:var(--accent); }}
</style></head>
<body><div class="wrap">
  <h1>Local LLM Benchmark</h1>
  <div class="sub">{timestamp} &middot; {n_models} model(s) &times; {n_tasks} task(s) &middot; host {host}</div>

  <h2>System</h2>
  <div class="specs">{spec_cards}</div>

  <h2>Leaderboard</h2>
  <table><thead><tr><th></th><th>Model</th><th>Pass</th><th>Pass rate</th>
    <th class="num">Avg TTFT</th><th class="num">Avg tok/s</th><th class="num">Avg total</th></tr></thead>
    <tbody>{board_rows}</tbody></table>

  <h2>Pass rate by category</h2>
  <table><thead><tr><th>Category</th>{cat_head}</tr></thead>
    <tbody>{cat_rows}</tbody></table>

  <h2>Detail</h2>
  {detail}

  <footer>Generated by the local-llm benchmark harness &middot;
    TTFT = time to first token</footer>
</div></body></html>"""
