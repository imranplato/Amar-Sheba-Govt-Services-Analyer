# -*- coding: utf-8 -*-
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.retrieval.query_understanding import analyze_query
from app.generation.direct import _detect_item_categories
from app.config import DATA_DIR

Q = "এসএসসি সার্টিফিকেটে জন্মতারিখ ভুল হলে কী করা উচিত?"

print("=" * 70)
print("QUERY ANALYSIS")
print("=" * 70)
a = analyze_query(Q)
print("raw_query:          ", getattr(a, "raw_query", None))
print("intent:              ", a.intent)
print("likely_services:     ", a.likely_services)
print("correction_entity:   ", getattr(a, "correction_entity", None))

cats = _detect_item_categories(Q)
print("detected categories: ", cats)

print()
print("=" * 70)
print("EDUCATION-CERTIFICATE CHUNKS MENTIONING 'SSC' AND DOB (heading only)")
print("=" * 70)

chunks = json.load(
    open(DATA_DIR / "processed" / "kb_chunks_all.json", encoding="utf-8")
)

SSC_WORD = re.compile(r"\bssc\b|এসএসসি|দাখিল|dakhil", re.IGNORECASE)
DOB_WORD = re.compile(
    r"জন্ম\s*তারিখ|জন্মতারিখ|\bdob\b|\bdate of birth\b|\bbirth\s*date\b",
    re.IGNORECASE,
)
OTHER_LEVEL_WORDS = re.compile(
    r"hsc|আলিম|alim|jsc|jdc|জেএসসি|psc|পিএসসি",
    re.IGNORECASE,
)

ssc_dob_clean = []
ssc_dob_cross = []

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

    if not (SSC_WORD.search(heading) and DOB_WORD.search(heading)):
        continue

    row = (cid, c.get("topic"), c.get("subtopic"), heading)

    if OTHER_LEVEL_WORDS.search(heading):
        ssc_dob_cross.append(row)
    else:
        ssc_dob_clean.append(row)

print(f"\n--- SSC-ONLY DOB RECORDS (no other level mentioned) "
      f"({len(ssc_dob_clean)}) ---")
for cid, topic, subtopic, heading in ssc_dob_clean:
    print(f"  [{cid}] topic={topic} subtopic={subtopic}")
    print(f"     {heading}")

print(f"\n--- CROSS-LEVEL DOB RECORDS (mentions another level too) "
      f"({len(ssc_dob_cross)}) ---")
for cid, topic, subtopic, heading in ssc_dob_cross:
    print(f"  [{cid}] topic={topic} subtopic={subtopic}")
    print(f"     {heading}")

if not ssc_dob_clean:
    print("\n*** CONCLUSION: there is NO clean SSC-only DOB record in "
          "the dataset. Every DOB record for SSC is actually a "
          "cross-level (SSC-vs-another-level) mismatch scenario. ***")

