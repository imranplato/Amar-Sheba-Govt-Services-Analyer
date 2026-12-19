# -*- coding: utf-8 -*-
"""
Fixes the real root cause of the "certificate correction" mismatch,
confirmed with ground-truth numbers from your own terminal:

    query: "what is the complete process for correcting an education
            certificate"
    qa_74570f2b4b9f (our merged overview record): raw overlap=5,
        +3 shared "documents" category bonus, -4 "own_name" extra
        penalty => final score 4
    eduboard_2d2d8e642dc8 (wrong passport-related record): raw
        overlap=2, +3 shared "documents" bonus, no penalty
        => final score 5

Without the undeserved -4, our record would score 8 and correctly win
(8 vs 5). The -4 happens because qa_74570f2b4b9f's own heading/question
text ("...correcting a name or details...") mentions "name", tagging
its heading with the "own_name" field category -- a category the
generic query never asked about, so _overlap_score treats it as an
unwanted "extra" category and penalizes it.

An earlier attempt to fix this by exempting every chunk with
topic == "overview" was checked against the full dataset and found to
be UNSAFE: topic == "overview" turned out to be the default tag on
hundreds of field-specific records (own_name/father_name/mother_name/
date_of_birth) across at least two services (education certificates,
land development tax "online_gd"), so that fix would have erased the
penalty that correctly ranks those records too.

This fix is deliberately much narrower: it ONLY exempts chunks that are
EXPLICITLY flagged "is_general_overview": true in the data (a flag
this script also adds, to exactly one record: qa_74570f2b4b9f). No
other record is affected, by design -- there is no inference from
"topic" or any other broad attribute, just an explicit per-record
opt-in. The exemption only removes FIELD-category ("extra") penalties
(own_name/father_name/mother_name/date_of_birth); LEVEL-category
penalties (SSC vs HSC mismatch -- an earlier, different, already-fixed
bug) are completely untouched, so a general-overview answer for the
wrong exam level is still correctly penalized.

This script does TWO things, both safe and idempotent:

  1. Adds "is_general_overview": true to qa_74570f2b4b9f in
     data/processed/kb_chunks_all.json (and ONLY that record).
  2. Patches _overlap_score() in app/generation/direct.py to honor
     that flag.

Run from the govt-rag project root:

    python3 apply_overview_exemption_fix.py

SAFE and IDEMPOTENT. Makes a backup of kb_chunks_all.json before
writing to it (kb_chunks_all.pre_overview_flag_backup.json), if it
doesn't already exist.
"""

import json
import pathlib
import sys

KB_PATH = pathlib.Path("data/processed/kb_chunks_all.json")
KB_BACKUP_PATH = pathlib.Path("data/processed/kb_chunks_all.pre_overview_flag_backup.json")
DIRECT_PATH = pathlib.Path("app/generation/direct.py")

TARGET_CHUNK_ID = "qa_74570f2b4b9f"

OLD_BLOCK = '''def _overlap_score(
    query_tokens,
    chunk,
    language,
    query_categories=None,
):
    """
    Lightweight deterministic score used only to order already retrieved
    evidence. It does NOT perform a new semantic search.
    """

    heading = _heading(
        chunk,
        language,
    ).lower()

    heading_tokens = (
        set(_WORD.findall(heading))
        - _STOPWORDS
    )

    score = len(
        query_tokens & heading_tokens
    )

    if query_categories:
        heading_categories = _detect_item_categories(
            heading
        )

        shared = (
            query_categories
            & heading_categories
        )

        score += 3 * len(shared)

        # Penalize any category the candidate heading introduces that
        # the query itself did not ask about (a different level, a
        # different family member, a different item type, etc). This
        # is what stops a broader/cross-category record from tying
        # with -- or beating on raw word overlap -- a record that
        # matches the query's categories exactly. It also means a
        # fully generic question (no specific level/field mentioned)
        # prefers an equally generic record over one that commits to
        # an unasked-for specific level or field.
        extra = (
            heading_categories
            - query_categories
        )

        score -= 4 * len(extra)

    return score'''

