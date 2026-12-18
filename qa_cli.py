#!/usr/bin/env python3
"""Command line entry point for the transcript QA checker.

    python qa_cli.py sample/sample_interview.txt --duration 4.5 \\
        --out reports/sample_report.md --html reports/sample_report.html
"""

from __future__ import annotations

import argparse
import sys

from transcript_qa.checks import QAChecker, load_transcript
from transcript_qa.report import to_html, to_markdown


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Quality check for a finished transcript.")
    ap.add_argument("input", help="transcript file (.txt)")
    ap.add_argument("--duration", type=float, help="audio length in minutes")
    ap.add_argument("--wpm", type=int, default=150, help="expected words per minute (default 150)")
    ap.add_argument("--max-line", type=int, default=220, help="longest acceptable line (default 220)")
    ap.add_argument("--out", help="write the Markdown report here")
    ap.add_argument("--html", help="write a standalone HTML report here")
    args = ap.parse_args(argv)

    text = load_transcript(args.input)
    if not text.strip():
        print("The file is empty.", file=sys.stderr)
        return 2

    report = QAChecker(text, source=args.input, duration_min=args.duration,
                       wpm=args.wpm, max_line=args.max_line).run()

    print(f"\n  {args.input}  ·  {report.words} words  ·  {report.lines} lines  ·  "
          f"{len(report.speakers)} speaker(s)")
    print(f"  score {report.score}/100 · {report.verdict}\n")
    for f in report.findings:
        flag = "!" if f.severity == "high" else ("-" if f.severity == "medium" else ".")
        print(f"  [{flag}] {f.title:<34} {f.count:>4}   {f.summary}")
    print()

    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(to_markdown(report))
        print(f"  markdown -> {args.out}")
    if args.html:
        with open(args.html, "w", encoding="utf-8") as fh:
            fh.write(to_html(report))
        print(f"  html     -> {args.html}")
    print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
