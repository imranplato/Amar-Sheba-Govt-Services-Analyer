# -*- coding: utf-8 -*-
"""
Fixes a formatting bug in _format_body() (app/generation/direct.py)
found via the merged education-certificate answer: it splits stored
text into lines, then unconditionally rejoins EVERY line -- numbered
list items included -- with a blank line ("\n\n".join(formatted)).

For a long numbered list (our new 20-step + 13-step merged process),
every single step ends up isolated by a blank line from its
neighbours. Many markdown renderers treat a blank line as starting a
brand-new list, so each of these now-isolated single-item lists gets
displayed starting from "1." again, instead of continuing 1,2,3...20.
Short 2-3 step lists apparently never exposed this visibly before.

Verified with repr() on the real pipeline output: the gap between
step 1 and step 2 of the merged answer was confirmed to be the literal
two characters '\n\n', even though the stored content_en only has a
single '\n' between those steps -- so this is a backend formatting
issue, not a frontend rendering issue or a data problem.

Fix: track whether each formatted line is a numbered-list item. Join
consecutive numbered-list items with a single '\n' (one continuous
list); everything else (bullets, paragraphs, and any numbered-list
item adjacent to non-list content) keeps the existing '\n\n' spacing.
Bullets and plain paragraphs are completely unaffected.

Run from the govt-rag project root:

    python3 apply_numbered_list_spacing_fix.py

SAFE and IDEMPOTENT.
"""

import pathlib
import sys

PATH = pathlib.Path("app/generation/direct.py")

OLD_BLOCK = '''def _format_body(text: str) -> str:
    """
    Format stored text for display without changing its factual meaning.

    Rules:

    - Existing numbered lists remain numbered.
    - Existing bullet lists become clean bullets.
    - Normal multi-sentence paragraphs become bullets.
    - Single-sentence answers remain unchanged.
    - No new facts are generated.
    - No sentences are semantically rewritten.
    """

    if not text:
        return ""

    text = _clean_answer_text(text)

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    formatted = []

    for line in lines:

        # -----------------------------------------------------------
        # Existing numbered lists
        # -----------------------------------------------------------

        if re.match(
            r"^(?:\d+|[\u09E6-\u09EF]+)[.)]\s+",
            line,
        ):
            formatted.append(line)
            continue

        # -----------------------------------------------------------
        # Existing bullet lists
        # -----------------------------------------------------------

        if re.match(
            r"^[-*•]\s+",
            line,
        ):
            formatted.append(
                "• "
                + re.sub(
                    r"^[-*•]\s+",
                    "",
                    line,
                )
            )
            continue

        # -----------------------------------------------------------
        # Normal paragraph -> structured bullets
        # -----------------------------------------------------------

        formatted.append(
            _structure_paragraph(line)
        )

    return "\n\n".join(formatted)'''

NEW_BLOCK = '''def _format_body(text: str) -> str:
    """
    Format stored text for display without changing its factual meaning.

    Rules:

    - Existing numbered lists remain numbered.
    - Existing bullet lists become clean bullets.
    - Normal multi-sentence paragraphs become bullets.
    - Single-sentence answers remain unchanged.
    - No new facts are generated.
    - No sentences are semantically rewritten.

    v2 fix: consecutive numbered-list lines are now joined with a
    single newline (one continuous list) instead of a blank line.
    Previously every line -- numbered-list items included -- was
    rejoined with a blank line, so a long numbered list (e.g. a
    20-step process) ended up with each step isolated by a blank
    line. Some markdown renderers treat a blank line as starting a
    brand-new list and reset numbering to "1." for every such
    isolated single-item list. Short 2-3 step lists happened not to
    expose this visibly before. Bullets and plain paragraphs keep
    their existing blank-line spacing exactly as before.
    """

    if not text:
        return ""

    text = _clean_answer_text(text)

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    formatted = []  # list of (text, is_numbered_item) tuples

    for line in lines:

        # -----------------------------------------------------------
        # Existing numbered lists
        # -----------------------------------------------------------

        if re.match(
            r"^(?:\d+|[\u09E6-\u09EF]+)[.)]\s+",
            line,
        ):
            formatted.append((line, True))
            continue

        # -----------------------------------------------------------
        # Existing bullet lists
        # -----------------------------------------------------------

        if re.match(
            r"^[-*•]\s+",
            line,
        ):
            formatted.append(
                (
                    "• "
                    + re.sub(
                        r"^[-*•]\s+",
                        "",
                        line,
                    ),
                    False,
                )
            )
            continue

        # -----------------------------------------------------------
        # Normal paragraph -> structured bullets
        # -----------------------------------------------------------

        formatted.append(
            (_structure_paragraph(line), False)
        )

    pieces = []
    for i, (piece_text, is_numbered) in enumerate(formatted):
        if i > 0:
            prev_is_numbered = formatted[i - 1][1]
            pieces.append(
                "\n" if (is_numbered and prev_is_numbered) else "\n\n"
            )
        pieces.append(piece_text)

    return "".join(pieces)'''


def main():
    if not PATH.exists():
        print(f"ERROR: {PATH} not found. Run this from the govt-rag "
              f"project root (the folder containing 'app/').")
        sys.exit(1)

    text = PATH.read_text(encoding="utf-8")

    if "v2 fix: consecutive numbered-list lines are now joined" in text:
        print("Already applied: the numbered-list spacing fix is already "
              f"present in {PATH}. No changes made.")
        sys.exit(0)

    count = text.count(OLD_BLOCK)
    if count != 1:
        print(f"ERROR: expected the exact _format_body() block once, "
              f"found it {count} time(s).")
        print("Nothing was changed. Paste this output back so the fix "
              "can be adjusted to match your actual file.")
        sys.exit(1)

    updated = text.replace(OLD_BLOCK, NEW_BLOCK, 1)
    PATH.write_text(updated, encoding="utf-8")

    print(f"Success: fixed numbered-list spacing in _format_body() in "
          f"{PATH}.")
    print()
    print("Consecutive numbered-list steps now stay joined by a single "
          "newline (one continuous list) instead of a blank line per "
          "step. Bullets and plain paragraphs are unaffected.")


if __name__ == "__main__":
    main()
