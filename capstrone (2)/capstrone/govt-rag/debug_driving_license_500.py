# -*- coding: utf-8 -*-
import sys, traceback
sys.path.insert(0, ".")
from app.pipeline import build_context, run

ctx = build_context(use_settings=True)

QUERIES = [
    # English (these caused 500 / wrong answers in the UI)
    ("EN expedite", "I have already applied for a driving license, but I want to take the driving test sooner -- what should I do?"),
    ("EN reschedule", "I want to know how to change or reschedule my driving test exam date"),
    ("EN name_change", "I want to know how to change or correct my name on my driving license"),
    ("EN address_update", "I want to know how to update my information or address on my driving license"),
    ("EN time", "how much time for getting the driving licence?"),
    ("EN professional", "I want to know the difference between professional and non-professional driving licenses"),

    # Bangla equivalents (already confirmed working earlier, included here as a control)
    ("BN expedite", "ড্রাইভিং লাইসেন্সের জন্য আমি আগেই আবেদন করেছি, এখন দ্রুত/তাড়াতাড়ি পরীক্ষা দিতে চাই — কী করব জানতে চাই"),
    ("BN reschedule", "ড্রাইভিং লাইসেন্স পরীক্ষার তারিখ পরিবর্তন করা যায়?"),
    ("BN name_change", "ড্রাইভিং লাইসেন্সে নাম পরিবর্তন করব কীভাবে?"),
    ("BN address_update", "ড্রাইভিং লাইসেন্সে ঠিকানা পরিবর্তন করা যাবে কি?"),
    ("BN time", "ড্রাইভিং লাইসেন্স পেতে কতদিন সময় লাগে?"),
    ("BN professional", "পেশাদার ও অপেশাদার ড্রাইভিং লাইসেন্সের মধ্যে পার্থক্য কী?"),
]

for label, q in QUERIES:
    print("=" * 70)
    print(f"[{label}]")
    print("Q:", q)
    try:
        result = run(q, ctx)
        print("OK:", result.get("answer"))
    except Exception:
        print("EXCEPTION:")
        traceback.print_exc()
    print()