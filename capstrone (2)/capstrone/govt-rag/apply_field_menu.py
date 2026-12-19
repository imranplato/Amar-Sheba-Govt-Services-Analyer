# -*- coding: utf-8 -*-
"""
Adds a short "which field is wrong?" menu response to
app/generation/direct.py for ambiguous education-certificate
correction questions -- e.g. "my SSC certificate is incorrect, what
should I do?" -- that name a certificate level (SSC/HSC/JSC/PSC) but
no specific field (name/father's name/mother's name/DOB/roll number).

Why: the dataset has no single "something is generically wrong, not
sure what" record -- every record is scenario-specific. Picking one
by score was guessing, and a different wrong scenario kept winning on
raw word-overlap luck. Instead of guessing, this shows the 5 common
things that could be wrong and asks the user to name the one that
applies.

Run from the govt-rag project root, AFTER apply_level_fix2.py and
apply_general_category_fix.py have already been applied:

    python3 apply_field_menu.py

SAFE and IDEMPOTENT.
"""

import pathlib
import sys

PATH = pathlib.Path("app/generation/direct.py")

HELPERS_ANCHOR = "def _prefer_intent("

HELPERS_BLOCK = '''_LEVEL_DISPLAY = {
    "bn": {
        "psc": "পিএসসি",
        "jsc": "জেএসসি",
        "ssc": "এসএসসি",
        "hsc": "এইচএসসি",
    },
    "en": {
        "psc": "PSC",
        "jsc": "JSC",
        "ssc": "SSC",
        "hsc": "HSC",
    },
}


_FIELD_MENU_HEADER = {
    "bn": "আপনার {level} সার্টিফিকেটে ঠিক কোন তথ্যটি ভুল, তা নির্দিষ্ট করে আবার জিজ্ঞাসা করুন:",
    "en": "Please tell me specifically what is wrong on your {level} certificate, and ask again naming it:",
}


_FIELD_MENU_ITEMS = {
    "bn": [
        "নিজের নাম ভুল বা বানান ভুল",
        "বাবার নাম ভুল",
        "মায়ের নাম ভুল",
        "জন্মতারিখ ভুল",
        "রোল নম্বর, রেজিস্ট্রেশন নম্বর বা পরীক্ষার সাল ভুল",
    ],
    "en": [
        "Your own name is misspelled or wrong",
        "Your father's name is incorrect",
        "Your mother's name is incorrect",
        "Your date of birth is incorrect",
        "Your roll number, registration number, or exam year is incorrect",
    ],
}


def _format_field_menu(level, language):
    """
    Build the short "which field is wrong?" menu shown for an
    ambiguous certificate-correction question.
    """

    key = "bn" if language == "bn" else "en"

    level_name = _LEVEL_DISPLAY[key].get(
        level,
        level.upper(),
    )

    header = _FIELD_MENU_HEADER[key].format(
        level=level_name
    )

    bullets = "\n\n".join(
        f"• {item}"
        for item in _FIELD_MENU_ITEMS[key]
    )

    return header + "\n\n" + bullets


def _is_ambiguous_correction_query(query_analysis):
    """
    True when the query names exactly one certificate level
    (PSC/JSC/SSC/HSC) but no specific field (own/father's/mother's
    name, date of birth), and no intent was otherwise detected --
    i.e. we genuinely don't know what's wrong on the certificate.
    """

    if query_analysis.likely_services != ["education_certificate_correction"]:
        return False

    if query_analysis.intent:
        return False

    cats = _detect_item_categories(
        query_analysis.raw_query or ""
    )

    level_cats = cats & _LEVEL_CATEGORIES
    field_cats = cats & set(_FIELD_CATEGORIES.keys())

    return len(level_cats) == 1 and not field_cats


def _prefer_intent('''

TRIGGER_ANCHOR_OLD = '''        return {
            "answer": L["no_info"],
            "grounded": False,
            "confidence": assessment.confidence,
            "citations": [],
            "citation_validation": None,
            "abstained": True,
        }

    # ---------------------------------------------------------------
    # 3. Prefer intent/entity-specific evidence
    # ---------------------------------------------------------------

    preferred_chunks = _prefer_intent('''

TRIGGER_ANCHOR_NEW = '''        return {
            "answer": L["no_info"],
            "grounded": False,
            "confidence": assessment.confidence,
            "citations": [],
            "citation_validation": None,
            "abstained": True,
        }

    # ---------------------------------------------------------------
    # 2b. Ambiguous correction query (level named, no field named)
    # ---------------------------------------------------------------

    if _is_ambiguous_correction_query(query_analysis):

        level_cats = (
            _detect_item_categories(
                query_analysis.raw_query or ""
            )
            & _LEVEL_CATEGORIES
        )

        level = next(iter(level_cats))

        return {
            "answer": _format_field_menu(
                level,
                language,
            ),
            "grounded": True,
            "confidence": assessment.confidence,
            "citations": [],
            "citation_validation": None,
            "abstained": False,
        }

    # ---------------------------------------------------------------
    # 3. Prefer intent/entity-specific evidence
    # ---------------------------------------------------------------

    preferred_chunks = _prefer_intent('''


def main():
    if not PATH.exists():
        print(f"ERROR: {PATH} not found. Run this from the govt-rag "
              f"project root (the folder containing 'app/').")
        sys.exit(1)

    text = PATH.read_text(encoding="utf-8")

    if "_is_ambiguous_correction_query" in text:
        print("Already applied: the field-menu fix is already present "
              "in app/generation/direct.py. No changes made.")
        sys.exit(0)

    if "_LEVEL_CATEGORIES" not in text:
        print("ERROR: '_LEVEL_CATEGORIES' not found. Run "
              "apply_level_fix2.py and apply_general_category_fix.py "
              "FIRST, then run this script.")
        sys.exit(1)

    count_helpers = text.count(HELPERS_ANCHOR)
    count_trigger = text.count(TRIGGER_ANCHOR_OLD)

    if count_helpers != 1 or count_trigger != 1:
        print("ERROR: could not safely apply the fix.")
        print(f"  helpers anchor found {count_helpers} time(s) "
              f"(expected exactly 1)")
        print(f"  trigger anchor found {count_trigger} time(s) "
              f"(expected exactly 1)")
        print("Nothing was changed. Paste this output back so the fix "
              "can be adjusted to match your actual file.")
        sys.exit(1)

    updated = text.replace(HELPERS_ANCHOR, HELPERS_BLOCK, 1)
    updated = updated.replace(TRIGGER_ANCHOR_OLD, TRIGGER_ANCHOR_NEW, 1)

    PATH.write_text(updated, encoding="utf-8")

    print("Success: added the ambiguous-correction field menu to "
          f"{PATH}.")


if __name__ == "__main__":
    main()
