# -*- coding: utf-8 -*-
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.pipeline import retrievable_text
from app.config import DATA_DIR

chunks = json.load(
    open(DATA_DIR / "processed" / "kb_chunks_all.json", encoding="utf-8")
)
by_id = {c.get("chunk_id"): c for c in chunks}

IDS = [
    "eduboard_1649af12d1d5",
    "eduqa_40c8db630cbd",
    "eduqa_3195b061c64d",
]

for cid in IDS:
    c = by_id.get(cid)
    if c is None:
        print(f"[{cid}] NOT FOUND")
        continue

    text = retrievable_text(c)
    print(f"[{cid}]")
    print(f"  _orig_question_bn: {c.get('_orig_question_bn')!r}")
    print(f"  source_title:      {c.get('source_title')!r}")
    print(f"  service_name_en:   {c.get('service_name_en')!r}")
    print(f"  topic:             {c.get('topic')!r}")
    print(f"  content_bn (first 200 chars): {(c.get('content_bn') or '')[:200]!r}")
    print(f"  FULL retrievable_text length: {len(text)}")
    print(f"  contains 'সার্টিফিকেট': {'সার্টিফিকেট' in text}")
    print(f"  contains 'সনদ':         {'সনদ' in text}")
    print()
