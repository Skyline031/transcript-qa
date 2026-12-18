"""Markdown and HTML rendering for a transcript QA report."""

from __future__ import annotations

import html


def to_markdown(report) -> str:
    out = ["# Transcript QA Report", ""]
    out.append(f"**File:** `{report.source}`  ")
    out.append(f"**Words:** {report.words} · **Lines:** {report.lines} · "
               f"**Speakers:** {len(report.speakers)}  ")
    out.append(f"**Generated:** {report.generated_at:%Y-%m-%d %H:%M}  ")
    out.append(f"**Score:** {report.score}/100 · {report.verdict}")
    out.append("")
    out.append("## Summary")
    out.append("")
    out.append("| # | Check | Count | Severity |")
    out.append("|---|---|---|---|")
    for i, f in enumerate(report.findings, 1):
        out.append(f"| {i} | {f.title} | {f.count} | {f.severity} |")
    out.append("")
    for i, f in enumerate(report.findings, 1):
        out.append(f"## {i}. {f.title}")
        out.append("")
        out.append(f.summary)
        out.append("")
        if f.table_rows:
            out.append("| " + " | ".join(f.table_headers) + " |")
            out.append("|" + "---|" * len(f.table_headers))
            for row in f.table_rows:
                out.append("| " + " | ".join(str(c) for c in row) + " |")
            out.append("")
        if f.note:
            out.append(f"> {f.note}")
            out.append("")
        if f.advice:
            out.append(f"**Fix:** {f.advice}")
            out.append("")
    out.append("---")
    out.append("")
    out.append("Automated report from `transcript-qa`.")
    out.append("")
    return "\n".join(out)


CSS = """
:root { --ink:#12161c; --muted:#5d6874; --line:#e3e7ec; --bg:#f4f6f8;
        --high:#c0392b; --medium:#b7791f; --low:#2f6f4f; --accent:#1f4e79; }
* { box-sizing:border-box; }
body { margin:0; padding:36px 28px 44px; background:var(--bg); color:var(--ink);
       font-family:"Inter","Segoe UI",Helvetica,Arial,sans-serif; line-height:1.6; }
.page { max-width:1000px; margin:0 auto; background:#fff; border:1px solid var(--line);
        border-radius:16px; padding:34px 38px 30px; box-shadow:0 10px 30px rgba(16,24,40,.06); }
.top { display:flex; justify-content:space-between; align-items:flex-start; gap:24px;
       border-bottom:2px solid var(--ink); padding-bottom:16px; }
h1 { font-size:26px; margin:0 0 2px; letter-spacing:-.2px; }
.sub { color:var(--muted); font-size:12px; font-weight:600; letter-spacing:.6px; }
.score { text-align:center; min-width:132px; }
.score b { display:block; font-size:40px; line-height:1; color:var(--accent); }
.score span { font-size:11px; color:var(--muted); letter-spacing:.6px; text-transform:uppercase; }
.verdict { margin-top:6px; font-size:12px; color:var(--muted); }
.meta { display:flex; flex-wrap:wrap; gap:8px; margin:18px 0 4px; }
.chip { background:#f2f5f8; border:1px solid var(--line); border-radius:999px;
        padding:5px 12px; font-size:12px; color:#33404d; }
.chip b { color:var(--ink); }
h2 { font-size:15px; margin:26px 0 8px; padding-top:14px; border-top:1px solid var(--line); }
p.lead { margin:0 0 10px; font-size:13.5px; }
table { width:100%; border-collapse:collapse; font-size:12.5px; margin-bottom:6px; }
th { text-align:left; font-weight:700; color:#33404d; background:#f7f9fb;
     border-bottom:1px solid var(--line); padding:7px 10px; font-size:11.5px; }
td { padding:6px 10px; border-bottom:1px solid #eef1f4; vertical-align:top; }
tr:last-child td { border-bottom:none; }
.dot { display:inline-block; width:8px; height:8px; border-radius:50%; margin-right:6px; }
.high .dot { background:var(--high); } .medium .dot { background:var(--medium); }
.low .dot { background:var(--low); }
.fix { font-size:12.5px; background:#f8fafc; border-left:3px solid var(--accent);
       padding:8px 12px; border-radius:6px; margin:8px 0 4px; }
.note { font-size:12px; color:#33404d; background:#fffaf0; border:1px solid #f0e2c8;
        border-radius:6px; padding:7px 11px; margin:6px 0; }
footer { margin-top:26px; padding-top:12px; border-top:1px solid var(--line);
         color:var(--muted); font-size:11px; display:flex; justify-content:space-between; }
"""


def to_html(report) -> str:
    e = html.escape
    rows = []
    for i, f in enumerate(report.findings, 1):
        rows.append(
            f'<tr class="{f.severity}"><td>{i}</td><td>{e(f.title)}</td>'
            f'<td class="{f.severity}"><span class="dot"></span>{f.count}</td>'
            f"<td>{f.severity}</td></tr>"
        )
    sections = []
    for i, f in enumerate(report.findings, 1):
        table = ""
        if f.table_rows:
            head = "".join(f"<th>{e(str(h))}</th>" for h in f.table_headers)
            body = "".join("<tr>" + "".join(f"<td>{e(str(c))}</td>" for c in row) + "</tr>"
                           for row in f.table_rows)
            table = f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"
        note = f'<div class="note">{e(f.note)}</div>' if f.note else ""
        fix = f'<div class="fix">{e(f.advice)}</div>' if f.advice else ""
        sections.append(
            f"<h2>{i}. {e(f.title)}</h2><p class=\"lead\">{e(f.summary)}</p>{table}{note}{fix}"
        )
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Transcript QA Report · {e(report.source)}</title>
<style>{CSS}</style></head><body><div class="page">
<div class="top">
  <div><h1>Transcript QA Report</h1><div class="sub">TRANSCRIPT-QA · AUTOMATED QUALITY CHECK</div></div>
  <div class="score"><b>{report.score}</b><span>out of 100</span>
  <div class="verdict">{e(report.verdict)}</div></div>
</div>
<div class="meta">
  <div class="chip">File <b>{e(report.source)}</b></div>
  <div class="chip">Words <b>{report.words}</b></div>
  <div class="chip">Lines <b>{report.lines}</b></div>
  <div class="chip">Speakers <b>{len(report.speakers)}</b></div>
  <div class="chip">Findings <b>{report.total_issues}</b></div>
</div>
<h2>Summary</h2>
<table><thead><tr><th>#</th><th>Check</th><th>Count</th><th>Severity</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table>
{''.join(sections)}
<footer><span>Automated report from transcript-qa</span><span>{report.generated_at:%Y-%m-%d %H:%M}</span></footer>
</div></body></html>
"""
