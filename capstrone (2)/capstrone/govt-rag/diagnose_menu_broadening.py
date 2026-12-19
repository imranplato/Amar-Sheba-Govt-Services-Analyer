# -*- coding: utf-8 -*-
"""
Verifies the just-applied menu-broadening fix against the real
pipeline (not a sandbox mock). Runs several queries through
build_context()/run() and prints whether each one got the menu or a
direct answer, so we can confirm the new behavior end-to-end.

READ-ONLY: makes no changes to any file.

Run from the govt-rag project root:

    python3 diagnose_menu_broadening.py
"""

import sys

sys.path.insert(0, ".")

QUERIES = [
    ("fully generic EN, expect MENU (8 options)", "I want to correct my certificate"),
    ("fully generic BN, expect MENU", "আমার সার্টিফিকেট সংশোধন করতে চাই"),
    ("level only, expect MENU (SSC-specific header)", "my SSC certificate has an error"),
    ("explicit process EN, expect BYPASS (direct answer attempt)",
     "i want to correct my certificate, tell me the process."),
    ("explicit documents EN, expect BYPASS (already worked before)",
     "what documents are needed for correcting the Education Certificate?"),
    ("field named, expect BYPASS", "my father's name is wrong in my SSC certificate"),
]


def main():
    from app.pipeline import build_context, run

    print("Building pipeline context (use_settings=True) ...")
    ctx = build_context(use_settings=True)

    for desc, query in QUERIES:
        print("\n" + "=" * 70)
        print(f"[{desc}]")
        print(f"QUERY: {query!r}")
        print("=" * 70)

        result = run(query, ctx)
        answer = result.get("answer") or ""
        is_menu = "•" in answer  # the bullet char only appears in the menu
        print(f"Got menu: {is_menu}")
        print(f"intent: {result.get('intent')}  likely_services: {result.get('likely_services')}")
        print("--- answer ---")
        print(answer)


if __name__ == "__main__":
    main()
