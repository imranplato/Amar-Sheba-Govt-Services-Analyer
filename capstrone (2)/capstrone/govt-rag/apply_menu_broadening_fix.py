# -*- coding: utf-8 -*-
"""
Broadens the existing certificate-correction disambiguation menu
(the "which field is wrong?" list, currently in
app/generation/direct.py) per the feature request: it should also
fire for a FULLY generic "I want to correct my certificate" question
(no exam level named at all, not just "level named but no field"),
and it should offer more options -- complete process, documents
needed, fee for correction -- not just the 5 field options.

It should NOT fire when the user explicitly asks for the process
("tell me the process") -- that already says what the user wants, so
retrieval should try to answer directly instead of showing a menu.
"documents" and "fee" queries already get their own specific intent
(not "overview"/"correction"), so the existing intent check already
skips the menu for them; "process" queries currently fall into the
generic "overview" intent (same bucket as a query with no signal at
all), so a new explicit keyword check tells them apart.

IMPORTANT ENCODING NOTE: this script deliberately does NOT try to
exact-match any of the existing Bangla menu text as one long literal
string. An earlier version of this fix failed in sandbox testing
because "য়" can be encoded two different ways (a single precomposed
codepoint U+09DF, or the decomposed sequence U+09AF + U+09BC) that
render identically but don't byte-match -- and the real file uses the
decomposed form in "মায়ের". To avoid ANY risk of that mismatch, every
edit below is anchored on short, pure-ASCII strings (dict/function
syntax, never the Bangla words themselves), and new Bangla text is
only ever inserted, never matched against.

This script makes FOUR small, independently-anchored edits to
app/generation/direct.py:

  A. Inserts 3 new Bangla menu items just before the bn list's
     closing bracket (anchored on '\\n    ],\\n    "en": [').
  B. Inserts 3 new English menu items just before the en list's
     closing bracket (anchored on the exact, pure-ASCII last
     existing English item's line).
  C. Replaces _format_field_menu's body (pure ASCII/Python, no
     Bangla) so level=None no longer crashes on level.upper().
  D. Replaces _is_ambiguous_correction_query's body (pure ASCII/
     Python, no Bangla) to broaden the trigger condition, and adds
     the new _EXPLICIT_PROCESS_PATTERN / _GENERIC_CORRECTION_INTENTS
     module-level constants just above it.
  E. Updates the call site (the "2b. Ambiguous correction query"
     block) so `level` can be None.

Run from the govt-rag project root:

    python3 apply_menu_broadening_fix.py

SAFE and IDEMPOTENT. Reuses the existing direct.py backup file if
present, otherwise makes a new one
(app/generation/direct.pre_menu_broadening_backup.py).
"""

import pathlib
import sys

PATH = pathlib.Path("app/generation/direct.py")
BACKUP_PATH = pathlib.Path("app/generation/direct.pre_menu_broadening_backup.py")

MARKER = "_EXPLICIT_PROCESS_PATTERN"

# --- Edit A: insert new bn menu items --------------------------------
BN_TAIL_ANCHOR = '\n    ],\n    "en": ['
# Written as literal Bangla characters (not \u escape codes) -- a
# manual escape-code transcription of these same three lines was
# tried first and introduced two typos (see the fix's commit notes),
# so literal text is used here deliberately; it has already been
# confirmed safe from the transport-layer \u-escape auto-decoding
# issue described in this project's own investigation notes, since
# that issue is specific to literal backslash-u text, not real
# Unicode characters.
BN_NEW_ITEMS = (
    "\n        \"সম্পূর্ণ সংশোধন প্রক্রিয়া জানতে চাই\",\n"
    "        \"সংশোধনের জন্য কী কী ডকুমেন্ট/কাগজপত্র প্রয়োজন তা জানতে চাই\",\n"
    "        \"সংশোধনের ফি কত তা জানতে চাই\","
)

# --- Edit B: insert new en menu items --------------------------------
EN_TAIL_ANCHOR = (
    '"Your roll number, registration number, or exam year is incorrect",\n'
    '    ],\n'
    '}'
)
EN_TAIL_REPLACEMENT = (
    '"Your roll number, registration number, or exam year is incorrect",\n'
    '        "I want the complete correction process",\n'
    '        "I want to know the documents needed for correction",\n'
    '        "I want to know the fee for correction",\n'
    '    ],\n'
    '}'
)

