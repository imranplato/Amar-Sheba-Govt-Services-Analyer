# -*- coding: utf-8 -*-
"""
Fixes a false-positive bug in app/generation/direct.py's category
regexes: short Bengali words like মা ("ma"/mother) and দাখিল ("dakhil") had no
leading word-boundary protection, so they matched as SUBSTRINGS
embedded inside unrelated words -- most importantly মা inside আমার
("amar" = "my"), which is one of the most common Bengali words.

This meant almost any Bengali query using "আমার" (my) got a false
mother_name category match, which blocked the new ambiguous-query
menu from firing for Bengali input (it only fires when NO field
category is detected).

Fix: add a negative lookbehind (?<![ঀ-৿]) before each
Bengali alternative in _ITEM_CATEGORIES and _FIELD_CATEGORIES, so a
match is only allowed when no Bengali character immediately precedes
it. This is the same leading-boundary technique already used in
app/retrieval/query_understanding.py for exactly this class of bug
(the দাখিল/দাখিলা collision fix).

Run from the govt-rag project root, AFTER apply_level_fix2.py,
apply_general_category_fix.py, and apply_field_menu.py have all
already been applied:

    python3 apply_bengali_boundary_fix.py

SAFE and IDEMPOTENT.
"""

import pathlib
import sys

PATH = pathlib.Path("app/generation/direct.py")

OLD_ITEM = '''_ITEM_CATEGORIES = {
    "psc": re.compile(
        r"পিএসসি|\\bpsc\\b",
        re.IGNORECASE,
    ),

    "jsc": re.compile(
        r"জেএসসি|\\bjsc\\b|\\bjdc\\b",
        re.IGNORECASE,
    ),

    "ssc": re.compile(
        r"এসএসসি|দাখিল|\\bssc\\b|\\bdakhil\\b",
        re.IGNORECASE,
    ),

    "hsc": re.compile(
        r"এইচএসসি|আলিম|\\bhsc\\b|\\balim\\b",
        re.IGNORECASE,
    ),

    "vehicle": re.compile(
        r"গাড়ি|মোটরসাইকেল|মোটরবাইক|বাইক|রিকশা|ট্রাক|বাস|সিএনজি"
        r"|\\bcar\\b|\\bbike\\b|\\bmotorcycle\\b|\\bvehicle\\b|\\btruck\\b"
        r"|\\bbus\\b|\\bcng\\b",
        re.IGNORECASE,
    ),

    "electronics": re.compile(
        r"ফোন|মোবাইল|ল্যাপটপ|কম্পিউটার|ট্যাব|ক্যামেরা"
        r"|\\bphone\\b|\\bmobile\\b|\\blaptop\\b|\\bcomputer\\b|\\btablet\\b"
        r"|\\bcamera\\b",
        re.IGNORECASE,
    ),

    "valuables": re.compile(
        r"গয়না|জুয়েলারি|সোনা|টাকা|মানিব্যাগ"
        r"|\\bgold\\b|\\bjewell?ery\\b|\\bmoney\\b|\\bcash\\b|\\bwallet\\b|\\bpurse\\b",
        re.IGNORECASE,
    ),

    "documents": re.compile(
        r"সার্টিফিকেট|ডকুমেন্ট|কাগজপত্র"
        r"|\\bcertificate\\b|\\bdocuments?\\b|\\bpapers\\b",
        re.IGNORECASE,
    ),
}'''

