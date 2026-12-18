# Transcript QA

A command-line quality check for a finished transcript, built around the things a client actually sends back.

Transcription work is judged on details: a stray `[inaudible]`, a speaker label that changes halfway through, a double space, a repeated word, an unclosed bracket, or a word count that does not match the audio length. This tool reads the transcript, checks those things, and writes a report with the exact line numbers and a readiness score.

Open `reports/sample_report.html` in a browser to see the report, or read `reports/sample_report.md` here on GitHub.

## What it checks

| Check | What it catches |
|---|---|
| Placeholder tags | `[inaudible]`, `[unintelligible]`, `[crosstalk]`, `???`, `(inaudible)` |
| Speaker labels | `Speaker 2` and `S2` used together, numbered labels mixed with names, lines with no label |
| Spacing and punctuation | Double spaces, space before a comma, missing space after a period, trailing spaces |
| Repeated words | `the the`, `I I`, and other accidental repeats |
| Filler words | um, uh, erm, hmm, you know, I mean, sort of, kind of, as a rate per 100 words |
| Long lines | Lines over a configurable length, which hide errors from a line-by-line reviewer |
| Unclosed brackets and quotes | Any bracket or quote opened and not closed on the same line |
| Word count against audio | Expected words from the audio length at a given words-per-minute, and how far off the file is |

## Install

```bash
pip install -r requirements.txt
```

No third-party packages. Python 3.10 or newer.

## Run it on the sample

```bash
python qa_cli.py sample/sample_interview.txt --duration 2.5 \
    --out reports/sample_report.md --html reports/sample_report.html
```

Console output:

```
  sample/sample_interview.txt  ·  376 words  ·  17 lines  ·  3 speaker(s)
  score 83/100 · Deliverable, but fix the flagged items first

  [!] Inaudible and placeholder tags        1   1 placeholder tag(s) left in the file
  [!] Speaker labels                        2   3 speaker label(s) found, 2 labelling problem(s)
  [-] Spacing and punctuation               1   1 spacing or punctuation slip(s)
  [-] Repeated words                        1   1 repeated word(s)
  [.] Filler words                          0   No filler words
  [.] Very long lines                       2   2 line(s) longer than 220 characters
  [-] Unclosed brackets and quotes          1   1 line(s) with unbalanced brackets or quotes
  [.] Word count against audio length       0   376 words for 2.5 min of audio, expected about 375
```

## Use it on your own file

```bash
python qa_cli.py my_transcript.txt --duration 12.5 --out qa.md
```

Flags: `--duration` (audio length in minutes), `--wpm` (expected words per minute, default 150), `--max-line` (longest acceptable line, default 220), `--out` for Markdown, `--html` for a standalone report page.

## How the checks work

* Speaker labels are read from the start of each line (`Name:` or `Speaker 2:`). `Speaker 2`, `SPEAKER 2` and `S2` are treated as the same label, so mixing them is reported as one inconsistency rather than three speakers.
* The audio check compares the real word count with `duration x wpm` and reports the gap. A large gap usually means a missing section, a long silence, or crosstalk that was skipped.
* Filler counting is informational: verbatim work keeps them, clean-read work does not. The rate tells you how much editing is left.

## Tests

```bash
python -m unittest discover -s tests
```

## Project layout

```
qa_cli.py                 command line entry point
transcript_qa/checks.py   the checks and the report model
transcript_qa/report.py   Markdown and HTML rendering
sample/                   a synthetic interview transcript with known issues
reports/                  generated sample reports
tests/                    unit tests
```

## Data

`sample/sample_interview.txt` is written for this repository. It is not a real interview, and no client transcript is included.

## Limitations

* English-language rules. The punctuation and filler lists would need extending for other languages.
* It reads plain text. Word, PDF and subtitle formats need converting first.
* The score is a heuristic to help prioritise fixes, not a measure of accuracy against the audio.
