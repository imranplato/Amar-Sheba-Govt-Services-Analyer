# -*- coding: utf-8 -*-
"""
Diagnoses why "শিক্ষা সনদে নাম সংশোধনের সম্পূর্ণ প্রক্রিয়া কী?" did not
retrieve qa_74570f2b4b9f (the overview record we just merged full
step-by-step content into), and instead returned an unrelated
"needs_review" documents-required record.

Uses the real pipeline entry points:
    ctx = build_context(use_settings=True)
    result = run(question, ctx)

result is a dict with keys including: retrieved_ids, top_evidence,
answer, confidence, grounded, abstained, citation_validation.

Run from the govt-rag project root:

    python3 diagnose_merge_retrieval.py

READ-ONLY: makes no changes to any file.
"""

import sys

sys.path.insert(0, ".")

QUERY = "i want to correct my Certificate, tell me the process."
TARGET_ID = "qa_74570f2b4b9f"


def main():
    from app.pipeline import build_context, run

    print("Building pipeline context (use_settings=True) ...")
    ctx = build_context(use_settings=True)

    print("=" * 70)
    print(f"QUERY: {QUERY}")
    print("=" * 70)

    result = run(QUERY, ctx)

    print("\n--- Top-level result keys ---")
    print(sorted(result.keys()))

    retrieved_ids = result.get("retrieved_ids") or []
    print(f"\n--- retrieved_ids (count={len(retrieved_ids)}) ---")
    for i, cid in enumerate(retrieved_ids):
        flag = "  <-- OUR TARGET" if cid == TARGET_ID else ""
        print(f"{i+1}. {cid}{flag}")

    if TARGET_ID not in retrieved_ids:
        print(f"\n*** {TARGET_ID} is NOT in retrieved_ids at all -- this "
              f"is a RETRIEVAL-stage miss (same class of bug as the "
              f"সনদ/সার্টিফিকেট fix), not a ranking issue. ***")
    else:
        idx = retrieved_ids.index(TARGET_ID)
        print(f"\n{TARGET_ID} WAS retrieved, at position {idx+1}.")

    top_evidence = result.get("top_evidence") or []
    print(f"\n--- top_evidence (count={len(top_evidence)}) ---")
    for i, ev in enumerate(top_evidence):
        cid = ev.get("chunk_id") if isinstance(ev, dict) else getattr(ev, "chunk_id", None)
        flag = "  <-- OUR TARGET" if cid == TARGET_ID else ""
        print(f"{i+1}. {cid}{flag}")

    print("\n--- num_candidates_retrieved / num_usable_after_policy ---")
    print("num_candidates_retrieved:", result.get("num_candidates_retrieved"))
    print("num_usable_after_policy:", result.get("num_usable_after_policy"))

    print("\n--- Final answer ---")
    print(result.get("answer"))
    print("\nconfidence:", result.get("confidence"))
    print("grounded:", result.get("grounded"))
    print("abstained:", result.get("abstained"))
    print("citation_validation:", result.get("citation_validation"))
    print("intent:", result.get("intent"))
    print("likely_services:", result.get("likely_services"))
    print("detected_language:", result.get("detected_language"))


if __name__ == "__main__":
    main()
