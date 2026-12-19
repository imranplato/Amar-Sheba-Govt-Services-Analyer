# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0, ".")
from app.pipeline import build_context

ctx = build_context(use_settings=True)
THRESHOLD = 1000

out = []
for cid, chunk in ctx.chunk_lookup.items():
    text_bn = chunk.get("content_bn") or ""
    text_en = chunk.get("content_en") or ""
    longest = max(len(text_bn), len(text_en))
    if longest > THRESHOLD:
        out.append({
            "chunk_id": cid,
            "len_bn": len(text_bn),
            "len_en": len(text_en),
            "content_bn": text_bn,
            "content_en": text_en,
        })

out.sort(key=lambda x: -max(x["len_bn"], x["len_en"]))
with open("long_chunks_for_summary.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

print(f"Found {len(out)} chunks over {THRESHOLD} chars.")
print("Written to long_chunks_for_summary.json")
