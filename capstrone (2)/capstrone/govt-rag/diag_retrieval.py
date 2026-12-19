# -*- coding: utf-8 -*-
"""
Read-only diagnostic: finds exactly where the overview chunk
(qa_74570f2b4b9f) ranks in raw hybrid retrieval for the failing
Bangla query, using the REAL production config (use_settings=True),
so we see what's actually happening in your running server.
"""
import sys
sys.path.insert(0, ".")

from app.pipeline import build_context
from app.retrieval.query_understanding import expand_query_for_retrieval, analyze_query

QUERY = "সার্টিফিকেটে সম্পূর্ণ সংশোধন প্রক্রিয়া জানতে চাই"
TARGET = "qa_74570f2b4b9f"

print("Building context (real settings)... this may take a moment.")
ctx = build_context(use_settings=True)

qa = analyze_query(QUERY)
print("likely_services:", qa.likely_services)
print("intent:", qa.intent)

retrieval_query = expand_query_for_retrieval(QUERY, qa)
print("retrieval_query:", retrieval_query)

hits = ctx.retriever.retrieve(
    retrieval_query,
    service_filter=qa.likely_services or None,
    top_k=100,
    candidate_k=100,
)

print(f"\nTotal hits returned (top_k=100): {len(hits)}\n")

for rank, h in enumerate(hits):
    chunk = ctx.chunk_lookup.get(h.chunk_id, {})
    marker = "  <<< TARGET" if h.chunk_id == TARGET else ""
    print(f"{rank+1:3d}. {h.chunk_id:20s} fused={h.fused_score:.5f} "
          f"bm25_rank={h.bm25_rank} vector_rank={h.vector_rank} "
          f"topic={chunk.get('topic')} subtopic={chunk.get('subtopic')}{marker}")

target_found = any(h.chunk_id == TARGET for h in hits)
print(f"\nTarget chunk {TARGET} found in top 100: {target_found}")
