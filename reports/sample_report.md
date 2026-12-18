# Transcript QA Report

**File:** `sample/sample_interview.txt`  
**Words:** 376 · **Lines:** 17 · **Speakers:** 3  
**Generated:** 2026-12-18 03:56  
**Score:** 83/100 · Deliverable, but fix the flagged items first

## Summary

| # | Check | Count | Severity |
|---|---|---|---|
| 1 | Inaudible and placeholder tags | 1 | high |
| 2 | Speaker labels | 2 | high |
| 3 | Spacing and punctuation | 1 | medium |
| 4 | Repeated words | 1 | medium |
| 5 | Filler words | 0 | low |
| 6 | Very long lines | 2 | low |
| 7 | Unclosed brackets and quotes | 1 | medium |
| 8 | Word count against audio length | 0 | low |

## 1. Inaudible and placeholder tags

1 placeholder tag(s) left in the file

| Line | Tag | Text |
|---|---|---|
| 11 | [inaudible] | S2: A small one. Two designers and one person on video. We had a [inau |

**Fix:** Clients usually allow a few [inaudible] tags. Check each one: if the audio is clear, it should be typed, and if the whole answer is missing the client will count it as an omission.

## 2. Speaker labels

3 speaker label(s) found, 2 labelling problem(s)

| Problem | Detail |
|---|---|
| inconsistent | Speaker 2 / S2 |
| mixed | numbered labels and names used together |

> Labels seen: Interviewer, Speaker 2, S2

**Fix:** Pick one style (Speaker 1 / Speaker 2, or names) and use it on every turn. Mixed styles are the most common reason a file comes back.

## 3. Spacing and punctuation

1 spacing or punctuation slip(s)

| Line | Problem | Text |
|---|---|---|
| 3 | double space | Speaker 2: Sure. I studied marketing, and my first job was a |

**Fix:** These are the slips a reviewer notices first. A find-and-replace pass fixes almost all of them.

## 4. Repeated words

1 repeated word(s)

| Line | Repeat | Text |
|---|---|---|
| 15 | the the | Speaker 2: I wanted to work on the strategy side, not only t |

**Fix:** Keep a repeat when the speaker actually said it twice (verbatim work), otherwise remove it.

## 5. Filler words

No filler words

**Fix:** For verbatim work keep them. For clean-read work, this rate tells you how much editing is left.

## 6. Very long lines

2 line(s) longer than 220 characters

| Line | Characters |
|---|---|
| 19 | 235 |
| 23 | 291 |

**Fix:** Split long paragraphs at sentence boundaries. Reviewers work line by line, and long blocks hide errors.

## 7. Unclosed brackets and quotes

1 line(s) with unbalanced brackets or quotes

| Line | Symbol | Text |
|---|---|---|
| 7 | () | Speaker 2: Honestly, it was mostly planning. I would sit wit |

**Fix:** Close every tag you open. A stray bracket is what makes a reviewer lose trust in the rest of the file.

## 8. Word count against audio length

376 words for 2.5 min of audio. Expected about 375 at 150 wpm (0% off)

**Fix:** A big gap usually means a missing section, a long stretch of silence, or crosstalk that was skipped.

---

Automated report from `transcript-qa`.
