# -*- coding: utf-8 -*-
"""
Diagnoses a RETRIEVAL-STAGE miss (different bug class from the ranking
fix we just shipped): for "What is the full process to correct an
education certificate?", qa_74570f2b4b9f never even appears among the
candidate_k=15 results from ctx.retriever.retrieve(), let alone wins
the final ranking.

Replicates the real run() call chain up through retrieval only:
    qa = analyze_query(question)
    retrieval_query = expand_query_for_retrieval(question, qa)
    hits = ctx.retriever.retrieve(retrieval_query, service_filter=qa.likely_services or None,
                                   top_k=30, candidate_k=30)

...but asks for a much wider candidate_k=30 (and top_k=30) than the
real run() uses (candidate_k=15), so we can see WHERE qa_74570f2b4b9f
actually ranks, even if it's outside the normal top 15.

READ-ONLY: makes no changes to any file.

Run from the govt-rag project root:

    python3 diagnose_retrieval_miss.py
"""

import sys

sys.path.insert(0, ".")

QUERIES = [
    "What is the full process to correct an education certificate?",
    "what documents are needed for correcting the Education Certificate?",
    "what is the complete process for correcting an education certificate?",  # known-good, for comparison
]
TARGET_ID = "qa_74570f2b4b9f"


def main():
    from app.pipeline import build_context
    from app.retrieval.query_understanding import analyze_query, expand_query_for_retrieval

    print("Building pipeline context (use_settings=True) ...")
    ctx = build_context(use_settings=True)

    for query in QUERIES:
        print("\n" + "=" * 70)
        print(f"QUERY: {query!r}")
        print("=" * 70)

        qa = analyze_query(query)
        print(f"likely_services = {qa.likely_services}")
        print(f"intent = {qa.intent}")

        retrieval_query = expand_query_for_retrieval(query, qa)
        print(f"retrieval_query (after expansion) = {retrieval_query!r}")

        hits = ctx.retriever.retrieve(
            retrieval_query,
            service_filter=qa.likely_services or None,
            top_k=30,
            candidate_k=30,
        )

        print(f"\nWIDE retrieval (top_k=30, candidate_k=30), {len(hits)} hits:")
        found_at = None
        for i, h in enumerate(hits):
            marker = "  <-- OUR TARGET" if h.chunk_id == TARGET_ID else ""
            if h.chunk_id == TARGET_ID:
                found_at = i + 1
            print(f"{i+1:3d}. {h.chunk_id:30s} fused_score={h.fused_score:.6f} "
                  f"bm25_raw={h.bm25_raw_score:.6f}{marker}")

        if found_at is None:
            print(f"\n*** {TARGET_ID} is NOT in the wide (top 30) results at "
                  f"all for this query. This means retrieval genuinely scores "
                  f"it very low for this exact phrasing -- a vocabulary/"
                  f"similarity gap, not just a candidate_k=15 cutoff issue. ***")
        else:
            print(f"\n{TARGET_ID} found at wide-retrieval rank {found_at}.")
            if found_at > 15:
                print(f"This IS a candidate_k=15 cutoff issue: it would be "
                      f"included if candidate_k were raised to >= {found_at}.")


if __name__ == "__main__":
    main()
