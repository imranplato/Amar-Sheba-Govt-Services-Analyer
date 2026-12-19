# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, ".")

from app.pipeline import build_context
from app.retrieval.query_understanding import expand_query_for_retrieval, analyze_query
from app.retrieval.policy import apply_policy

ctx = build_context(use_settings=True)

TESTS = [
    ("নতুন জাতীয় পরিচয়পত্রের জন্য সম্পূর্ণ আবেদন প্রক্রিয়া কী?", "qa_28443c544048"),
    ("অনলাইনে আয়কর রিটার্ন দাখিলের সম্পূর্ণ প্রক্রিয়া জানতে চাই", "qa_e38779aabd8a"),
    ("ড্রাইভিং লাইসেন্স পাওয়ার সম্পূর্ণ প্রক্রিয়া কী?", "qa_7957c850d4f9"),
]

for query, target in TESTS:
    qa = analyze_query(query)
    retrieval_query = expand_query_for_retrieval(query, qa)
    hits = ctx.retriever.retrieve(retrieval_query, service_filter=qa.likely_services or None,
                                   top_k=20, candidate_k=30)
    hit_chunks = [ctx.chunk_lookup[h.chunk_id] for h in hits if h.chunk_id in ctx.chunk_lookup]
    decisions = apply_policy(hit_chunks)
    decision_by_id = {d.chunk_id: d for d in decisions}
    usable = [c for c in hit_chunks if decision_by_id[c["chunk_id"]].usable]

    in_hits = any(c["chunk_id"] == target for c in hit_chunks)
    reranked = ctx.reranker.rerank(query, usable, top_k=10)
    rank = next((i + 1 for i, r in enumerate(reranked) if r.chunk_id == target), None)

    print(f"Query: {query}")
    print(f"  Target: {target}")
    print(f"  In retrieval hits: {in_hits}")
    print(f"  Rank in top-10 after rerank: {rank if rank else 'NOT PRESENT'}")
    print()
