# -*- coding: utf-8 -*-
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.generation.direct import (
    _overlap_score,
    _detect_item_categories,
    _heading,
    _WORD,
    _STOPWORDS,
)
from app.config import DATA_DIR

Q = "এসএসসি সার্টিফিকেটে জন্মতারিখ ভুল হলে কী করা উচিত?"
LANGUAGE = "bn"

query_tokens = set(_WORD.findall(Q.lower())) - _STOPWORDS
query_categories = _detect_item_categories(Q)

print("query_tokens:     ", query_tokens)
print("query_categories: ", query_categories)
print()

chunks = json.load(
    open(DATA_DIR / "processed" / "kb_chunks_all.json", encoding="utf-8")
)
by_id = {c.get("chunk_id"): c for c in chunks}

CANDIDATE_IDS = [
    "eduboard_1649af12d1d5",
    "eduqa_331724aefd25",
    "eduqa_3195b061c64d",
    "eduqa_11cc2b0993c8",
]

for cid in CANDIDATE_IDS:
    c = by_id.get(cid)
    if c is None:
        print(f"[{cid}] NOT FOUND in kb_chunks_all.json")
        continue

    heading_bn = _heading(c, LANGUAGE)
    heading_cats = _detect_item_categories(heading_bn)
    score = _overlap_score(query_tokens, c, LANGUAGE, query_categories)

    heading_tokens = set(_WORD.findall(heading_bn.lower())) - _STOPWORDS
    raw_overlap = query_tokens & heading_tokens
    shared_cats = query_categories & heading_cats
    extra_cats = heading_cats - query_categories

    print(f"[{cid}]")
    print(f"  heading (bn):     {heading_bn}")
    print(f"  heading_tokens:   {heading_tokens}")
    print(f"  raw word overlap: {raw_overlap}  (count={len(raw_overlap)})")
    print(f"  heading_cats:     {heading_cats}")
    print(f"  shared_cats:      {shared_cats}  (+{3*len(shared_cats)})")
    print(f"  extra_cats:       {extra_cats}  (-{4*len(extra_cats)})")
    print(f"  TOTAL SCORE:      {score}")
    print()
