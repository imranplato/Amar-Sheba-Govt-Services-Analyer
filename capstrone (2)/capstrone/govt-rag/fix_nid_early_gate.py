# -*- coding: utf-8 -*-
"""
Fixes the real root cause behind 4 (and likely more) NID queries getting
"I couldn't tell which government service" instead of their real answer.

answer_direct() has a "Step 1: Service ambiguity check" at the very top
of the function:

    if len(query_analysis.likely_services) != 1:
        return {... abstained=True ...}

Our NID-specific checks (_is_nid_gap_query / _is_ambiguous_nid_query) are
inserted much later in the function, right before "# 3. Prefer
intent/entity-specific evidence" -- AFTER this step-1 abstain. So any
query whose likely_services resolves to an empty list (no service
keyword matched at all -- which turned out to be common for phrasings
like "how to apply online", "minimum age and eligibility", "voting
area", "voter list" that don't contain a literal NID/voter keyword)
gets abstained before our code ever runs, no matter how specific and
correct our own topic-pattern match would have been.

Fix: add an EARLY NID check right before step 1's ambiguity check, so a
confident NID topic-pattern match (or the menu for a genuinely vague
NID query) short-circuits before the generic abstain can fire. This
does not weaken step 1 for any other service -- it only adds an early
exit specific to NID/voter queries.
"""

import shutil

DIRECT_PY = "app/generation/direct.py"


def backup(path, marker):
    import os
    folder = os.path.dirname(path)
    backup_path = os.path.join(folder, f".backup_before_{marker}" + os.path.splitext(path)[1])
    shutil.copyfile(path, backup_path)
    print(f"Backed up {path} -> {backup_path}")


def safe_replace(text, old, new, expected_count=1):
    count = text.count(old)
    if count != expected_count:
        raise SystemExit(
            f"ABORT: expected {expected_count} occurrence(s) of anchor text, "
            f"found {count}. Nothing was changed. Anchor was:\n{old[:300]}"
        )
    return text.replace(old, new, expected_count)


backup(DIRECT_PY, "nid_early_gate")

with open(DIRECT_PY, encoding="utf-8") as f:
    src = f.read()

anchor = '''    # ---------------------------------------------------------------
    # 1. Service ambiguity check
    # ---------------------------------------------------------------

    if len(
        query_analysis.likely_services
    ) != 1:'''

count = src.count(anchor)
if count != 1:
    raise SystemExit(
        f"ABORT: expected exactly 1 occurrence of the Step 1 service "
        f"ambiguity check anchor, found {count}. Nothing was changed. "
        f"The exact formatting of that block may differ from what this "
        f"script expects -- paste me `sed -n '3240,3270p' app/generation/direct.py` "
        f"so I can adjust the anchor text precisely."
    )

NEW_BLOCK = '''    # ---------------------------------------------------------------
    # 0. NID/Voter ID early check -- must run BEFORE the service
    #    ambiguity check below, because several real NID phrasings
    #    (e.g. "how to apply online", "minimum age and eligibility",
    #    "voting area", "voter list") don't contain a literal
    #    NID/voter keyword, so likely_services resolves to an empty
    #    list and would otherwise be abstained by Step 1 before this
    #    function's own NID topic-pattern matching ever runs.
    # ---------------------------------------------------------------

    _nid_gap_topic = _is_nid_gap_query(query_analysis)
    if _nid_gap_topic is not None:
        _nid_lang_key = "bn" if language == "bn" else "en"
        return {
            "answer": _NID_GAP_ANSWERS[_nid_gap_topic][_nid_lang_key],
            "grounded": True,
            "confidence": 0.8,
            "citations": [],
            "citation_validation": None,
            "abstained": False,
        }

    if _is_ambiguous_nid_query(query_analysis):
        return {
            "answer": _format_nid_menu(language),
            "grounded": True,
            "confidence": 0.5,
            "citations": [],
            "citation_validation": None,
            "abstained": False,
        }

    # ---------------------------------------------------------------
    # 1. Service ambiguity check
    # ---------------------------------------------------------------

    if len(
        query_analysis.likely_services
    ) != 1:'''

src = safe_replace(src, anchor, NEW_BLOCK)

with open(DIRECT_PY, "w", encoding="utf-8") as f:
    f.write(src)

print("Patched", DIRECT_PY)
print("NID topic/menu checks now run BEFORE the Step 1 service ambiguity")
print("abstain, so NID queries with no detected service keyword (likely_services=[])")
print("are no longer abstained before their specific answer/menu can be returned.")
print("The later NID blocks (before '# 3. Prefer intent...') are now unreachable")
print("dead code for NID queries, but are harmless to leave in place.")