# -*- coding: utf-8 -*-
"""
Small follow-up patch: make the NID menu header bold, and number the
items (1. 2. 3. ...) instead of plain bullets, for a more structured look --
matching the bold-heading style already applied to driving_license's
gap-answers.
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


backup(DIRECT_PY, "nid_menu_bold")

with open(DIRECT_PY, encoding="utf-8") as f:
    src = f.read()

old_fn = '''def _format_nid_menu(language):
    lang_key = "bn" if language == "bn" else "en"
    header = _NID_MENU_HEADER[lang_key]
    items = _NID_MENU_ITEMS[lang_key]
    bullets = "\\n\\n".join(f"\\u2022 {item}" for item in items)
    return f"{header}\\n\\n{bullets}"'''

new_fn = '''def _format_nid_menu(language):
    lang_key = "bn" if language == "bn" else "en"
    header = _NID_MENU_HEADER[lang_key]
    items = _NID_MENU_ITEMS[lang_key]
    numbered = "\\n\\n".join(f"{i}. {item}" for i, item in enumerate(items, start=1))
    return f"**{header}**\\n\\n{numbered}"'''

src = safe_replace(src, old_fn, new_fn)

with open(DIRECT_PY, "w", encoding="utf-8") as f:
    f.write(src)

print("Patched", DIRECT_PY, "-- NID menu header is now bold, items are numbered.")