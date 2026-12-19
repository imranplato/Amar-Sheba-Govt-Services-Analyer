# -*- coding: utf-8 -*-
import json, pathlib

data = json.load(open("data/processed/kb_chunks_all.json", encoding="utf-8"))

markers = ["withdrawal", "On-line Application", "Chattogram", "Jashore", "hearing"]

hits = []
for r in data:
    if not isinstance(r, dict):
        continue
    en = r.get("content_en") or ""
    if any(m in en for m in markers):
        hits.append(r)

print(f"Found {len(hits)} candidate overview record(s).\n")
for r in hits:
    print("chunk_id:", r.get("chunk_id"))
    print("service_id:", r.get("service_id"))
    print("topic:", r.get("topic"), "| subtopic:", r.get("subtopic"))
    print("language field:", r.get("language"))
    bn = r.get("content_bn") or ""
    print("content_bn length:", len(bn))
    print("content_bn preview:", bn[:150])
    print("-" * 60)
