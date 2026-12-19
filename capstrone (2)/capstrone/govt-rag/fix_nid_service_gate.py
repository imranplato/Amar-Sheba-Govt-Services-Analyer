# -*- coding: utf-8 -*-
"""
Fixes a real routing bug found by test_nid_gap_answers.py: 4 of the 23
NID topics (online_apply, status, smart_vs_regular, other_info_correction)
failed to resolve even with their representative queries, because those
phrasings don't contain any service-identifying keyword at all (no "nid",
"ভোটার", etc.), so query_understanding.analyze_query() returns
likely_services=[] for them -- an empty list, which is neither
["nid_registration"] nor ["nid_correction"], so the old strict gate
rejected them outright before even checking the (perfectly specific)
topic pattern.

Fix: accept when likely_services is EMPTY (let the topic-pattern
specificity decide, same as it already does for the topic match itself)
OR when it only contains nid_registration/nid_correction. Still REJECT
when some other specific service (e.g. driving_license) was clearly
matched -- that's the real cross-service collision this gate exists to
prevent.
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


backup(DIRECT_PY, "nid_service_gate")

with open(DIRECT_PY, encoding="utf-8") as f:
    src = f.read()

# --- Fix 1: _is_ambiguous_nid_query ---

old_ambiguous = '''def _is_ambiguous_nid_query(query_analysis):
    if list(query_analysis.likely_services) not in _NID_RELEVANT_SERVICE_SETS:
        return False
    raw_query = query_analysis.raw_query or ""
    for key in _NID_PATTERN_PRIORITY:
        if _NID_TOPIC_PATTERNS[key].search(raw_query):
            return False
    return True'''

new_ambiguous = '''def _nid_services_relevant(likely_services):
    services = set(likely_services)
    if not services:
        # No service keyword matched at all -- let the NID topic pattern
        # specificity decide instead of rejecting outright.
        return True
    return services <= {"nid_registration", "nid_correction"}


def _is_ambiguous_nid_query(query_analysis):
    if not _nid_services_relevant(query_analysis.likely_services):
        return False
    raw_query = query_analysis.raw_query or ""
    for key in _NID_PATTERN_PRIORITY:
        if _NID_TOPIC_PATTERNS[key].search(raw_query):
            return False
    return True'''

src = safe_replace(src, old_ambiguous, new_ambiguous)

# --- Fix 2: _is_nid_gap_query ---

old_gap = '''def _is_nid_gap_query(query_analysis):
    if list(query_analysis.likely_services) not in _NID_RELEVANT_SERVICE_SETS:
        return None
    raw_query = query_analysis.raw_query or ""
    for key in _NID_PATTERN_PRIORITY:
        if _NID_TOPIC_PATTERNS[key].search(raw_query):
            return key
    return None'''

new_gap = '''def _is_nid_gap_query(query_analysis):
    if not _nid_services_relevant(query_analysis.likely_services):
        return None
    raw_query = query_analysis.raw_query or ""
    for key in _NID_PATTERN_PRIORITY:
        if _NID_TOPIC_PATTERNS[key].search(raw_query):
            return key
    return None'''

src = safe_replace(src, old_gap, new_gap)

with open(DIRECT_PY, "w", encoding="utf-8") as f:
    f.write(src)

print("Patched", DIRECT_PY)
print("Both _is_ambiguous_nid_query and _is_nid_gap_query now accept an")
print("empty likely_services (no service keyword matched) instead of")
print("rejecting outright -- the topic pattern itself still has to match,")
print("so this doesn't weaken specificity, it just stops over-rejecting.")