# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0, ".")
from app.pipeline import build_context

ctx = build_context(use_settings=True)
model = ctx.reranker.model

QUERY = "সার্টিফিকেটে সম্পূর্ণ সংশোধন প্রক্রিয়া জানতে চাই"
TARGET = "qa_74570f2b4b9f"
chunk = ctx.chunk_lookup[TARGET]

original_en = chunk.get("content_en") or ""
original_bn = chunk.get("content_bn") or ""

# Strip markdown bold + numbered list digits, flatten to prose-ish text
stripped = re.sub(r"\*\*(.*?)\*\*", r"\1", original_en)
stripped = re.sub(r"^\s*\d+\.\s*", "", stripped, flags=re.MULTILINE)
stripped = re.sub(r"\n+", " ", stripped).strip()

variants = {
    "original_en (current behavior)": original_en,
    "content_bn (match query language)": original_bn,
    "stripped_en (markdown/numbers removed)": stripped,
}

for label, text in variants.items():
    if not text:
        print(f"{label}: EMPTY, skipping")
        continue
    score = model.predict([(QUERY, text)])[0]
    print(f"{label}: score={float(score):.4f}  (len={len(text)})")
