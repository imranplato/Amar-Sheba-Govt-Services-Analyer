# -*- coding: utf-8 -*-
"""Phase 4: merge + validate. Runs the Section 17 data-quality rules.
Failing chunks are still written (with flags) rather than dropped --
retrieval is expected to USE the flags, not have the pipeline pretend
problems don't exist.

v2: raises on duplicate chunk_id instead of silently letting the later
one win on merge (the audit found migrate_qa_dataset.py's old ID scheme
had collided at least once)."""
import sys, json, os
from pathlib import Path
from collections import Counter, defaultdict
from datetime import datetime, timezone

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from app.config import DATA_DIR as _DATA_DIR_PATH

DATA_DIR = str(_DATA_DIR_PATH / "processed")


def load_all_chunks():
    chunks = []
    for fn in ["kb_chunks_from_qa.json", "kb_chunks_verified_sources.json"]:
        with open(os.path.join(DATA_DIR, fn), encoding="utf-8") as f:
            chunks.extend(json.load(f))

    dup_ids = [cid for cid, n in Counter(c["chunk_id"] for c in chunks).items() if n > 1]
    if dup_ids:
        raise SystemExit(
            f"FATAL: {len(dup_ids)} duplicate chunk_id(s) found before merge -- refusing to "
            f"silently overwrite one record with another: {dup_ids[:10]}"
        )
    return chunks


def validate(chunks):
    issues = defaultdict(list)
    seen_hashes = Counter()

    for c in chunks:
        cid = c["chunk_id"]
        if not c.get("source_title"):
            issues["missing_source_title"].append(cid)
        if not c.get("source_url"):
            issues["missing_source_url"].append(cid)
        if not c.get("content_bn") and not c.get("content_en"):
            issues["empty_content"].append(cid)

        seen_hashes[c.get("content_hash")] += 1

        if c.get("is_stale") and not c.get("last_verified"):
            issues["stale_without_last_verified"].append(cid)

        try:
            ef, et = c.get("effective_from"), c.get("effective_to")
            if ef and et and datetime.fromisoformat(et) < datetime.fromisoformat(ef):
                issues["invalid_date_range"].append(cid)
        except Exception:
            issues["unparseable_date"].append(cid)

        al = c.get("authority_level")
        if al is None or not (1 <= al <= 8):
            issues["invalid_authority_level"].append(cid)

        if c.get("verification_status") == "verified" and al and al >= 5 and not c.get("source_url"):
            issues["verified_claim_without_url_at_low_authority"].append(cid)

        for fee in c.get("fees", []):
            if fee.get("amount") is not None and not fee.get("currency"):
                issues["fee_missing_currency"].append(cid)

    for h, n in seen_hashes.items():
        if n > 1:
            issues["duplicate_content_hash"].append(h)

    return issues


def main():
    chunks = load_all_chunks()
    with open(os.path.join(DATA_DIR, "kb_chunks_all.json"), "w", encoding="utf-8") as f:
        json.dump(chunks, f, ensure_ascii=False, indent=2)

    issues = validate(chunks)
    report = {
        "total_chunks": len(chunks),
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "by_service": dict(Counter(c["service_id"] for c in chunks)),
        "by_authority_level": dict(sorted(Counter(c["authority_level"] for c in chunks).items())),
        "by_verification_status": dict(Counter(c["verification_status"] for c in chunks)),
        "issues_summary": {k: len(v) for k, v in issues.items()},
        "issues_detail": {k: v[:50] for k, v in issues.items()},
    }
    with open(os.path.join(DATA_DIR, "data_quality_report_kb.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    print(f"Merged {len(chunks)} total chunks -> kb_chunks_all.json")
    print("\n--- Data quality summary ---")
    for k, v in report["issues_summary"].items():
        print(f"  {k}: {v}")
    print("\n--- By service ---")
    for k, v in sorted(report["by_service"].items(), key=lambda x: -x[1]):
        print(f"  {k}: {v}")
    print("\n--- By verification_status ---")
    for k, v in report["by_verification_status"].items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
