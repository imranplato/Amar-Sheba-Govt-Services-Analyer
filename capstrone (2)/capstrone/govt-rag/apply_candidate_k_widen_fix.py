# -*- coding: utf-8 -*-
"""
Widens the pipeline's default candidate_k from 15 to 20.

Found via diagnose_retrieval_miss.py: for "What is the full process to
correct an education certificate?", qa_74570f2b4b9f (our merged overview
record) ranks 16th in raw retrieval -- one position past the
candidate_k=15 cutoff used by app/pipeline.py's run(), so it never even
reaches reranking/answer-selection for that phrasing. This is a near-miss
on raw retrieval score, unrelated to the _overlap_score ranking fix
already shipped.

This only widens the candidate window pulled into policy/reranking
before the final answer is chosen -- it does not touch any scoring or
ranking logic. Already-correct answers are not expected to change,
because the extra 5 candidates are, by definition, lower-ranked than
the 15 that were already being considered; they only get a chance to
win if they were being wrongly excluded, as qa_74570f2b4b9f was here.
The only cost is a small amount of extra work per query (reranking and
policy-checking 20 candidates instead of 15).

Run from the govt-rag project root:

    python3 apply_candidate_k_widen_fix.py

SAFE and IDEMPOTENT.
"""

import pathlib
import sys

PATH = pathlib.Path("app/pipeline.py")

OLD_SIGNATURE = "def run(question: str, ctx: PipelineContext, answer_language: str | None = None,\n        top_k: int = 5, candidate_k: int = 15) -> dict:"
NEW_SIGNATURE = "def run(question: str, ctx: PipelineContext, answer_language: str | None = None,\n        top_k: int = 5, candidate_k: int = 20) -> dict:"


def main():
    if not PATH.exists():
        print(f"ERROR: {PATH} not found. Run this from the govt-rag "
              f"project root.")
        sys.exit(1)

    text = PATH.read_text(encoding="utf-8")

    if "candidate_k: int = 20" in text and OLD_SIGNATURE not in text:
        print("Already applied: candidate_k default is already 20 in "
              f"{PATH}. No changes made.")
        sys.exit(0)

    count = text.count(OLD_SIGNATURE)
    if count != 1:
        print(f"ERROR: expected the exact run() signature once in "
              f"{PATH}, found it {count} time(s). Nothing changed. "
              f"Paste this output back so the fix can be adjusted to "
              f"match your actual file.")
        sys.exit(1)

    updated = text.replace(OLD_SIGNATURE, NEW_SIGNATURE, 1)
    PATH.write_text(updated, encoding="utf-8")

    print(f"Success: widened the default candidate_k from 15 to 20 in "
          f"{PATH}.")
    print()
    print("Every query now pulls 20 raw-retrieval candidates into "
          "policy/reranking instead of 15, before the final answer is "
          "chosen. This only gives borderline-ranked records (like "
          "qa_74570f2b4b9f at rank 16 for one phrasing) a chance to be "
          "considered -- it does not change any scoring logic.")


if __name__ == "__main__":
    main()
