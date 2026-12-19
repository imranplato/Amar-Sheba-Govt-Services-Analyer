# -*- coding: utf-8 -*-
import json

data = json.load(open("data/processed/kb_chunks_all.json", encoding="utf-8"))

for r in data:
    if not isinstance(r, dict):
        continue
    if r.get("chunk_id") == "qa_74570f2b4b9f":
        print("chunk_id:", r.get("chunk_id"))
        print("subtopic:", r.get("subtopic"))
        print()
        print("=== content_bn ===")
        print(r.get("content_bn"))
        print()
        print("=== content_en ===")
        print(r.get("content_en"))
        break
