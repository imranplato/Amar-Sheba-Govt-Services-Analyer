# -*- coding: utf-8 -*-
"""
Read-only diagnostic: replicates app/pipeline.py's run() step by step,
printing where the target chunk survives or gets dropped:
retrieval -> policy -> rerank -> direct.py's own selection.
"""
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

# EXACT production parameters from app/pipeline.py run():
hits = ctx.retriever.retrieve(retrieval_query, service_filter=qa.likely_services or None,
                               top_k=20, candidate_k=30)

print("\n--- STEP 1: raw hits (top_k=20, candidate_k=30) ---")
for i, h in enumerate(hits):
    marker = "  <<< TARGET" if h.chunk_id == TARGET else ""
    print(f"{i+1:3d}. {h.chunk_id:20s} fused={h.fused_score:.5f}{marker}")
print("Target present in hits:", any(h.chunk_id == TARGET for h in hits))

hit_chunks = [ctx.chunk_lookup[h.chunk_id] for h in hits if h.chunk_id in ctx.chunk_lookup]
decisions = apply_policy(hit_chunks)
decision_by_id = {d.chunk_id: d for d in decisions}

print("\n--- STEP 2: policy decisions ---")
for c in hit_chunks:
    d = decision_by_id[c["chunk_id"]]
    marker = "  <<< TARGET" if c["chunk_id"] == TARGET else ""
    print(f"{c['chunk_id']:20s} usable={d.usable} trust_score={round(d.trust_score,1)} reasons={d.reasons}{marker}")

usable_in_relevance_order = [c for c in hit_chunks if decision_by_id[c["chunk_id"]].usable]
print("\nTarget usable after policy:",
      any(c["chunk_id"] == TARGET for c in usable_in_relevance_order))

reranked = ctx.reranker.rerank(QUERY, usable_in_relevance_order, top_k=10)

print("\n--- STEP 3: after reranker (top_k=10) ---")
for i, r in enumerate(reranked):
    marker = "  <<< TARGET" if r.chunk_id == TARGET else ""
    score = getattr(r, "score", None)
    print(f"{i+1:3d}. {r.chunk_id:20s} score={score}{marker}")
print("Target present after rerank:", any(r.chunk_id == TARGET for r in reranked))
