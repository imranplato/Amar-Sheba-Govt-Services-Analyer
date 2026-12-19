# -*- coding: utf-8 -*-
"""
Applies the SSC/HSC cross-level ranking fix directly to
app/generation/direct.py by editing the file's text in place.

Run this from the govt-rag project root:

    python3 apply_level_fix2.py

This version matches only on plain ASCII lines (never on the Bengali
regex text), so it can't be thrown off by any encoding quirk when the
script itself was typed/pasted into a terminal.

SAFE and IDEMPOTENT:
- If the fix is already applied, it says so and changes nothing.
- If an anchor line isn't found exactly once, it stops and prints
  exactly what it found -- it never guesses or partially edits.
"""

import pathlib
import sys

PATH = pathlib.Path("app/generation/direct.py")

FIELD_LINE = '_FIELD_CATEGORIES = {'

LEVEL_BLOCK = [
    '# Certificate/exam "level" categories. These are a subset of',
    '# _ITEM_CATEGORIES. When a query names exactly one level (e.g. "SSC"),',
    '# a candidate record whose heading ALSO names a different level (e.g.',
    '# a record that compares SSC against HSC) is a cross-level record,',
    '# not a clean single-level match -- even though it still contains the',
    '# asked-about level keyword. _overlap_score penalizes that extra,',
    '# unasked-for level so a clean single-level record is not tied/beaten',
    '# by a cross-level "mismatch" record that happens to have more raw',
    '# word overlap.',
    '_LEVEL_CATEGORIES = {"psc", "jsc", "ssc", "hsc"}',
    '',
    '',
]

SCORE_LINE = '        score += 3 * len(shared)'
RETURN_LINE = '    return score'

PENALTY_BLOCK = [
    '        # Cross-level penalty (see _LEVEL_CATEGORIES above). Only',
    '        # applies when the query itself names a specific level, so a',
    '        # query with no level at all (e.g. a generic "documents"',
    '        # question) is unaffected.',
    '        if query_categories & _LEVEL_CATEGORIES:',
    '            extra_levels = (',
    '                heading_categories',
    '                - query_categories',
    '            ) & _LEVEL_CATEGORIES',
    '',
    '            score -= 4 * len(extra_levels)',
    '',
]


def main():
    if not PATH.exists():
        print(f"ERROR: {PATH} not found. Run this from the govt-rag "
              f"project root (the folder containing 'app/').")
        sys.exit(1)

    text = PATH.read_text(encoding="utf-8")

    if "_LEVEL_CATEGORIES" in text:
        print("Already applied: '_LEVEL_CATEGORIES' is already present "
              "in app/generation/direct.py. No changes made.")
        sys.exit(0)

    ends_with_newline = text.endswith("\n")
    lines = text.split("\n")

    field_idx = [i for i, l in enumerate(lines) if l == FIELD_LINE]
    score_idx = [i for i, l in enumerate(lines) if l == SCORE_LINE]

    if len(field_idx) != 1:
        print(f"ERROR: expected exactly one line {FIELD_LINE!r}, "
              f"found {len(field_idx)}.")
        sys.exit(1)

    if len(score_idx) != 1:
        print(f"ERROR: expected exactly one line {SCORE_LINE!r}, "
              f"found {len(score_idx)}.")
        sys.exit(1)

    si = score_idx[0]

    if not (lines[si + 1] == "" and lines[si + 2] == RETURN_LINE):
        print("ERROR: the two lines after the score line are not what "
              "was expected.")
        print(f"  line after score (expected blank): {lines[si + 1]!r}")
        print(f"  line after that (expected {RETURN_LINE!r}): "
              f"{lines[si + 2]!r}")
        sys.exit(1)

    new_lines = (
        lines[: si + 2]
        + PENALTY_BLOCK
        + lines[si + 2 :]
    )

    field_idx2 = [i for i, l in enumerate(new_lines) if l == FIELD_LINE]
    if len(field_idx2) != 1:
        print("ERROR: lost track of the _FIELD_CATEGORIES line after "
              "the first insertion. Aborting without writing anything.")
        sys.exit(1)

    fi = field_idx2[0]

    final_lines = (
        new_lines[:fi]
        + LEVEL_BLOCK
        + new_lines[fi:]
    )

    new_text = "\n".join(final_lines)
    if ends_with_newline and not new_text.endswith("\n"):
        new_text += "\n"

    PATH.write_text(new_text, encoding="utf-8")

    print("Success: applied the SSC/HSC cross-level fix to "
          f"{PATH}.")
    print(f"  lines before: {len(lines)}")
    print(f"  lines after:  {len(final_lines)}")


if __name__ == "__main__":
    main()
