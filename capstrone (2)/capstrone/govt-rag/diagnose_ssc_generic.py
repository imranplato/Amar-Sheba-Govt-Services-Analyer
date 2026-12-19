# -*- coding: utf-8 -*-
"""
Diagnostic only -- makes no changes to any file.

1. Prints what analyze_query() detects for the exact failing question.
2. Lists every education-certificate chunk whose heading mentions SSC,
   split into "generic/overview-looking" vs "scenario-specific"
   (mentions a field like father/mother/name/dob, or a comparison to
   another level like HSC/JSC/PSC), so we can see whether a genuinely
   generic "my SSC certificate is wrong" record exists at all.

Run from the govt-rag project root:

    python3 diagnose_ssc_generic.py
"""

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.retrieval.query_understanding import analyze_query
from app.config import DATA_DIR

Q = "my ssc certificate is incorrect, what should i do?"

print("=" * 70)
print("QUERY ANALYSIS")
print("=" * 70)
a = analyze_query(Q)
print("raw_query:          ", getattr(a, "raw_query", None))
print("intent:              ", a.intent)
print("likely_services:     ", a.likely_services)
print("correction_entity:   ", getattr(a, "correction_entity", None))

print()
print("=" * 70)
print("EDUCATION-CERTIFICATE CHUNKS MENTIONING 'SSC' (heading only)")
print("=" * 70)

chunks = json.load(
    open(DATA_DIR / "processed" / "kb_chunks_all.json", encoding="utf-8")
)

FIELD_WORDS = re.compile(
    r"বাবা|পিতা|father|মা(?:য়ের|র)?|মাতা|mother|জন্মতারিখ|dob|date of birth",
    re.IGNORECASE,
)
OTHER_LEVEL_WORDS = re.compile(
    r"hsc|আলিম|alim|jsc|jdc|জেএসসি|psc|পিএসসি",
    re.IGNORECASE,
)
SSC_WORD = re.compile(r"\bssc\b|এসএসসি|দাখিল|dakhil", re.IGNORECASE)

generic = []
specific = []

for c in chunks:
    cid = c.get("chunk_id", "")
    if not (cid.startswith("eduqa_") or cid.startswith("eduboard_")):
        continue

    heading = (
        c.get("_orig_question_en")
        or c.get("_orig_question_bn")
        or c.get("source_title")
        or ""
    )

    if not SSC_WORD.search(heading):
        continue

    is_field_specific = bool(FIELD_WORDS.search(heading))
    is_cross_level = bool(OTHER_LEVEL_WORDS.search(heading))

    row = (cid, c.get("topic"), c.get("subtopic"), heading)

    if is_field_specific or is_cross_level:
        specific.append(row)
    else:
        generic.append(row)

print(f"\n--- GENERIC-LOOKING ({len(generic)}) "
      f"(no field word, no other-level word) ---")
for cid, topic, subtopic, heading in generic[:30]:
    print(f"  [{cid}] topic={topic} subtopic={subtopic}")
    print(f"     {heading}")

print(f"\n--- SCENARIO-SPECIFIC ({len(specific)}) "
      f"(mentions a field and/or another level) ---")
for cid, topic, subtopic, heading in specific[:15]:
    print(f"  [{cid}] topic={topic} subtopic={subtopic}")
    print(f"     {heading}")
if len(specific) > 15:
    print(f"  ... and {len(specific) - 15} more")
