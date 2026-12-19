# -*- coding: utf-8 -*-
import json, pathlib

PATH = pathlib.Path("data/processed/kb_chunks_all.json")
SERVICE_ID = "education_certificate_correction"
TARGET_SUBTOPICS = ["name_correction", "father_name", "mother_name", "date_of_birth", "registration_roll_academic"]

data = json.loads(PATH.read_text(encoding="utf-8"))
matches = [r for r in data if isinstance(r, dict) and r.get("service_id") == SERVICE_ID]

for sub in TARGET_SUBTOPICS:
    recs = [r for r in matches if r.get("subtopic") == sub]
    print("=" * 78)
    print(f"SUBTOPIC: {sub}  ({len(recs)} total) -- showing first 4")
    print("=" * 78)
    for rec in recs[:4]:
        print("-" * 78)
        print("chunk_id:", rec.get("chunk_id"))
        print("question_en:", rec.get("_orig_question_en"))
        print("question_bn:", rec.get("_orig_question_bn"))
        print("answer_en (first 200 chars):", (rec.get("content_en") or "")[:200])
        print()
