# -*- coding: utf-8 -*-
import json
import pathlib

FILES = [
    "data/processed/kb_chunks_all.json",
    "data/raw/bd_govt_services_qa_dataset/00_master_all_qa_combined.json",
    "data/raw/bd_govt_services_qa_dataset/education_name_correction_process.json",
]

SERVICE_ID = "education_certificate_correction"
CATEGORY_HINT = "education_name_correction"  # raw QA file's category field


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
            sid = str(rec.get("service_id") or "")
            cat = str(rec.get("category") or "")
            if sid == SERVICE_ID or CATEGORY_HINT in cat:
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
