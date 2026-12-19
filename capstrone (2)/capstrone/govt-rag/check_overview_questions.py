# -*- coding: utf-8 -*-
import json

data = json.load(open("data/processed/kb_chunks_all.json", encoding="utf-8"))

seen_subtopics = set()
for r in data:
    if not isinstance(r, dict):
        continue
    if r.get("service_id") != "education_certificate_correction":
        continue
    if r.get("topic") != "overview":
        continue
    sub = r.get("subtopic")
    if sub in seen_subtopics:
        continue
    seen_subtopics.add(sub)
    print("subtopic:", sub)
    print("  chunk_id:", r.get("chunk_id"))
    print("  _orig_question_bn:", r.get("_orig_question_bn"))
    print("  _orig_question_en:", r.get("_orig_question_en"))
    print()
