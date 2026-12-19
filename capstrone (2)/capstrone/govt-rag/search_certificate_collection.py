# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0, ".")
from app.pipeline import build_context

ctx = build_context(use_settings=True)

KEYWORDS_BN = ["উত্তোলন", "সংগ্রহ", "সনদ সংগ্রহ", "সার্টিফিকেট সংগ্রহ", "ডেলিভারি"]
KEYWORDS_EN = ["collect", "collection", "retrieve", "retrieval", "pick up", "delivery"]

matches = []
for cid, chunk in ctx.chunk_lookup.items():
    if chunk.get("service_id") != "education_certificate_correction":
        continue
    text_bn = chunk.get("content_bn") or ""
    text_en = chunk.get("content_en") or ""
    if any(k in text_bn for k in KEYWORDS_BN) or any(k.lower() in text_en.lower() for k in KEYWORDS_EN):
        matches.append(cid)

print(f"Found {len(matches)} chunk(s) in education_certificate_correction mentioning collection/retrieval:")
for cid in matches:
    chunk = ctx.chunk_lookup[cid]
    print(f"\n--- {cid} ---")
    print("subtopic:", chunk.get("subtopic"))
    print("content_bn (first 200 chars):", (chunk.get("content_bn") or "")[:200])
