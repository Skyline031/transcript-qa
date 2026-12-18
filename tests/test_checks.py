"""Checks for the transcript QA rules (python -m unittest discover -s tests)."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from transcript_qa.checks import QAChecker  # noqa: E402

CLEAN = """Interviewer: How long have you lived here?
Speaker 2: About six years now.
Interviewer: And what changed in that time?
Speaker 2: The traffic, mostly, and the number of small shops on the corner.
"""

MESSY = """Interviewer: How long have you lived here?
S2: About six years  now.
Speaker 2: It was [inaudible] at first.
Interviewer: And what changed in that time?
S2: The the traffic, mostly, and (the shops.
"""


def finding(report, key):
    return next(f for f in report.findings if f.key == key)


class QATests(unittest.TestCase):
    def setUp(self):
        self.clean = QAChecker(CLEAN, source="clean").run()
        self.messy = QAChecker(MESSY, source="messy").run()

    def test_clean_transcript_scores_high(self):
        self.assertGreaterEqual(self.clean.score, 85)
        self.assertEqual(finding(self.clean, "placeholders").count, 0)

    def test_messy_transcript_scores_low(self):
        self.assertLess(self.messy.score, self.clean.score)

    def test_placeholder_found(self):
        self.assertEqual(finding(self.messy, "placeholders").count, 1)

    def test_speaker_style_mixed(self):
        self.assertGreaterEqual(finding(self.messy, "speakers").count, 1)

    def test_spacing_and_repeats(self):
        self.assertGreaterEqual(finding(self.messy, "spacing").count, 1)
        self.assertGreaterEqual(finding(self.messy, "repeats").count, 1)

    def test_unclosed_bracket(self):
        self.assertGreaterEqual(finding(self.messy, "brackets").count, 1)

    def test_duration_mismatch(self):
        short = QAChecker(CLEAN, source="clean", duration_min=20).run()
        self.assertEqual(finding(short, "duration").count, 1)


if __name__ == "__main__":
    unittest.main()
