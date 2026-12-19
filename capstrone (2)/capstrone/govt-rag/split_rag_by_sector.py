# -*- coding: utf-8 -*-
import json
import sys
from collections import defaultdict
from pathlib import Path

SOURCE_PATH = Path("data/processed/kb_chunks_all.json")
OUTPUT_DIR = Path("rag_datasets")

SECTOR_MAP = {
    "NID Correction": "nid",
    "NID Registration": "nid",
    "e-Passport": "epassport",
    "Passport (MRP -- legacy system)": "epassport",
    "Land Development Tax": "land_development_tax",
    "e-Return (Income Tax)": "ereturn",
    "Education Certificate (Board-level)": "education_certificate",
    "Education Certificate (PSC/JSC/SSC/HSC)": "education_certificate",
    "Education Certificate Correction": "education_certificate",
    "Education Document Withdrawal / Duplicate Certificate": "education_certificate",
    "Driving License": "brta_vehicle_services",
    "Vehicle Ownership Tax (NBR)": "brta_vehicle_services",
    "Online General Diary (GD)": "online_gd",
    "Online GD": "online_gd",
}

SECTOR_FILES = {
    "nid": "nid_rag.json",
    "epassport": "epassport_rag.json",
    "land_development_tax": "land_development_tax_rag.json",
    "ereturn": "ereturn_rag.json",
    "education_certificate": "education_certificate_rag.json",
    "brta_vehicle_services": "brta_vehicle_services_rag.json",
    "online_gd": "online_gd_rag.json",
}

UNMAPPED_FILE = "unmapped_or_review.json"

NEEDS_REVIEW_STATUSES = {"needs_review", "unverified"}


def main():
    if not SOURCE_PATH.exists():
        print(f"ERROR: {SOURCE_PATH} not found. Run this from the "
              f"govt-rag project root (the folder containing 'app/').")
        sys.exit(1)

    records = json.loads(SOURCE_PATH.read_text(encoding="utf-8"))
    original_count = len(records)

    buckets = defaultdict(list)
    seen_ids = set()
    duplicate_ids = []
    empty_question_ids = []
    empty_answer_ids = []

    for rec in records:
        cid = rec.get("chunk_id")

        if cid in seen_ids:
            duplicate_ids.append(cid)
        else:
            seen_ids.add(cid)

        q_bn = (rec.get("_orig_question_bn") or "").strip()
        q_en = (rec.get("_orig_question_en") or "").strip()
        if not q_bn and not q_en:
            empty_question_ids.append(cid)

        a_bn = (rec.get("content_bn") or "").strip()
        a_en = (rec.get("content_en") or "").strip()
        if not a_bn and not a_en:
            empty_answer_ids.append(cid)

        service = rec.get("service_name_en")
        sector = SECTOR_MAP.get(service)

        out_rec = dict(rec)
        out_rec["sector"] = sector if sector else "unmapped_or_review"
        out_rec["needs_review"] = (
            rec.get("verification_status") in NEEDS_REVIEW_STATUSES
        )

        if sector:
            buckets[sector].append(out_rec)
        else:
            buckets["unmapped_or_review"].append(out_rec)

    OUTPUT_DIR.mkdir(exist_ok=True)

    written_counts = {}
    for sector_key, filename in SECTOR_FILES.items():
        recs = buckets.get(sector_key, [])
        out_path = OUTPUT_DIR / filename
        out_path.write_text(
            json.dumps(recs, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        written_counts[sector_key] = len(recs)

    unmapped_recs = buckets.get("unmapped_or_review", [])
    (OUTPUT_DIR / UNMAPPED_FILE).write_text(
        json.dumps(unmapped_recs, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    written_counts["unmapped_or_review"] = len(unmapped_recs)

    total_written = sum(written_counts.values())

    print("=" * 70)
    print("VALIDATION REPORT")
    print("=" * 70)
    print(f"Original records: {original_count}")
    print()
    print(f"NID:                     {written_counts['nid']}")
    print(f"e-Passport:              {written_counts['epassport']}")
    print(f"Land Development Tax:    {written_counts['land_development_tax']}")
    print(f"e-Return:                {written_counts['ereturn']}")
    print(f"Education:               {written_counts['education_certificate']}")
    print(f"BRTA / Vehicle Services: {written_counts['brta_vehicle_services']}")
    print(f"Online GD:               {written_counts['online_gd']}")
    print(f"Unmapped / Review:       {written_counts['unmapped_or_review']}")
    print()
    print(f"Total after split: {total_written}")
    print(f"Data lost: {original_count - total_written}")
    print(f"Duplicate IDs: {len(duplicate_ids)}")
    print(f"Empty questions: {len(empty_question_ids)}")
    print(f"Empty answers: {len(empty_answer_ids)}")
    print()

    ok = True
    if total_written != original_count:
        print(f"*** MISMATCH: total written ({total_written}) != "
              f"original ({original_count}) ***")
        ok = False
    if duplicate_ids:
        print(f"*** DUPLICATE chunk_ids found: {duplicate_ids[:10]}"
              f"{' ...' if len(duplicate_ids) > 10 else ''} ***")
        ok = False
    if empty_question_ids:
        print(f"*** EMPTY QUESTIONS found: {empty_question_ids[:10]}"
              f"{' ...' if len(empty_question_ids) > 10 else ''} ***")
    if empty_answer_ids:
        print(f"*** EMPTY ANSWERS found: {empty_answer_ids[:10]}"
              f"{' ...' if len(empty_answer_ids) > 10 else ''} ***")

    if ok and not empty_question_ids and not empty_answer_ids:
        print("VALIDATION PASSED: zero data loss, zero duplicate IDs, "
              "zero empty questions/answers.")
    elif ok:
        print("VALIDATION PASSED on counts/duplicates (zero data loss, "
              "zero duplicate IDs) -- but see empty question/answer "
              "warnings above (these may be pre-existing in your "
              "source data, not caused by this split).")
    else:
        print("VALIDATION FAILED -- see errors above. Files were still "
              "written; inspect before relying on them.")

    print()
    print(f"Written to: {OUTPUT_DIR}/")
    print("kb_chunks_all.json was NOT modified.")


if __name__ == "__main__":
    main()
