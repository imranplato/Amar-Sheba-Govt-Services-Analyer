# -*- coding: utf-8 -*-
"""
Generalizes the cross-level penalty in app/generation/direct.py's
_overlap_score into a cross-CATEGORY penalty (covers both certificate
levels AND fields like father/mother/own name).

Why: the level-only penalty fixed "SSC father's name" wrongly showing
HSC-vs-SSC mismatch content. But a fully generic question with no
field named at all -- "my SSC certificate is incorrect, what should
I do?" -- was still wrongly matching the MOTHER'S-NAME-specific
record, because that field mismatch was never penalized, only level
mismatches were. This broadens the same penalty to any unasked-for
category (level OR field), so a generic record is preferred over an
unasked-for-specific one, and a father-asked record is penalized for
drifting into a mother-specific one, etc.

Run this from the govt-rag project root, AFTER apply_level_fix2.py
has already been applied:

    python3 apply_general_category_fix.py

SAFE and IDEMPOTENT:
- If already applied, says so and changes nothing.
- If the expected block isn't found exactly once, stops and prints
  what it found -- never partially edits.
"""

import pathlib
import sys

PATH = pathlib.Path("app/generation/direct.py")

OLD_BLOCK = '''        score += 3 * len(shared)

        # Cross-level penalty (see _LEVEL_CATEGORIES above). Only
        # applies when the query itself names a specific level, so a
        # query with no level at all (e.g. a generic "documents"
        # question) is unaffected.
        if query_categories & _LEVEL_CATEGORIES:
            extra_levels = (
                heading_categories
                - query_categories
            ) & _LEVEL_CATEGORIES

            score -= 4 * len(extra_levels)

    return score'''

NEW_BLOCK = '''        score += 3 * len(shared)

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


def main():
    if not PATH.exists():
        print(f"ERROR: {PATH} not found. Run this from the govt-rag "
              f"project root (the folder containing 'app/').")
        sys.exit(1)

    text = PATH.read_text(encoding="utf-8")

    if "Penalize any category the candidate heading introduces" in text:
        print("Already applied: the generalized category penalty is "
              "already present in app/generation/direct.py. No changes "
              "made.")
        sys.exit(0)

    if "_LEVEL_CATEGORIES" not in text:
        print("ERROR: '_LEVEL_CATEGORIES' not found at all. Run "
              "apply_level_fix2.py FIRST, then run this script.")
        sys.exit(1)

    count = text.count(OLD_BLOCK)
    if count != 1:
        print(f"ERROR: expected the exact cross-level-penalty block "
              f"once, found it {count} time(s).")
        print("Nothing was changed. Paste this output back so the fix "
              "can be adjusted to match your actual file.")
        sys.exit(1)

    updated = text.replace(OLD_BLOCK, NEW_BLOCK, 1)
    PATH.write_text(updated, encoding="utf-8")

    print("Success: generalized the category penalty in "
          f"{PATH}.")


if __name__ == "__main__":
    main()
