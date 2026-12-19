# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, ".")

from app.pipeline import build_context
from app.retrieval.query_understanding import expand_query_for_retrieval, analyze_query
from app.retrieval.policy import apply_policy

QUERY = "সার্টিফিকেটে সম্পূর্ণ সংশোধন প্রক্রিয়া জানতে চাই"
TARGET = "qa_74570f2b4b9f"

print("Building context (real settings)...")
ctx = build_context(use_settings=True)

qa = analyze_query(QUERY)
retrieval_query = expand_query_for_retrieval(QUERY, qa)

hits = ctx.retriever.retrieve(retrieval_query, service_filter=qa.likely_services or None,
                               top_k=20, candidate_k=30)

hit_chunks = [ctx.chunk_lookup[h.chunk_id] for h in hits if h.chunk_id in ctx.chunk_lookup]
decisions = apply_policy(hit_chunks)
decision_by_id = {d.chunk_id: d for d in decisions}
usable_in_relevance_order = [c for c in hit_chunks if decision_by_id[c["chunk_id"]].usable]

print("\n--- STEP 3: reranker raw scores for ALL usable candidates ---")
reranked_all = ctx.reranker.rerank(QUERY, usable_in_relevance_order, top_k=len(usable_in_relevance_order))
reranked_all_sorted = sorted(reranked_all, key=lambda r: -r.rerank_score)
for i, r in enumerate(reranked_all_sorted):
    marker = "  <<< TARGET" if r.chunk_id == TARGET else ""
    print(f"{i+1:3d}. {r.chunk_id:20s} rerank_score={r.rerank_score:.4f}{marker}")

print("\n--- Text actually fed to cross-encoder for TARGET vs top-ranked ---")
top_id = reranked_all_sorted[0].chunk_id
for c in usable_in_relevance_order:
    if c["chunk_id"] == TARGET or c["chunk_id"] == top_id:
        text = c.get("content_en") or c.get("content_bn") or ""
        used_field = "content_en" if c.get("content_en") else ("content_bn" if c.get("content_bn") else "NONE")
        print(f"\n{c['chunk_id']} (used_field={used_field}, len={len(text)}):")
        print(text[:300])