NEW_BLOCK = '''def _overlap_score(
    query_tokens,
    chunk,
    language,
    query_categories=None,
):
    """
    Lightweight deterministic score used only to order already retrieved
    evidence. It does NOT perform a new semantic search.
    """

    heading = _heading(
        chunk,
        language,
    ).lower()

    heading_tokens = (
        set(_WORD.findall(heading))
        - _STOPWORDS
    )

    score = len(
        query_tokens & heading_tokens
    )

    if query_categories:
        heading_categories = _detect_item_categories(
            heading
        )

        shared = (
            query_categories
            & heading_categories
        )

        score += 3 * len(shared)

        # Penalize any category the candidate heading introduces that
        # the query itself did not ask about (a different level, a
        # different family member, a different item type, etc). This
        # is what stops a broader/cross-category record from tying
        # with -- or beating on raw word overlap -- a record that
        # matches the query's categories exactly. It also means a
        # fully generic question (no specific level/field mentioned)
        # prefers an equally generic record over one that commits to
        # an unasked-for specific level or field.
        extra = (
            heading_categories
            - query_categories
        )

        # v2 fix: a chunk explicitly flagged is_general_overview answers
        # EVERY field/detail for its topic, so its own heading text
        # understandably names specific fields (e.g. "a name or
        # details"). That should not count against it as an
        # "unasked-for" category when the query itself names no
        # specific field -- that is exactly when a general overview
        # answer should win. Only FIELD categories are exempted here;
        # LEVEL categories (SSC vs HSC, etc) are untouched, so a
        # general overview answer for the wrong exam level is still
        # correctly penalized.
        if chunk.get("is_general_overview"):
            extra = extra - set(_FIELD_CATEGORIES.keys())

        score -= 4 * len(extra)

    return score'''


def patch_data():
    if not KB_PATH.exists():
        print(f"ERROR: {KB_PATH} not found. Run this from the govt-rag "
              f"project root.")
        sys.exit(1)

    raw = KB_PATH.read_text(encoding="utf-8")
    data = json.loads(raw)

    chunks = data if isinstance(data, list) else data.get("chunks", data.get("data"))
    if chunks is None:
        print("ERROR: could not find a list of chunks in "
              f"{KB_PATH} (unexpected JSON shape). Nothing changed.")
        sys.exit(1)

    matches = [c for c in chunks if c.get("chunk_id") == TARGET_CHUNK_ID]
    if len(matches) != 1:
        print(f"ERROR: expected exactly one chunk with chunk_id == "
              f"{TARGET_CHUNK_ID!r}, found {len(matches)}. Nothing changed.")
        sys.exit(1)

    target = matches[0]

    if target.get("is_general_overview") is True:
        print(f"Already applied: {TARGET_CHUNK_ID} already has "
              f"is_general_overview=true. No data changes made.")
        return False

    if not KB_BACKUP_PATH.exists():
        KB_BACKUP_PATH.write_text(raw, encoding="utf-8")
        print(f"Backup of the pre-fix file saved to {KB_BACKUP_PATH}.")

    target["is_general_overview"] = True

    KB_PATH.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"Success: added is_general_overview=true to {TARGET_CHUNK_ID} "
          f"in {KB_PATH}.")
    return True


def patch_code():
    if not DIRECT_PATH.exists():
        print(f"ERROR: {DIRECT_PATH} not found. Run this from the govt-rag "
              f"project root.")
        sys.exit(1)

    text = DIRECT_PATH.read_text(encoding="utf-8")

    if "v2 fix: a chunk explicitly flagged is_general_overview" in text:
        print("Already applied: the is_general_overview exemption is "
              f"already present in {DIRECT_PATH}. No code changes made.")
        return False

    count = text.count(OLD_BLOCK)
    if count != 1:
        print(f"ERROR: expected the exact _overlap_score() block once in "
              f"{DIRECT_PATH}, found it {count} time(s). Nothing changed. "
              f"Paste this output back so the fix can be adjusted to match "
              f"your actual file.")
        sys.exit(1)

    updated = text.replace(OLD_BLOCK, NEW_BLOCK, 1)
    DIRECT_PATH.write_text(updated, encoding="utf-8")
    print(f"Success: patched _overlap_score() in {DIRECT_PATH} to honor "
          f"the is_general_overview flag.")
    return True


def main():
    patch_data()
    patch_code()
    print()
    print("Done. qa_74570f2b4b9f is now flagged is_general_overview=true, "
          "and _overlap_score() no longer penalizes that one flagged "
          "record for mentioning field names (name/father's name/etc) in "
          "its own heading when the query itself didn't ask about a "
          "specific field. No other record in the dataset is affected.")


if __name__ == "__main__":
    main()
