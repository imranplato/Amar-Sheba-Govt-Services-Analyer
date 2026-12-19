# -*- coding: utf-8 -*-
"""
Checks whether narrowing _overlap_score()'s field-category "extra" penalty
(app/generation/direct.py) -- specifically, exempting FIELD categories
(own_name/father_name/mother_name/date_of_birth, NOT level categories like
ssc/hsc) when chunk["topic"] == "overview" -- would risk reintroducing any
OTHER already-fixed mismatch.

It does this by using the REAL functions from app.generation.direct
(no reconstruction/guessing), loading data/processed/kb_chunks_all.json,
and for every chunk with topic == "overview":

  1. Computing _detect_item_categories() against its English heading AND
     its Bangla heading (whichever _heading() would actually produce).
  2. Reporting which FIELD categories (own_name/father_name/mother_name/
     date_of_birth) show up, if any.
  3. Grouping by service_id, so we can see whether any OTHER overview
     record shares a service_id with a sibling overview record that has
     DIFFERENT field categories -- that's the only configuration where
     the field-category penalty could currently be load-bearing (i.e.
     where removing the penalty might cause a wrong overview record to
     win against another overview record in the same service).

READ-ONLY: makes no changes to any file.

Run from the govt-rag project root:

    python3 diagnose_overview_field_categories.py
"""

import json
import pathlib
import sys

sys.path.insert(0, ".")

KB_PATH = pathlib.Path("data/processed/kb_chunks_all.json")


def main():
    if not KB_PATH.exists():
        print(f"ERROR: {KB_PATH} not found. Run this from the govt-rag "
              f"project root.")
        sys.exit(1)

    from app.generation.direct import (
        _detect_item_categories,
        _FIELD_CATEGORIES,
        _LEVEL_CATEGORIES,
        _heading,
    )

    field_category_names = set(_FIELD_CATEGORIES.keys())

    chunks = json.loads(KB_PATH.read_text(encoding="utf-8"))
    if isinstance(chunks, dict):
        chunks = chunks.get("chunks", chunks.get("data", []))

    overview_chunks = [c for c in chunks if c.get("topic") == "overview"]

    print("=" * 70)
    print(f"Total chunks: {len(chunks)}")
    print(f"Chunks with topic == 'overview': {len(overview_chunks)}")
    print("=" * 70)

    by_service = {}

    for c in overview_chunks:
        cid = c.get("chunk_id")
        service_id = c.get("service_id")

        cats_found = set()
        for lang in ("en", "bn"):
            try:
                heading = _heading(c, lang).lower()
            except Exception as e:
                print(f"  (skipping heading lang={lang} for {cid}: {e})")
                continue
            cats = _detect_item_categories(heading)
            cats_found |= cats

        field_cats = cats_found & field_category_names
        level_cats = cats_found & _LEVEL_CATEGORIES

        by_service.setdefault(service_id, []).append(
            (cid, field_cats, level_cats)
        )

    print("\n--- Overview records with ANY field-category tag, by service ---\n")

    any_field_tagged = False
    risky_services = []

    for service_id, records in sorted(by_service.items()):
        tagged = [r for r in records if r[1]]
        if not tagged:
            continue
        any_field_tagged = True

        distinct_field_sets = {frozenset(r[1]) for r in records}
        risky = len(records) > 1 and len(distinct_field_sets) > 1

        print(f"service_id = {service_id}  "
              f"({len(records)} overview record(s) total"
              f"{', MULTIPLE DIFFERING FIELD-TAG SETS -- REVIEW' if risky else ''})")
        for cid, field_cats, level_cats in records:
            tag_str = f"field={sorted(field_cats)}" if field_cats else "field=(none)"
            lvl_str = f" level={sorted(level_cats)}" if level_cats else ""
            flag = "  <-- has field tag" if field_cats else ""
            print(f"    {cid}: {tag_str}{lvl_str}{flag}")
        print()

        if risky:
            risky_services.append(service_id)

    if not any_field_tagged:
        print("No overview-topic record has any field-category tag at all "
              "(other than the one we already know about).")

    print("=" * 70)
    if risky_services:
        print("REVIEW NEEDED -- services with multiple overview records "
              "that have DIFFERING field-category tags (narrowing the "
              "penalty could change ranking between them):")
        for s in risky_services:
            print(f"  - {s}")
    else:
        print("No OTHER service has multiple overview records with "
              "differing field-category tags. Narrowing the penalty for "
              "topic == 'overview' chunks should be safe: it can only "
              "ever remove an undue penalty from a single overview record "
              "competing against non-overview (or field-less) records, "
              "the same situation as our qa_74570f2b4b9f case.")
    print("=" * 70)


if __name__ == "__main__":
    main()
