# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0, ".")
from app.pipeline import build_context, run

ctx = build_context(use_settings=True)

QUERIES = [
    ("Ambiguous (should show 16-item menu)", "ড্রাইভিং লাইসেন্স করতে চাই"),
    ("Specific: fee (should answer normally, NOT show menu)", "ড্রাইভিং লাইসেন্সের ফি কত?"),
    ("New gap: category", "ড্রাইভিং লাইসেন্সের ক্যাটাগরি কী কী?"),
    ("New gap: expedite exam", "আমি আগেই আবেদন করেছি, এখন দ্রুত পরীক্ষা দিতে চাই"),
    ("New gap: name change", "ড্রাইভিং লাইসেন্সে নাম পরিবর্তন করব কীভাবে?"),
    ("Existing: reschedule exam date", "ড্রাইভিং লাইসেন্স পরীক্ষার তারিখ পরিবর্তন করা যায়?"),
    ("Existing: address update", "ড্রাইভিং লাইসেন্সে ঠিকানা পরিবর্তন করা যাবে কি?"),
]

for label, q in QUERIES:
    print("=" * 70)
    print(f"[{label}]")
    print(f"Q: {q}")
    result = run(q, ctx)
    print("-" * 70)
    print(result.get("answer"))
    print()