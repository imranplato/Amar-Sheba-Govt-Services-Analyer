# -*- coding: utf-8 -*-
"""
Applies the SSC/HSC cross-level ranking fix directly to
app/generation/direct.py by editing the file's text in place.

Run this from the govt-rag project root:

    python3 apply_level_fix.py

It is SAFE and IDEMPOTENT:
- If the fix is already applied, it says so and changes nothing.
- If the anchor text it expects to find is missing (meaning your
  direct.py has changed since this script was written), it stops
  and prints exactly what went wrong -- it never guesses or
  partially edits the file.
"""

import pathlib
import sys

PATH = pathlib.Path("app/generation/direct.py")

ANCHOR_1_OLD = '''    "documents": re.compile(
        r"সার্টিফিকেট|ডকুমেন্ট|কাগজপত্র"
        r"|\bcertificate\b|\bdocuments?\b|\bpapers\b",
        re.IGNORECASE,
    ),
}


_FIELD_CATEGORIES = {'''

ANCHOR_1_NEW = '''    "documents": re.compile(
        r"সার্টিফিকেট|ডকুমেন্ট|কাগজপত্র"
        r"|\bcertificate\b|\bdocuments?\b|\bpapers\b",
        re.IGNORECASE,
    ),
}


# Certificate/exam "level" categories. These are a subset of
# _ITEM_CATEGORIES. When a query names exactly one level (e.g. "SSC"),
# a candidate record whose heading ALSO names a different level (e.g.
# a record that compares SSC against HSC) is a cross-level record,
# not a clean single-level match -- even though it still contains the
# asked-about level keyword. _overlap_score penalizes that extra,
# unasked-for level so a clean single-level record is not tied/beaten
# by a cross-level "mismatch" record that happens to have more raw
# word overlap.
_LEVEL_CATEGORIES = {"psc", "jsc", "ssc", "hsc"}


_FIELD_CATEGORIES = {'''

ANCHOR_2_OLD = '''    if query_categories:
        heading_categories = _detect_item_categories(
            heading
        )

        shared = (
            query_categories
            & heading_categories
        )

        score += 3 * len(shared)
    return score'''

ANCHOR_2_NEW = '''    if query_categories:
        heading_categories = _detect_item_categories(
            heading
        )

        shared = (
            query_categories
            & heading_categories
        )

        score += 3 * len(shared)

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


def main():
    if not PATH.exists():
        print(f"ERROR: {PATH} not found. Run this script from the "
              f"govt-rag project root (the folder containing 'app/').")
        sys.exit(1)

    original = PATH.read_text(encoding="utf-8")

    if "_LEVEL_CATEGORIES" in original:
        print("Already applied: '_LEVEL_CATEGORIES' is already present "
              "in app/generation/direct.py. No changes made.")
        sys.exit(0)

    count_1 = original.count(ANCHOR_1_OLD)
    count_2 = original.count(ANCHOR_2_OLD)

    if count_1 != 1 or count_2 != 1:
        print("ERROR: could not safely apply the fix.")
        print(f"  anchor 1 found {count_1} time(s) (expected exactly 1)")
        print(f"  anchor 2 found {count_2} time(s) (expected exactly 1)")
        print("Nothing was changed. Paste this output back so the fix "
              "can be adjusted to match your actual file.")
        sys.exit(1)

    updated = original.replace(ANCHOR_1_OLD, ANCHOR_1_NEW, 1)
    updated = updated.replace(ANCHOR_2_OLD, ANCHOR_2_NEW, 1)

    PATH.write_text(updated, encoding="utf-8")

    print("Success: applied the SSC/HSC cross-level fix to "
          f"{PATH}.")
    print(f"  lines before: {original.count(chr(10)) + 1}")
    print(f"  lines after:  {updated.count(chr(10)) + 1}")


if __name__ == "__main__":
    main()
