# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, ".")
from app.pipeline import build_context

ctx = build_context(use_settings=True)
lengths = []
for cid, chunk in ctx.chunk_lookup.items():
    text = chunk.get("content_bn") or chunk.get("content_en") or ""
    lengths.append((len(text), cid))

lengths.sort(reverse=True)
print(f"Total chunks: {len(lengths)}")
print(f"Chunks over 1200 chars: {sum(1 for l, _ in lengths if l > 1200)}")
print(f"Chunks over 1500 chars: {sum(1 for l, _ in lengths if l > 1500)}")
print("\nTop 15 longest chunks:")
for l, cid in lengths[:15]:
    print(f"  {cid:25s} {l} chars")
