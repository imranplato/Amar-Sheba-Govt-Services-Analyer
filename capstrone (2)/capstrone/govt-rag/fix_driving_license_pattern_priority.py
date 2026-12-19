"""
Fixes a pattern-priority bug: _is_driving_license_gap_query was iterating
_DRIVING_LICENSE_TOPIC_PATTERNS in dict-definition order, so broad/generic
patterns (like "test", which matches on bare "পরীক্ষা") could steal matches
from more specific topics (like "expedite") that also appear later in the
dict. Confirmed via diagnostic: a query meant for "expedite" matched both
"test" and "expedite", and "test" won purely because it's defined first.

Fix: add an explicit _DRIVING_LICENSE_PATTERN_PRIORITY list that checks
narrow/distinctive topics first and generic catch-all topics (test, time,
process) last, and make the gap-query loop iterate that list instead of
the dict's insertion order.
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
            f"found {count}. Nothing was changed. Anchor was:\n{old[:200]}"
        )
    return text.replace(old, new, expected_count)


backup(DIRECT_PY, "driving_license_pattern_priority")

with open(DIRECT_PY, encoding="utf-8") as f:
    src = f.read()

# --- Insert the priority list right before _DRIVING_LICENSE_GAP_ANSWERS ---

old_anchor = "_DRIVING_LICENSE_GAP_ANSWERS = {"
new_anchor = '''_DRIVING_LICENSE_PATTERN_PRIORITY = [
    # Narrow / distinctive topics first -- these have rare, specific
    # trigger words and should win over generic catch-all patterns.
    "expedite",
    "reschedule",
    "name_change",
    "address_update",
    "lost",
    "status",
    "category",
    "professional",
    "renewal",
    "learner",
    "eligibility",
    "documents",
    "fee",
    # Generic / broad topics last -- these match on common words like
    # "পরীক্ষা" (exam) or "প্রক্রিয়া" (process) that show up incidentally
    # across many other topics' phrasing, so they should only "win" when
    # nothing more specific matched first.
    "time",
    "test",
    "process",
]

assert set(_DRIVING_LICENSE_PATTERN_PRIORITY) == set(_DRIVING_LICENSE_TOPIC_PATTERNS), (
    "_DRIVING_LICENSE_PATTERN_PRIORITY must list exactly the same keys as "
    "_DRIVING_LICENSE_TOPIC_PATTERNS (one entry each, no more, no less)."
)


_DRIVING_LICENSE_GAP_ANSWERS = {'''

src = safe_replace(src, old_anchor, new_anchor)

# --- Make the gap-query loop use the priority order ---

old_loop = "    for key in _DRIVING_LICENSE_TOPIC_PATTERNS:"
new_loop = "    for key in _DRIVING_LICENSE_PATTERN_PRIORITY:"
src = safe_replace(src, old_loop, new_loop)

with open(DIRECT_PY, "w", encoding="utf-8") as f:
    f.write(src)

print("Patched", DIRECT_PY)
print("Done. Driving-license gap topics are now matched in priority order (narrow topics before generic ones).")