NEW_ITEM = '''_BN_LEADING_BOUNDARY = r"(?<![\\u0980-\\u09FF])"


_ITEM_CATEGORIES = {
    "psc": re.compile(
        _BN_LEADING_BOUNDARY + r"পিএসসি|\\bpsc\\b",
        re.IGNORECASE,
    ),

    "jsc": re.compile(
        _BN_LEADING_BOUNDARY + r"জেএসসি|\\bjsc\\b|\\bjdc\\b",
        re.IGNORECASE,
    ),

    "ssc": re.compile(
        _BN_LEADING_BOUNDARY + r"(?:এসএসসি|দাখিল)|\\bssc\\b|\\bdakhil\\b",
        re.IGNORECASE,
    ),

    "hsc": re.compile(
        _BN_LEADING_BOUNDARY + r"(?:এইচএসসি|আলিম)|\\bhsc\\b|\\balim\\b",
        re.IGNORECASE,
    ),

    "vehicle": re.compile(
        _BN_LEADING_BOUNDARY
        + r"(?:গাড়ি|মোটরসাইকেল|মোটরবাইক|বাইক|রিকশা|ট্রাক|বাস|সিএনজি)"
        r"|\\bcar\\b|\\bbike\\b|\\bmotorcycle\\b|\\bvehicle\\b|\\btruck\\b"
        r"|\\bbus\\b|\\bcng\\b",
        re.IGNORECASE,
    ),

    "electronics": re.compile(
        _BN_LEADING_BOUNDARY
        + r"(?:ফোন|মোবাইল|ল্যাপটপ|কম্পিউটার|ট্যাব|ক্যামেরা)"
        r"|\\bphone\\b|\\bmobile\\b|\\blaptop\\b|\\bcomputer\\b|\\btablet\\b"
        r"|\\bcamera\\b",
        re.IGNORECASE,
    ),

    "valuables": re.compile(
        _BN_LEADING_BOUNDARY
        + r"(?:গয়না|জুয়েলারি|সোনা|টাকা|মানিব্যাগ)"
        r"|\\bgold\\b|\\bjewell?ery\\b|\\bmoney\\b|\\bcash\\b|\\bwallet\\b|\\bpurse\\b",
        re.IGNORECASE,
    ),

    "documents": re.compile(
        _BN_LEADING_BOUNDARY
        + r"(?:সার্টিফিকেট|ডকুমেন্ট|কাগজপত্র)"
        r"|\\bcertificate\\b|\\bdocuments?\\b|\\bpapers\\b",
        re.IGNORECASE,
    ),
}'''

OLD_FIELD = '''_FIELD_CATEGORIES = {
    "father_name": re.compile(
        r"বাবা(র)?|পিতা(র)?|\\bbaba(r)?\\b|\\bfather'?s?\\b",
        re.IGNORECASE,
    ),

    "mother_name": re.compile(
        r"মা(য়ের|র)?|মাতা(র)?|\\bma+(yer|r)?\\b|\\bmother'?s?\\b",
        re.IGNORECASE,
    ),

    "date_of_birth": re.compile(
        r"জন্ম\\s*তারিখ|জন্মতারিখ|\\bdob\\b|\\bdate\\s+of\\s+birth\\b"
        r"|\\bbirth\\s*date\\b",
        re.IGNORECASE,
    ),

    "own_name": re.compile(
        r"নাম|\\bname\\b|\\bnaam\\b",
        re.IGNORECASE,
    ),
}'''

NEW_FIELD = '''_FIELD_CATEGORIES = {
    "father_name": re.compile(
        _BN_LEADING_BOUNDARY + r"(?:বাবা(?:র)?|পিতা(?:র)?)"
        r"|\\bbaba(?:r)?\\b|\\bfather'?s?\\b",
        re.IGNORECASE,
    ),

    "mother_name": re.compile(
        _BN_LEADING_BOUNDARY + r"(?:মা(?:য়ের|র)?|মাতা(?:র)?)"
        r"|\\bma+(?:yer|r)?\\b|\\bmother'?s?\\b",
        re.IGNORECASE,
    ),

    "date_of_birth": re.compile(
        _BN_LEADING_BOUNDARY + r"(?:জন্ম\\s*তারিখ|জন্মতারিখ)"
        r"|\\bdob\\b|\\bdate\\s+of\\s+birth\\b"
        r"|\\bbirth\\s*date\\b",
        re.IGNORECASE,
    ),

    "own_name": re.compile(
        _BN_LEADING_BOUNDARY + r"নাম|\\bname\\b|\\bnaam\\b",
        re.IGNORECASE,
    ),
}'''


def main():
    if not PATH.exists():
        print(f"ERROR: {PATH} not found. Run this from the govt-rag "
              f"project root (the folder containing 'app/').")
        sys.exit(1)

    text = PATH.read_text(encoding="utf-8")

    if "_BN_LEADING_BOUNDARY" in text:
        print("Already applied: '_BN_LEADING_BOUNDARY' is already "
              "present in app/generation/direct.py. No changes made.")
        sys.exit(0)

    count_item = text.count(OLD_ITEM)
    count_field = text.count(OLD_FIELD)

    if count_item != 1 or count_field != 1:
        print("ERROR: could not safely apply the fix.")
        print(f"  _ITEM_CATEGORIES block found {count_item} time(s) "
              f"(expected exactly 1)")
        print(f"  _FIELD_CATEGORIES block found {count_field} time(s) "
              f"(expected exactly 1)")
        print("Nothing was changed. Paste this output back so the fix "
              "can be adjusted to match your actual file.")
        sys.exit(1)

    updated = text.replace(OLD_ITEM, NEW_ITEM, 1)
    updated = updated.replace(OLD_FIELD, NEW_FIELD, 1)

    PATH.write_text(updated, encoding="utf-8")

    print("Success: applied the Bengali leading-boundary fix to "
          f"{PATH}.")


if __name__ == "__main__":
    main()
