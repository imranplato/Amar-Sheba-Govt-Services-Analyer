# -*- coding: utf-8 -*-
"""Deterministic clean-up of the model's answer, applied in code so it holds
every time (a prompt rule only holds most of the time).

Removes:
  * label lines that carry only a citation, e.g. "Fee: [E2]" (no actual content)
  * label lines whose only content is a placeholder, e.g. "Time: Not covered."
  * extra lists such as "Steps for 'X' step:" (the model repeating itself)
  * a trailing "Evidence used:" / "Sources:" block (the page shows sources itself)

Never removes a label that has real content after the colon, never touches the
main "Steps:" list, and never strips every citation from the answer.
"""
import re
import unicodedata

_LABELS = (r"(?:Answer|Fee|Documents|Eligibility|Time|Note|Not covered|"
           r"উত্তর|ফি|প্রয়োজনীয় কাগজপত্র|যোগ্যতা|সময়|মনে রাখবেন|এই তথ্য পাওয়া যায়নি)")
# label, colon, then ONLY citation markers until end of line
_EMPTY_LABEL = re.compile(r"^\s*\**\s*" + _LABELS + r"\s*\**\s*:\s*\**\s*(?:\[E\d+\][\s,;]*)+$")
# label, colon, then ONLY a placeholder such as "Not covered." / "N/A" / "None" /
# "[কোনো তথ্য নেই]" (optionally wrapped in [] or ())
_PLACEHOLDER_TEXT = (r"(?:not\s+(?:covered|available|mentioned|specified|provided|stated)|none|n/?a|"
                     r"কোনো\s+তথ্য\s+নেই|তথ্য\s+নেই|তথ্য\s+পাওয়া\s+যায়নি|প্রযোজ্য\s+নয়|উল্লেখ\s+নেই)")
_PLACEHOLDER_LABEL = re.compile(
    r"^\s*\**\s*" + _LABELS + r"\s*\**\s*:\s*\**\s*[\[(]?\s*" + _PLACEHOLDER_TEXT +
    r"\s*[\])]?\s*[.।]?\s*(?:\[E\d+\][\s,;]*)*$", re.IGNORECASE)
_EXTRA_STEPS_HEADER = re.compile(r"^\s*\**\s*Steps\s+for\b", re.IGNORECASE)
_NUMBERED = re.compile(r"^\s*[0-9\u09E6-\u09EF]+[.)]\s+")
_EVIDENCE_TAIL = re.compile(r"^\s*\**\s*Evidence used\b", re.IGNORECASE)
_SOURCES_TAIL = re.compile(r"^\s*\**\s*Sources\s*\**\s*:?\s*\**\s*$", re.IGNORECASE)
_MARKER = re.compile(r"\[E\d+\]")


def clean_answer(text: str) -> str:
    if not text:
        return text
    text = unicodedata.normalize("NFC", text)  # Bangla vowel signs can arrive in two encodings
    out, skipping = [], False
    for line in text.splitlines():
        if _EVIDENCE_TAIL.match(line) or _SOURCES_TAIL.match(line):
            break
        if skipping:
            if line.strip() == "" or _NUMBERED.match(line):
                continue
            skipping = False
        if _EXTRA_STEPS_HEADER.match(line):
            skipping = True
            continue
        if _EMPTY_LABEL.match(line) or _PLACEHOLDER_LABEL.match(line):
            continue
        out.append(line)
    cleaned = re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip()
    # safety net: if cleaning would leave no citation at all, keep the original
    return cleaned if _MARKER.search(cleaned) else text.strip()