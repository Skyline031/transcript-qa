"""Checks a transcription client actually rejects work for."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime

FILLERS = ("um", "uh", "erm", "hmm", "you know", "i mean", "sort of", "kind of")
PLACEHOLDERS = ("[inaudible]", "[unintelligible]", "[crosstalk]", "[silence]", "???", "[?]", "(inaudible)")
SPEAKER_RE = re.compile(r"^([A-Z][A-Za-z0-9 .'\-]{0,28}):\s")
TIMESTAMP_RE = re.compile(r"\[?(\d{1,2}):(\d{2})(?::(\d{2}))?\]?")


@dataclass
class Finding:
    key: str
    title: str
    severity: str
    count: int
    summary: str
    advice: str = ""
    table_headers: list = field(default_factory=list)
    table_rows: list = field(default_factory=list)
    note: str = ""


@dataclass
class QAReport:
    source: str
    words: int
    lines: int
    speakers: list
    generated_at: datetime
    findings: list

    @property
    def total_issues(self) -> int:
        return sum(f.count for f in self.findings)

    @property
    def score(self) -> int:
        weights = {"high": 15, "medium": 8, "low": 3}
        penalty = 0.0
        for f in self.findings:
            if not f.count:
                continue
            rate = f.count / max(self.words, 1)
            penalty += weights.get(f.severity, 6) * min(1.0, max(rate * 40, 0.3))
        return max(0, int(round(100 - penalty)))

    @property
    def verdict(self) -> str:
        if self.score >= 85:
            return "Ready to deliver after the minor fixes below"
        if self.score >= 60:
            return "Deliverable, but fix the flagged items first"
        return "Not ready: the client will send this back"


def _canonical_label(name: str) -> str:
    """Treat 'Speaker 2', 'SPEAKER 2' and 'S2' as the same label."""
    n = name.lower().replace("speaker", "").strip()
    n = re.sub(r"[^a-z0-9]", "", n)
    m = re.fullmatch(r"s?(\d+)", n)
    return m.group(1) if m else n


class QAChecker:
    def __init__(self, text: str, source: str = "transcript", duration_min: float | None = None,
                 wpm: int = 150, max_line: int = 220):
        self.text = text.replace("\r\n", "\n").replace("\r", "\n")
        self.source = source
        self.duration_min = duration_min
        self.wpm = wpm
        self.max_line = max_line
        self.lines = [ln for ln in self.text.split("\n")]
        self.body_lines = [ln for ln in self.lines if ln.strip()]

    # -- helpers ---------------------------------------------------------- #
    @property
    def words(self) -> int:
        return len(re.findall(r"\b[\w'-]+\b", self.text))

    def speakers(self) -> list:
        found = []
        for ln in self.body_lines:
            m = SPEAKER_RE.match(ln)
            if m:
                name = m.group(1).strip()
                if name not in found:
                    found.append(name)
        return found

    # -- checks ----------------------------------------------------------- #
    def check_placeholders(self) -> Finding:
        hits = []
        for i, ln in enumerate(self.lines, 1):
            low = ln.lower()
            for tag in PLACEHOLDERS:
                if tag in low:
                    hits.append([i, tag, ln.strip()[:70]])
        return Finding(
            key="placeholders",
            title="Inaudible and placeholder tags",
            severity="high" if hits else "low",
            count=len(hits),
            summary=f"{len(hits)} placeholder tag(s) left in the file" if hits else "No placeholder tags",
            advice="Clients usually allow a few [inaudible] tags. Check each one: if the audio is clear, it should be typed, and if the whole answer is missing the client will count it as an omission.",
            table_headers=["Line", "Tag", "Text"],
            table_rows=hits[:10],
        )

    def check_speakers(self) -> Finding:
        names = self.speakers()
        issues = []
        groups: dict = {}
        for name in names:
            key = _canonical_label(name)
            groups.setdefault(key, []).append(name)
        for key, variants in groups.items():
            if len(variants) > 1:
                issues.append(["inconsistent", " / ".join(variants)])
        numbered = [n for n in names if re.search(r"\d", n)]
        plain = [n for n in names if not re.search(r"\d", n)]
        if numbered and plain:
            issues.append(["mixed", "numbered labels and names used together"])
        lines_with_label = sum(1 for ln in self.body_lines if SPEAKER_RE.match(ln))
        unlabelled = len(self.body_lines) - lines_with_label
        if names and unlabelled:
            issues.append(["missing", f"{unlabelled} line(s) with no speaker label"])
        return Finding(
            key="speakers",
            title="Speaker labels",
            severity="high" if len(issues) > 1 else ("medium" if issues else "low"),
            count=len(issues),
            summary=(f"{len(names)} speaker label(s) found, {len(issues)} labelling problem(s)"
                     if names else "No speaker labels found"),
            advice="Pick one style (Speaker 1 / Speaker 2, or names) and use it on every turn. Mixed styles are the most common reason a file comes back.",
            table_headers=["Problem", "Detail"],
            table_rows=issues[:8],
            note="Labels seen: " + ", ".join(names) if names else "",
        )

    def check_spacing(self) -> Finding:
        hits = []
        for i, ln in enumerate(self.lines, 1):
            if not ln.strip():
                continue
            if "  " in ln:
                hits.append([i, "double space", ln.strip()[:60]])
            if re.search(r"\s+[,.!?;:]", ln):
                hits.append([i, "space before punctuation", ln.strip()[:60]])
            if re.search(r"[,.!?;:][A-Za-z]", ln):
                hits.append([i, "missing space after punctuation", ln.strip()[:60]])
            if ln != ln.rstrip():
                hits.append([i, "trailing space", ln.strip()[:60]])
        return Finding(
            key="spacing",
            title="Spacing and punctuation",
            severity="medium" if hits else "low",
            count=len(hits),
            summary=f"{len(hits)} spacing or punctuation slip(s)" if hits else "Spacing is clean",
            advice="These are the slips a reviewer notices first. A find-and-replace pass fixes almost all of them.",
            table_headers=["Line", "Problem", "Text"],
            table_rows=hits[:10],
        )

    def check_repeats(self) -> Finding:
        hits = []
        for i, ln in enumerate(self.lines, 1):
            for m in re.finditer(r"\b(\w+)\s+\1\b", ln, flags=re.IGNORECASE):
                hits.append([i, m.group(0), ln.strip()[:60]])
        return Finding(
            key="repeats",
            title="Repeated words",
            severity="medium" if hits else "low",
            count=len(hits),
            summary=f"{len(hits)} repeated word(s)" if hits else "No accidental repeats",
            advice="Keep a repeat when the speaker actually said it twice (verbatim work), otherwise remove it.",
            table_headers=["Line", "Repeat", "Text"],
            table_rows=hits[:10],
        )

    def check_fillers(self) -> Finding:
        text = self.text.lower()
        counts = [(f, len(re.findall(r"\b" + re.escape(f) + r"\b", text))) for f in FILLERS]
        counts = [(f, n) for f, n in counts if n]
        total = sum(n for _, n in counts)
        rate = (total / self.words * 100) if self.words else 0
        return Finding(
            key="fillers",
            title="Filler words",
            severity="low",
            count=total,
            summary=(f"{total} filler word(s), {rate:.1f} per 100 words"
                     if total else "No filler words"),
            advice="For verbatim work keep them. For clean-read work, this rate tells you how much editing is left.",
            table_headers=["Filler", "Count"],
            table_rows=sorted(counts, key=lambda kv: -kv[1])[:8],
        )

    def check_line_length(self) -> Finding:
        long_lines = [(i, len(ln)) for i, ln in enumerate(self.lines, 1) if len(ln) > self.max_line]
        return Finding(
            key="length",
            title="Very long lines",
            severity="low" if long_lines else "low",
            count=len(long_lines),
            summary=(f"{len(long_lines)} line(s) longer than {self.max_line} characters"
                     if long_lines else "Line lengths are fine"),
            advice="Split long paragraphs at sentence boundaries. Reviewers work line by line, and long blocks hide errors.",
            table_headers=["Line", "Characters"],
            table_rows=[[i, n] for i, n in long_lines[:8]],
        )

    def check_brackets(self) -> Finding:
        pairs = {"[": "]", "(": ")", "{": "}"}
        hits = []
        for i, ln in enumerate(self.lines, 1):
            for open_c, close_c in pairs.items():
                if ln.count(open_c) != ln.count(close_c):
                    hits.append([i, f"{open_c}{close_c}", ln.strip()[:60]])
            if ln.count('"') % 2:
                hits.append([i, 'unbalanced "', ln.strip()[:60]])
        return Finding(
            key="brackets",
            title="Unclosed brackets and quotes",
            severity="medium" if hits else "low",
            count=len(hits),
            summary=f"{len(hits)} line(s) with unbalanced brackets or quotes" if hits else "All brackets and quotes closed",
            advice="Close every tag you open. A stray bracket is what makes a reviewer lose trust in the rest of the file.",
            table_headers=["Line", "Symbol", "Text"],
            table_rows=hits[:10],
        )

    def check_duration(self) -> Finding:
        if not self.duration_min:
            return Finding(
                key="duration", title="Word count against audio length", severity="low", count=0,
                summary=f"{self.words} words; no audio length given",
                advice="Pass --duration with the audio length in minutes to check whether the transcript covers the whole recording.",
            )
        expected = self.duration_min * self.wpm
        diff = abs(self.words - expected) / expected * 100
        bad = diff > 15
        return Finding(
            key="duration",
            title="Word count against audio length",
            severity="high" if diff > 30 else ("medium" if bad else "low"),
            count=1 if bad else 0,
            summary=(f"{self.words} words for {self.duration_min:g} min of audio. "
                     f"Expected about {expected:.0f} at {self.wpm} wpm ({diff:.0f}% off)"),
            advice="A big gap usually means a missing section, a long stretch of silence, or crosstalk that was skipped.",
        )

    # -- run -------------------------------------------------------------- #
    def run(self) -> QAReport:
        findings = [
            self.check_placeholders(),
            self.check_speakers(),
            self.check_spacing(),
            self.check_repeats(),
            self.check_fillers(),
            self.check_line_length(),
            self.check_brackets(),
            self.check_duration(),
        ]
        return QAReport(
            source=self.source,
            words=self.words,
            lines=len(self.body_lines),
            speakers=self.speakers(),
            generated_at=datetime.now(),
            findings=findings,
        )


def load_transcript(path: str) -> str:
    for encoding in ("utf-8-sig", "utf-8", "cp1256"):
        try:
            with open(path, encoding=encoding) as fh:
                return fh.read()
        except UnicodeDecodeError:
            continue
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()
