# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0, ".")
from app.pipeline import build_context, run

QUERY = "সার্টিফিকেটে সম্পূর্ণ সংশোধন প্রক্রিয়া জানতে চাই"

ctx = build_context(use_settings=True)
result = run(QUERY, ctx)

print("=== FULL RESULT DICT ===")
print(json.dumps(result, ensure_ascii=False, indent=2, default=str))
