# -*- coding: utf-8 -*-
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.retrieval.query_understanding import analyze_query
from app.generation.direct import _detect_item_categories, _LEVEL_CATEGORIES, _FIELD_CATEGORIES

Q = "আমার এসএসসি সার্টিফিকেটে ভুল আছে, আমার কী করা উচিত?"

a = analyze_query(Q)
print("raw_query:        ", getattr(a, "raw_query", None))
print("intent:            ", repr(a.intent))
print("likely_services:   ", a.likely_services)
print("correction_entity: ", getattr(a, "correction_entity", None))

cats = _detect_item_categories(Q)
print("categories:        ", cats)
print("level_cats:        ", cats & _LEVEL_CATEGORIES)
print("field_cats:        ", cats & set(_FIELD_CATEGORIES.keys()))

print()
print("is_ambiguous should be:", a.likely_services == ["education_certificate_correction"]
      and not a.intent
      and len(cats & _LEVEL_CATEGORIES) == 1
      and not (cats & set(_FIELD_CATEGORIES.keys())))
