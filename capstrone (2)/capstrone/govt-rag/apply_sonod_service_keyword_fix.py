# -*- coding: utf-8 -*-
"""
Fixes a SERVICE-CLASSIFICATION bug found via diagnose_merge_retrieval.py:
"শিক্ষা সনদে নাম সংশোধনের সম্পূর্ণ প্রক্রিয়া কী?" (and any other education
question that uses সনদ -- the native Bangla word for "certificate" --
instead of সার্টিফিকেট, the English loanword) never matched
SERVICE_KEYWORDS["education_certificate_correction"] (which only listed
সার্টিফিকেট, not সনদ). With zero services matched, the generic
NID-correction fallback in analyze_query() (a name-entity + a correction
word, when no service matched) wrongly claimed the question, so it was
routed entirely to the NID sector and never reached education retrieval
at all -- the bug diagnose_merge_retrieval.py traced: likely_services
came back as ['nid_correction'], retrieval only returned a generic NID
document-list filler record, and our merged qa_74570f2b4b9f was never
even a candidate.

This is the same underlying vocabulary gap as the earlier retrieval-time
সনদ/সার্টিফিকেট fix (app/retrieval/query_understanding.py's
expand_query_for_retrieval), just hitting a different, EARLIER stage of
the pipeline (service classification happens before retrieval starts).

Fix: add "সনদ" to SERVICE_KEYWORDS["education_certificate_correction"],
so education questions using the native word are classified correctly
BEFORE the NID fallback gets a chance to misfire. Verified in an
isolated sandbox against a reconstruction of the real classification
logic: the target query now correctly maps to
['education_certificate_correction']; existing NID-correction and
land-development-tax classification is unaffected.

Run from the govt-rag project root:

    python3 apply_sonod_service_keyword_fix.py

SAFE and IDEMPOTENT.
"""

import pathlib
import sys

PATH = pathlib.Path("app/retrieval/query_understanding.py")

OLD_LINE = '        "certificate", "সার্টিফিকেট", "shongshodhon", "songshodhon",'
NEW_LINE = '        "certificate", "সার্টিফিকেট", "সনদ", "shongshodhon", "songshodhon",'


def main():
    if not PATH.exists():
        print(f"ERROR: {PATH} not found. Run this from the govt-rag "
              f"project root (the folder containing 'app/').")
        sys.exit(1)

    text = PATH.read_text(encoding="utf-8")

    if '"certificate", "সার্টিফিকেট", "সনদ"' in text:
        print("Already applied: সনদ is already in "
              "SERVICE_KEYWORDS['education_certificate_correction']. "
              "No changes made.")
        sys.exit(0)

    count = text.count(OLD_LINE)
    if count != 1:
        print(f"ERROR: expected the exact keyword line once, found it "
              f"{count} time(s).")
        print("Nothing was changed. Paste this output back so the fix "
              "can be adjusted to match your actual file.")
        sys.exit(1)

    updated = text.replace(OLD_LINE, NEW_LINE, 1)
    PATH.write_text(updated, encoding="utf-8")

    print(f"Success: added সনদ to SERVICE_KEYWORDS"
          f"['education_certificate_correction'] in {PATH}.")
    print()
    print("This fixes service misclassification for education questions "
          "that use সনদ instead of সার্টিফিকেট (e.g. the 'complete "
          "process for correcting a name on an education certificate' "
          "question, which was being wrongly routed to the NID sector).")


if __name__ == "__main__":
    main()
