# -*- coding: utf-8 -*-
"""
Follow-up diagnostic for the FOURTH instance of the BM25 length-
normalization / vocabulary-gap bug class, this time for:
    "i want to correct my Certificate, tell me the process."

Unlike the earlier "what documents are needed..." case, this query has
NO distinguishing word like "education" or "documents" -- it's just
"certificate" + "correct" + "process", all extremely generic words
that appear in dozens of records across every service. That's a
different (harder) flavor of the same underlying BM25 length-dilution
problem: qa_74570f2b4b9f is long, so even where it DOES contain these
words, their term frequency is diluted relative to short competing
records that are ALSO about certificate correction but for a
different, narrower reason (e.g. a specific board's own short FAQ).

This script:
  1. Re-confirms qa_74570f2b4b9f's wide-retrieval rank for the failing
     query (top_k=30, candidate_k=30), using the SAME
     ctx.retriever.retrieve() entry point already confirmed working
     by diagnose_retrieval_miss.py.
  2. Prints the top 5 competitors so we can see what's actually
     outscoring it.
  3. Loads qa_74570f2b4b9f and the #1 competitor DIRECTLY from
     data/processed/kb_chunks_all.json (not through ctx), and runs
     app.pipeline.retrievable_text() on each -- a pure function, so
     this is safe regardless of what internal attributes
     PipelineContext does or doesn't expose. Prints which query words
     are missing from each document's indexed text.
  4. Repeats the whole check for 4 more generic phrasings likely to
     hit the same problem, so one fix can be designed to cover all of
     them instead of patching word-for-word per exact sentence.

READ-ONLY: makes no changes to any file.

Run from the govt-rag project root:

    python3 diagnose_generic_process_query.py
"""

import json
import pathlib
import re
import sys

sys.path.insert(0, ".")

TARGET_ID = "qa_74570f2b4b9f"
KB_PATH = pathlib.Path("data/processed/kb_chunks_all.json")

QUERIES = [
    "i want to correct my Certificate, tell me the process.",
    "how can I correct my certificate?",
    "correct my certificate",
    "certificate correction process",
    "আমার সার্টিফিকেট সংশোধন করতে চাই, প্রক্রিয়া বলুন।",
]

_WORD = re.compile(r"[^\s,.?!।]+")


def tokens(text):
    return set(w.lower() for w in _WORD.findall(text or ""))


def load_chunks_by_id():
    if not KB_PATH.exists():
        print(f"WARNING: {KB_PATH} not found -- skipping vocabulary-gap "
              f"breakdown (rank-only diagnostics will still run).")
        return {}
    data = json.loads(KB_PATH.read_text(encoding="utf-8"))
    chunks = data if isinstance(data, list) else data.get("chunks", data.get("data"))
    if not chunks:
        return {}
    return {c.get("chunk_id"): c for c in chunks}


def main():
    from app.pipeline import build_context, retrievable_text
    from app.retrieval.query_understanding import analyze_query, expand_query_for_retrieval

    print("Building pipeline context (use_settings=True) ...")
    ctx = build_context(use_settings=True)

    chunks_by_id = load_chunks_by_id()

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

        print(f"\nWIDE retrieval (top_k=30, candidate_k=30), {len(hits)} hits. Top 5:")
        found_at = None
        for i, h in enumerate(hits):
            marker = "  <-- OUR TARGET" if h.chunk_id == TARGET_ID else ""
            if h.chunk_id == TARGET_ID:
                found_at = i + 1
            if i < 5 or h.chunk_id == TARGET_ID:
                print(f"{i+1:3d}. {h.chunk_id:30s} fused_score={h.fused_score:.6f} "
                      f"bm25_raw={h.bm25_raw_score:.6f}{marker}")

        if found_at is None:
            print(f"\n*** {TARGET_ID} is NOT in the wide (top 30) results at all. ***")
        else:
            print(f"\n{TARGET_ID} found at wide-retrieval rank {found_at}.")

        # Vocabulary-gap breakdown: query words vs. target doc vs. #1 competitor
        q_tokens = tokens(retrieval_query)
        print(f"\nQuery tokens: {sorted(q_tokens)}")

        if TARGET_ID in chunks_by_id:
            target_text = retrievable_text(chunks_by_id[TARGET_ID])
            target_tokens = tokens(target_text)
            missing_from_target = q_tokens - target_tokens
            print(f"Query words MISSING from {TARGET_ID}'s retrievable_text: "
                  f"{sorted(missing_from_target)}")
            print(f"({TARGET_ID}'s retrievable_text length: {len(target_text)} chars)")

        if hits:
            top_id = hits[0].chunk_id
            if top_id in chunks_by_id and top_id != TARGET_ID:
                top_text = retrievable_text(chunks_by_id[top_id])
                top_tokens = tokens(top_text)
                missing_from_top = q_tokens - top_tokens
                print(f"Query words MISSING from #1 competitor {top_id}'s "
                      f"retrievable_text: {sorted(missing_from_top)}")
                print(f"(#1 competitor's retrievable_text length: {len(top_text)} chars)")


if __name__ == "__main__":
    main()
