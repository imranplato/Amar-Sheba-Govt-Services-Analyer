# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, ".")
from app.pipeline import build_context

ctx = build_context(use_settings=True)
model = ctx.reranker.model

QUERY = "সার্টিফিকেটে সম্পূর্ণ সংশোধন প্রক্রিয়া জানতে চাই"
TARGET = "qa_74570f2b4b9f"
chunk = ctx.chunk_lookup[TARGET]
original_bn = chunk.get("content_bn") or ""

# A short, hand-written summary carrying the same meaning, in Bangla
short_summary_bn = (
    "সার্টিফিকেটের নাম বা অন্যান্য তথ্য সংশোধনের সম্পূর্ণ প্রক্রিয়াটি দুটি ধাপে সম্পন্ন হয়: "
    "প্রথমে প্রতিষ্ঠানের মাধ্যমে বোর্ডের ওয়েবসাইটে অনলাইনে সংশোধনের আবেদন করতে হয়, "
    "এবং আবেদন অনুমোদিত হওয়ার পর দ্বিতীয় ধাপে সংশোধিত সনদ সংগ্রহের আবেদন করতে হয়।"
)

variants = {
    "full content_bn (2568 chars)": original_bn,
    "short hand-written summary_bn (~250 chars)": short_summary_bn,
}

for label, text in variants.items():
    score = model.predict([(QUERY, text)])[0]
    print(f"{label}: score={float(score):.4f}  (len={len(text)})")
