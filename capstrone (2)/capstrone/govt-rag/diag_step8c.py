# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0, ".")
from app.pipeline import build_context

ctx = build_context(use_settings=True)
THRESHOLD = 1200

out = []
for cid, chunk in ctx.chunk_lookup.items():
    # EXACT same selection logic as app/reranking/reranker.py's rerank()
    text = chunk.get("content_en") or chunk.get("content_bn") or ""
    if len(text) > THRESHOLD:
        out.append({
            "chunk_id": cid,
            "reranked_text_len": len(text),
            "content_bn": chunk.get("content_bn") or "",
            "content_en": chunk.get("content_en") or "",
        })

out.sort(key=lambda x: -x["reranked_text_len"])
with open("long_chunks_for_summary.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

print(f"Found {len(out)} chunks whose ACTUAL reranked text exceeds {THRESHOLD} chars.")
print("Written to long_chunks_for_summary.json")
for item in out:
    print(f"  {item['chunk_id']:25s} {item['reranked_text_len']} chars")
