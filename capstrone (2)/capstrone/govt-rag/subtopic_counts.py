# -*- coding: utf-8 -*-
import json, pathlib
from collections import Counter

PATH = pathlib.Path("data/processed/kb_chunks_all.json")
SERVICE_ID = "education_certificate_correction"

data = json.loads(PATH.read_text(encoding="utf-8"))
matches = [r for r in data if isinstance(r, dict) and r.get("service_id") == SERVICE_ID]
print(f"Total: {len(matches)}\n")

topic_counter = Counter(r.get("topic") for r in matches)
subtopic_counter = Counter(r.get("subtopic") for r in matches)

print("--- topic counts ---")
for k, v in sorted(topic_counter.items(), key=lambda x: -x[1]):
    print(f"{v}\t{k}")

print("\n--- subtopic counts ---")
for k, v in sorted(subtopic_counter.items(), key=lambda x: -x[1]):
    print(f"{v}\t{k}")
