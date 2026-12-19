"""
Fixes two driving_license service-detection gaps in query_understanding.py:

1. SERVICE_KEYWORDS["driving_license"] has no plural form of
   "driving license"/"driving licence", and _kw_pattern's right-side
   boundary check (?!{WORD_CHAR}) requires a non-word char immediately
   after the keyword -- so "driving licenses" (plural) never matches
   "driving license", even though it obviously should. Confirmed via
   diagnostic: "I want to know the difference between professional and
   non-professional driving licenses" -- one of the 16 official menu
   items, verbatim -- fails to resolve to driving_license at all.

2. Queries that ask about the driving TEST/exam specifically (e.g.
   "reschedule my driving test exam date") may never say "license" at
   all, so no existing keyword matches. Adding "driving test" as its
   own keyword covers this common phrasing.

This only adds new keyword strings to the existing list -- it does not
change _has_any/_kw_pattern, which are shared by all 9 services.
"""

import shutil

QU_PY = "app/retrieval/query_understanding.py"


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


backup(QU_PY, "driving_license_keyword_gaps")

with open(QU_PY, encoding="utf-8") as f:
    src = f.read()

old = '''    "driving_license": [
        "driving license", "driving licence", "ড্রাইভিং লাইসেন্স", "brta", "বিআরটিএ",
        "learner license", "লার্নার", "bsp", "smart card driving", "dl application",
        "driving licen", "gari chalanor license",
        "ড্রাইভিং license", "ড্রাইভিং licence", "driving লাইসেন্স",
    ],'''

new = '''    "driving_license": [
        "driving license", "driving licence", "ড্রাইভিং লাইসেন্স", "brta", "বিআরটিএ",
        "learner license", "লার্নার", "bsp", "smart card driving", "dl application",
        "driving licen", "gari chalanor license",
        "ড্রাইভিং license", "ড্রাইভিং licence", "driving লাইসেন্স",
        "driving licenses", "driving licences", "driving test",
    ],'''

src = safe_replace(src, old, new)

with open(QU_PY, "w", encoding="utf-8") as f:
    f.write(src)

print("Patched", QU_PY)
print("Done. driving_license now matches plural 'driving licenses/licences' and bare 'driving test' phrasing.")