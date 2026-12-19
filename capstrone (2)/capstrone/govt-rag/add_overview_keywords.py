# -*- coding: utf-8 -*-
"""
Adds search_keywords_bn / search_keywords_en to the single
"complete certificate correction process" overview chunk
(chunk_id qa_74570f2b4b9f), so it stays visible in BM25 retrieval
regardless of whether the user says "সার্টিফিকেট" or "শিক্ষা সনদ".

Does NOT touch content_bn / content_en or any other record.
Idempotent: safe to re-run.
"""
import json
import pathlib

PATH = pathlib.Path("data/processed/kb_chunks_all.json")
BACKUP_PATH = pathlib.Path("data/processed/kb_chunks_all.backup_before_overview_keywords_fix.json")

TARGET_CHUNK_ID = "qa_74570f2b4b9f"

KEYWORDS_BN = (
    "সার্টিফিকেট সংশোধন সম্পূর্ণ প্রক্রিয়া সার্টিফিকেটে ভুল সংশোধনের নিয়ম "
    "এসএসসি এইচএসসি জেএসসি পিএসসি সার্টিফিকেট সংশোধন সার্টিফিকেট সংশোধনের "
    "সম্পূর্ণ প্রক্রিয়া সার্টিফিকেট সংশোধনের ধাপ"
)

KEYWORDS_EN = (
    "certificate correction complete process full process SSC HSC JSC PSC "
    "certificate correction online portal application EIIN step by step"
)


def main():
    if not PATH.exists():
        print(f"ERROR: {PATH} not found. Run this from the govt-rag project root.")
        return

    text = PATH.read_text(encoding="utf-8")
    data = json.loads(text)

    if not BACKUP_PATH.exists():
        BACKUP_PATH.write_text(text, encoding="utf-8")
        print(f"Backup saved to {BACKUP_PATH}")
    else:
        print(f"Backup already exists at {BACKUP_PATH} (not overwritten) -- reusing it as the true original.")

    found = False
    changed = False
    for rec in data:
        if not isinstance(rec, dict):
            continue
        if rec.get("chunk_id") != TARGET_CHUNK_ID:
            continue
        found = True
        if rec.get("search_keywords_bn") == KEYWORDS_BN and rec.get("search_keywords_en") == KEYWORDS_EN:
            print("Keywords already present and identical. Nothing to change.")
        else:
            rec["search_keywords_bn"] = KEYWORDS_BN
            rec["search_keywords_en"] = KEYWORDS_EN
            changed = True
        break

    if not found:
        print(f"ERROR: chunk_id {TARGET_CHUNK_ID} not found. No changes made.")
        return

    if changed:
        PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Updated chunk {TARGET_CHUNK_ID} with search_keywords_bn / search_keywords_en.")
    else:
        print("No write needed.")


if __name__ == "__main__":
    main()