# --- Edit C: _format_field_menu body (pure ASCII) ---------------------
OLD_FORMAT_FIELD_MENU = '''def _format_field_menu(level, language):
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
    )'''

NEW_FORMAT_FIELD_MENU = '''_GENERIC_FIELD_MENU_HEADER = {
    "bn": "আপনার সার্টিফিকেট/সনদে ঠিক কোন তথ্যটি ভুল, তা নির্দিষ্ট করে আবার জিজ্ঞাসা করুন:",
    "en": "Please tell me specifically what is wrong on your certificate, and ask again naming it:",
}


def _format_field_menu(level, language):
    """
    Build the short "which field is wrong?" menu shown for an
    ambiguous certificate-correction question.

    v2: level may be None when the query named no specific exam
    level (PSC/JSC/SSC/HSC) at all -- a fully generic "I want to
    correct my certificate" question. A separate, level-free header
    (_GENERIC_FIELD_MENU_HEADER) is used in that case instead of the
    {level}-substituted template, which already ends in the word
    "certificate" -- reusing it with a generic "certificate"
    placeholder would read "your certificate certificate".
    """

    key = "bn" if language == "bn" else "en"

    if level is None:
        header = _GENERIC_FIELD_MENU_HEADER[key]
    else:
        level_name = _LEVEL_DISPLAY[key].get(
            level,
            level.upper(),
        )

        header = _FIELD_MENU_HEADER[key].format(
            level=level_name
        )'''

# --- Edit D: _is_ambiguous_correction_query body (pure ASCII) ----------
OLD_IS_AMBIGUOUS = '''def _is_ambiguous_correction_query(query_analysis):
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

    return len(level_cats) == 1 and not field_cats'''

NEW_IS_AMBIGUOUS = '''# v2: an explicit mention of "process"/"procedure"/"steps" (or the
# Bangla equivalents) means the user IS asking a specific question --
# give them the real answer (retrieval, possibly abstaining) instead
# of the menu, even though intent detection currently classifies this
# as the generic "overview" intent, same bucket as a query with no
# signal at all. Only a query with NEITHER a specific field NOR an
# explicit ask like this is truly ambiguous.
# "য়" below is "য" (ya) + "়" (nukta) matched either as the single
# precomposed codepoint U+09DF or as that decomposed two-codepoint
# sequence -- both render identically as "য়" but don't byte-match each
# other, and this codebase has been observed using both forms in
# different places (see this fix's own investigation notes).
_BN_YYA = "(?:য়|য়)"
_EXPLICIT_PROCESS_PATTERN = re.compile(
    r"\\bprocess\\b|\\bprocedure\\b|\\bsteps?\\b"
    r"|প্রক্রি" + _BN_YYA + r"া|পদ্ধতি|ধাপ",
    re.IGNORECASE,
)

# v2: queries with these intents are still "generic" for menu
# purposes -- they say *something* about correction/overview but,
# unlike "documents" or "fees" (which already have their own
# specific intents and are answered directly), don't pin down what's
# actually wrong.
_GENERIC_CORRECTION_INTENTS = {None, "", "overview", "correction"}


def _is_ambiguous_correction_query(query_analysis):
    """
    True when the query is about certificate correction but doesn't
    name a specific field (own/father's/mother's name, date of
    birth) and doesn't explicitly ask for the process -- i.e. we
    genuinely don't know what's wrong on the certificate. This
    covers two cases:
      - a level is named (PSC/JSC/SSC/HSC) with no field and no
        specific intent -- e.g. "my SSC certificate has an error"
      - no level is named at all, and the query is only broadly
        about certificate correction with no other signal -- e.g.
        "correct my certificate"
    An explicit "process"/"procedure"/"steps" ask (or, separately, an
    explicit documents/fee ask, already covered by the intent check
    above) bypasses the menu even with no level named, since the
    user has already told us what they want.
    """

    if query_analysis.likely_services != ["education_certificate_correction"]:
        return False

    if query_analysis.intent not in _GENERIC_CORRECTION_INTENTS:
        return False

    raw_query = query_analysis.raw_query or ""

    if _EXPLICIT_PROCESS_PATTERN.search(raw_query):
        return False

    cats = _detect_item_categories(raw_query)

    level_cats = cats & _LEVEL_CATEGORIES
    field_cats = cats & set(_FIELD_CATEGORIES.keys())

    return len(level_cats) <= 1 and not field_cats'''

