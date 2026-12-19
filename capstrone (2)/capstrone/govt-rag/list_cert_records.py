# -*- coding: utf-8 -*-
"""
Lists every record whose service_id is "education_certificate_correction"
across the relevant knowledge-base files, printing chunk_id, subtopic,
_orig_question_bn/en, and the current content_bn/content_en in full.

READ-ONLY: makes no changes to any file.

Run from the govt-rag project root:

    python3 list_cert_records.py > cert_records_dump.txt

(redirected to a file because this will be long; then we'll read
cert_records_dump.txt)
"""

import json
import pathlib

FILES = [
    "data/processed/kb_chunks_all.json",
    "data/processed/kb_chunks_from_qa.json",
    "data/raw/bd_govt_services_qa_dataset/00_master_all_qa_combined.json",
    "data/raw/bd_govt_services_qa_dataset/education_name_correction_process.json",
]

SERVICE_ID = "education_certificate_correction"


def main():
    for fname in FILES:
        path = pathlib.Path(fname)
        if not path.exists():
            print(f"--- {fname}: NOT FOUND, skipping ---\n")
            continue

        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception as e:
            print(f"--- {fname}: failed to parse ({e}) ---\n")
            continue

        matches = []
        for rec in data:
            if not isinstance(rec, dict):
                continue
            sid = rec.get("service_id") or rec.get("category") or ""
            # raw QA files use 'category' instead of service_id; also check
            # a loose text match for files with no service_id field at all
            blob = json.dumps(rec, ensure_ascii=False)
            if SERVICE_ID in str(sid) or SERVICE_ID in blob or "সনদ সংশোধন" in blob or "নাম সংশোধন" in blob:
                matches.append(rec)

        print("=" * 78)
        print(f"FILE: {fname}  --  {len(matches)} matching record(s) out of {len(data)}")
        print("=" * 78)

        for rec in matches:
            print("-" * 78)
            print("chunk_id:", rec.get("chunk_id"))
            print("service_id/category:", rec.get("service_id") or rec.get("category"))
            print("topic:", rec.get("topic"))
            print("subtopic:", rec.get("subtopic"))
            q_bn = rec.get("_orig_question_bn") or rec.get("question_bn")
            q_en = rec.get("_orig_question_en") or rec.get("question_en")
            a_bn = rec.get("content_bn") or rec.get("answer_bn")
            a_en = rec.get("content_en") or rec.get("answer_en")
            print("question_bn:", q_bn)
            print("question_en:", q_en)
            print("answer_bn:")
            print(a_bn)
            print("answer_en:")
            print(a_en)
            print()


if __name__ == "__main__":
    main()
