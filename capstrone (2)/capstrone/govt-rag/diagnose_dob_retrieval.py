# -*- coding: utf-8 -*-
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.pipeline import build_context
from app.retrieval.query_understanding import analyze_query, expand_query_for_retrieval
from app.retrieval.policy import apply_policy

TARGET_ID = "eduboard_1649af12d1d5"

Q = "এসএসসি সার্টিফিকেটে জন্মতারিখ ভুল হলে কী করা উচিত?"

print("Building pipeline context (use_settings=True, matches production)...")
ctx = build_context(use_settings=True)
print("Done.\n")

qa = analyze_query(Q)
print("likely_services:", qa.likely_services)
print("intent:", qa.intent)
print("language:", qa.language)

retrieval_query = expand_query_for_retrieval(Q, qa)
print("retrieval_query:", retrieval_query)
print()

hits = ctx.retriever.retrieve(
    retrieval_query,
    service_filter=qa.likely_services or None,
    top_k=15,
    candidate_k=30,
)

print("=" * 70)
print(f"RETRIEVAL HITS ({len(hits)})")
print("=" * 70)
target_in_hits = False
for i, h in enumerate(hits):
    marker = " <== TARGET" if h.chunk_id == TARGET_ID else ""
    if h.chunk_id == TARGET_ID:
        target_in_hits = True
    print(f"  {i+1:2d}. {h.chunk_id}  fused={h.fused_score:.4f}  bm25={h.bm25_raw_score:.4f}{marker}")

print()
if not target_in_hits:
    print(f"*** {TARGET_ID} was NOT returned by retrieval at all. ***")
    print("*** This means the bug is in retrieval (BM25/vector/fusion), not ranking. ***")
else:
    print(f"{TARGET_ID} WAS retrieved.")

hit_chunks = [ctx.chunk_lookup[h.chunk_id] for h in hits if h.chunk_id in ctx.chunk_lookup]
decisions = apply_policy(hit_chunks)
decision_by_id = {d.chunk_id: d for d in decisions}
usable = [c for c in hit_chunks if decision_by_id[c["chunk_id"]].usable]

print()
print("=" * 70)
print(f"USABLE AFTER POLICY ({len(usable)})")
print("=" * 70)
target_in_usable = False
for c in usable:
    marker = " <== TARGET" if c["chunk_id"] == TARGET_ID else ""
    if c["chunk_id"] == TARGET_ID:
        target_in_usable = True
    print(f"  {c['chunk_id']}{marker}")

if target_in_hits and not target_in_usable:
    print(f"\n*** {TARGET_ID} was retrieved but FILTERED OUT by policy. ***")

reranked = ctx.reranker.rerank(Q, usable, top_k=5)
final_chunks = [ctx.chunk_lookup[r.chunk_id] for r in reranked]

print()
print("=" * 70)
print(f"FINAL EVIDENCE AFTER RERANK (top_k=5) -- this is what answer_direct() sees")
print("=" * 70)
target_in_final = False
for c in final_chunks:
    marker = " <== TARGET" if c["chunk_id"] == TARGET_ID else ""
    if c["chunk_id"] == TARGET_ID:
        target_in_final = True
    print(f"  {c['chunk_id']}{marker}")

print()
if target_in_hits and target_in_usable and not target_in_final:
    print(f"*** {TARGET_ID} survived retrieval+policy but was DROPPED BY RERANK "
          f"(lost the top-5 cut). This is the bug. ***")
elif not target_in_final:
    print(f"*** {TARGET_ID} never reaches answer_direct(). Root cause is above. ***")
else:
    print(f"*** {TARGET_ID} DOES reach answer_direct() -- if the wrong answer still "
          f"shows, the bug must be inside answer_direct()'s own selection logic "
          f"after this point (not retrieval/policy/rerank). ***")
