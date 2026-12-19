# -*- coding: utf-8 -*-
"""
Gets GROUND-TRUTH numbers from the REAL _overlap_score, _detect_item_categories,
_heading, _WORD, _STOPWORDS in app/generation/direct.py for the exact failing
query, instead of reasoning from a reconstructed sandbox (which may not match
the real implementation's details -- in particular, whether the category
bonus/penalty block even runs at all for a query that mentions no field or
level, since `if query_categories:` is falsy for an empty set).

READ-ONLY: makes no changes to any file.

Run from the govt-rag project root:

    python3 diagnose_overlap_score_real.py
"""

import json
import pathlib
import sys

sys.path.insert(0, ".")

KB_PATH = pathlib.Path("data/processed/kb_chunks_all.json")

QUERY = "what is the complete process for correcting an education certificate"
TARGET_ID = "qa_74570f2b4b9f"
WRONG_ID = "eduboard_2d2d8e642dc8"


def main():
    from app.generation.direct import (
        _overlap_score,
        _detect_item_categories,
        _heading,
        _WORD,
        _STOPWORDS,
    )

    chunks = json.loads(KB_PATH.read_text(encoding="utf-8"))
    if isinstance(chunks, dict):
        chunks = chunks.get("chunks", chunks.get("data", []))

    by_id = {c.get("chunk_id"): c for c in chunks}

    target = by_id.get(TARGET_ID)
    wrong = by_id.get(WRONG_ID)

    if target is None:
        print(f"ERROR: {TARGET_ID} not found in {KB_PATH}")
        sys.exit(1)
    if wrong is None:
        print(f"ERROR: {WRONG_ID} not found in {KB_PATH}")
        sys.exit(1)

    print("=" * 70)
    print(f"QUERY: {QUERY!r}")
    print("=" * 70)

    query_tokens = set(_WORD.findall(QUERY.lower())) - _STOPWORDS
    query_categories = _detect_item_categories(QUERY)

    print(f"\nquery_tokens = {sorted(query_tokens)}")
    print(f"query_categories = {query_categories}")
    print(f"bool(query_categories) = {bool(query_categories)}  "
          f"(if False, the category bonus/penalty block is skipped entirely)")

    for label, chunk in ((f"TARGET ({TARGET_ID})", target), (f"WRONG  ({WRONG_ID})", wrong)):
        print(f"\n--- {label} ---")
        heading_en = _heading(chunk, "en")
        print(f"heading (en) = {heading_en!r}")
        heading_tokens = set(_WORD.findall(heading_en.lower())) - _STOPWORDS
        print(f"heading_tokens = {sorted(heading_tokens)}")
        raw_overlap = len(query_tokens & heading_tokens)
        print(f"raw token overlap = {raw_overlap}  (shared: {sorted(query_tokens & heading_tokens)})")
        heading_categories = _detect_item_categories(heading_en.lower())
        print(f"heading_categories = {heading_categories}")
        final_score = _overlap_score(query_tokens, chunk, "en", query_categories)
        print(f"_overlap_score(...) = {final_score}")

    print("\n" + "=" * 70)
    print("If _overlap_score for the TARGET is still lower than for WRONG "
          "despite the above, the real cause is something other than (or in "
          "addition to) the category penalty -- possibly a different "
          "pre-filter, a different heading field being used, or a different "
          "selection step entirely upstream of _overlap_score. Paste this "
          "full output back.")
    print("=" * 70)


if __name__ == "__main__":
    main()