# --- Edit E: call site (pure ASCII) ------------------------------------
OLD_CALL_SITE = '''    # ---------------------------------------------------------------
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
        }'''

NEW_CALL_SITE = '''    # ---------------------------------------------------------------
    # 2b. Ambiguous correction query (level and/or field not named,
    # and no explicit process ask -- see _is_ambiguous_correction_query)
    # ---------------------------------------------------------------

    if _is_ambiguous_correction_query(query_analysis):

        level_cats = (
            _detect_item_categories(
                query_analysis.raw_query or ""
            )
            & _LEVEL_CATEGORIES
        )

        level = next(iter(level_cats)) if level_cats else None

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
        }'''


def main():
    if not PATH.exists():
        print(f"ERROR: {PATH} not found. Run this from the govt-rag "
              f"project root.")
        sys.exit(1)

    text = PATH.read_text(encoding="utf-8")

    if MARKER in text:
        print("Already applied: direct.py already has the broadened "
              "menu logic. No changes made.")
        sys.exit(0)

    checks = [
        ("Edit A anchor (bn list tail)", BN_TAIL_ANCHOR),
        ("Edit B anchor (en list tail)", EN_TAIL_ANCHOR),
        ("Edit C block (_format_field_menu)", OLD_FORMAT_FIELD_MENU),
        ("Edit D block (_is_ambiguous_correction_query)", OLD_IS_AMBIGUOUS),
        ("Edit E block (call site)", OLD_CALL_SITE),
    ]
    for name, needle in checks:
        count = text.count(needle)
        if count != 1:
            print(f"ERROR: expected {name} exactly once in {PATH}, "
                  f"found it {count} time(s). Nothing changed. Paste "
                  f"this output back so the fix can be adjusted to "
                  f"match your actual file.")
            sys.exit(1)

    if not BACKUP_PATH.exists():
        BACKUP_PATH.write_text(text, encoding="utf-8")
        print(f"Backup of the pre-fix file saved to {BACKUP_PATH}.")

    updated = text
    # Edit A: insert new bn items right before the bn list's closing bracket.
    updated = updated.replace(BN_TAIL_ANCHOR, BN_NEW_ITEMS + BN_TAIL_ANCHOR, 1)
    # Edit B: insert new en items right before the en list's closing bracket.
    updated = updated.replace(EN_TAIL_ANCHOR, EN_TAIL_REPLACEMENT, 1)
    # Edit C, D, E: pure-ASCII function-body replacements.
    updated = updated.replace(OLD_FORMAT_FIELD_MENU, NEW_FORMAT_FIELD_MENU, 1)
    updated = updated.replace(OLD_IS_AMBIGUOUS, NEW_IS_AMBIGUOUS, 1)
    updated = updated.replace(OLD_CALL_SITE, NEW_CALL_SITE, 1)

    PATH.write_text(updated, encoding="utf-8")

    print(f"Success: broadened the certificate-correction menu in {PATH}.")
    print()
    print("What changed:")
    print("  - The menu now also fires for a fully generic certificate-")
    print("    correction question with NO level named at all (not just")
    print("    'level named, no field named').")
    print("  - The menu now has 8 options instead of 5: complete process,")
    print("    documents needed, and fee for correction were added,")
    print("    in both Bangla and English.")
    print("  - A query that explicitly says 'process'/'procedure'/'steps'")
    print("    (or the Bangla equivalents) bypasses the menu -- it falls")
    print("    through to retrieval instead, since the user already said")
    print("    what they want.")
    print()
    print("NOTE: queries that explicitly ask for 'the process' (e.g. 'tell")
    print("me the process') now correctly bypass the menu, but some exact")
    print("phrasings of that question still fail at the RETRIEVAL stage")
    print("(a separate, already-diagnosed BM25 length-normalization bug --")
    print("not fixed by this script). Those will currently fall through to")
    print("whatever the retriever's next-best (wrong) answer is, same as")
    print("before this fix. That needs its own follow-up fix.")


if __name__ == "__main__":
    main()
