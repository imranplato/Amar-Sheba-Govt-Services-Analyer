# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0, ".")
from app.pipeline import build_context, run

QUERY = "সার্টিফিকেট উত্তোলনের ফি কত এবং কীভাবে সংগ্রহ করব?"

ctx = build_context(use_settings=True)
result = run(QUERY, ctx)

print("=== FULL RESULT DICT ===")
print(json.dumps(result, ensure_ascii=False, indent=2, default=str))
