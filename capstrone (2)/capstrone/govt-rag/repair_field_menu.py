# -*- coding: utf-8 -*-
"""
Repairs app/generation/direct.py after the previous apply_field_menu.py
paste got its "\n\n" escape sequences mangled into real newlines by
the terminal, breaking two string literals (a SyntaxError around
"bullets = \"").

This uses chr(10) instead of any backslash-n escape sequence, so it
can't be broken by the same kind of paste mangling again.

Run from the govt-rag project root:

    python3 repair_field_menu.py

SAFE: only touches the two broken spots, and does nothing (prints
diagnostics instead) if it can't find exactly one of each.
"""

import pathlib
import re
import sys

PATH = pathlib.Path("app/generation/direct.py")


def main():
    if not PATH.exists():
        print(f"ERROR: {PATH} not found. Run this from the govt-rag "
              f"project root (the folder containing 'app/').")
        sys.exit(1)

    text = PATH.read_text(encoding="utf-8")

    if "chr(10) + chr(10)" in text:
        print("Already repaired (chr(10) version already present). "
              "No changes made.")
        sys.exit(0)

    pattern1 = re.compile(
        r'bullets = "[\s\S]*?"\.join\(',
    )
    pattern2 = re.compile(
        r'return header \+ "[\s\S]*?"\s*\+\s*bullets',
    )

    matches1 = pattern1.findall(text)
    matches2 = pattern2.findall(text)

    if len(matches1) != 1 or len(matches2) != 1:
        print("ERROR: could not safely repair.")
        print(f"  pattern 1 ('bullets = ...join(') matches: "
              f"{len(matches1)} (expected 1)")
        for m in matches1:
            print(f"    {m!r}")
        print(f"  pattern 2 ('return header + ... + bullets') matches: "
              f"{len(matches2)} (expected 1)")
        for m in matches2:
            print(f"    {m!r}")
        print("Nothing was changed. Paste this output back.")
        sys.exit(1)

    new_text = pattern1.sub(
        'bullets = (chr(10) + chr(10)).join(',
        text,
        count=1,
    )
    new_text = pattern2.sub(
        'return header + (chr(10) + chr(10)) + bullets',
        new_text,
        count=1,
    )

    PATH.write_text(new_text, encoding="utf-8")
    print("Success: repaired the two broken string literals in "
          f"{PATH}.")


if __name__ == "__main__":
    main()
