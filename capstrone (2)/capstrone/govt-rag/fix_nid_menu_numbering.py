# -*- coding: utf-8 -*-
"""
Fixes the NID menu's numbering: items were joined with a blank line
("\\n\\n") between each, which makes most markdown renderers treat
every single numbered line as the start of a NEW list (since a blank
line ends a list), so every item displayed as "1." instead of
incrementing 1, 2, 3, ... Fix: join with a single newline so the
renderer sees one continuous ordered list, with a blank line only
between the header and the list.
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


backup(DIRECT_PY, "nid_menu_numbering")

with open(DIRECT_PY, encoding="utf-8") as f:
    src = f.read()

old_fn = '''def _format_nid_menu(language):
    lang_key = "bn" if language == "bn" else "en"
    header = _NID_MENU_HEADER[lang_key]
    items = _NID_MENU_ITEMS[lang_key]
    numbered = "\\n\\n".join(f"{i}. {item}" for i, item in enumerate(items, start=1))
    return f"**{header}**\\n\\n{numbered}"'''

new_fn = '''def _format_nid_menu(language):
    lang_key = "bn" if language == "bn" else "en"
    header = _NID_MENU_HEADER[lang_key]
    items = _NID_MENU_ITEMS[lang_key]
    numbered = "\\n".join(f"{i}. {item}" for i, item in enumerate(items, start=1))
    return f"**{header}**\\n\\n{numbered}"'''

src = safe_replace(src, old_fn, new_fn)

with open(DIRECT_PY, "w", encoding="utf-8") as f:
    f.write(src)

print("Patched", DIRECT_PY, "-- NID menu items now join with a single newline so numbering increments correctly.")