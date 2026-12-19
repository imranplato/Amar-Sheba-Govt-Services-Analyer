# -*- coding: utf-8 -*-
"""
Fixes the 'documents' topic pattern for the NID menu: the gap allowed
between "নতুন" and "কাগজপত্র" (and between "documents" and "new") was
too narrow (25/30 chars), so a normal-length question like
"নতুন ভোটার নিবন্ধনের জন্য কী কী কাগজপত্র লাগবে" missed the match
entirely and fell through to the ambiguous menu instead of being
recognized as a specific documents-topic query.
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


backup(DIRECT_PY, "nid_documents_pattern")

with open(DIRECT_PY, encoding="utf-8") as f:
    src = f.read()

old_pattern = '''    "documents": re.compile(r"নতুন.{0,25}কাগজপত্র|কাগজপত্র.{0,25}নতুন|documents.{0,30}new|new.{0,30}documents", re.IGNORECASE),'''

new_pattern = '''    "documents": re.compile(r"নতুন.{0,60}কাগজপত্র|কাগজপত্র.{0,60}নতুন|documents.{0,60}new|new.{0,60}documents", re.IGNORECASE),'''

src = safe_replace(src, old_pattern, new_pattern)

with open(DIRECT_PY, "w", encoding="utf-8") as f:
    f.write(src)

print("Patched", DIRECT_PY, "-- widened the 'documents' pattern gap from 25/30 to 60 chars.")