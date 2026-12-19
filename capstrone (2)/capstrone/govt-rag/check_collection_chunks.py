# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, ".")
from app.pipeline import build_context

ctx = build_context(use_settings=True)

IDS = [
    "eduboard_6733e5e71cdc",
    "eduboard_7562823f94b5",
    "eduqa_b874c9486b08",
    "eduqa_e798f5fb8654",
    "dhaka_board_doc_withdrawal_c1cab16d4a",
]

for cid in IDS:
    chunk = ctx.chunk_lookup.get(cid)
    if not chunk:
        print(f"{cid}: NOT FOUND")
        continue
    print(f"\n=== {cid} ===")
    print("subtopic:", chunk.get("subtopic"))
    print("content_bn:", chunk.get("content_bn"))
