# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, ".")
from app.pipeline import build_context

ctx = build_context(use_settings=True)

# Narrower phrases specific to COLLECTING THE FINISHED CERTIFICATE,
# not the generic "collect your documents" first step
PHRASES_BN = ["সনদ সংগ্রহ", "সার্টিফিকেট সংগ্রহ", "সংশোধিত সনদ", "কার্ড সংগ্রহ",
              "উত্তোলন", "ডেলিভারি", "প্রিন্ট কপি সংগ্রহ"]

matches = []
for cid, chunk in ctx.chunk_lookup.items():
    if chunk.get("service_id") != "education_certificate_correction":
        continue
    text_bn = chunk.get("content_bn") or ""
    if any(p in text_bn for p in PHRASES_BN):
        matches.append((cid, chunk.get("subtopic")))

print(f"Found {len(matches)} chunk(s) specifically about certificate pickup/delivery:")
for cid, subtopic in matches:
    print(f"  {cid:25s} subtopic={subtopic}")
