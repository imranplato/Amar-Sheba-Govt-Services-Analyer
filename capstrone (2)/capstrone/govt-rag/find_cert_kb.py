# -*- coding: utf-8 -*-
"""
Locates the knowledge-base JSON file(s) that hold the education
certificate correction Q&A records, and prints a sample so we can see
the exact schema (field names) and current wording before rewriting
any answers.

READ-ONLY: makes no changes to any file.

Run from the govt-rag project root:

    python3 find_cert_kb.py
"""

import json
import pathlib

ROOT = pathlib.Path(".")
NEEDLE = "সংশোধন"  # "correction" in Bangla -- should appear in cert-correction records

SKIP_DIRS = {".git", "node_modules", "__pycache__", "venv", ".venv", "dist", "build"}


def iter_json_files(root):
    for p in root.rglob("*.json"):
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        yield p


def main():
    hits = []
    for path in iter_json_files(ROOT):
        try:
            text = path.read_text(encoding="utf-8")
        except Exception as e:
            print(f"SKIP (unreadable): {path}  ({e})")
            continue
        if NEEDLE in text and "certificate" in text.lower():
            hits.append(path)

    if not hits:
        print("No JSON files matched. Trying a looser search (just the Bangla word)...")
        for path in iter_json_files(ROOT):
            try:
                text = path.read_text(encoding="utf-8")
            except Exception:
                continue
            if NEEDLE in text:
                hits.append(path)

    print(f"Found {len(hits)} candidate file(s):")
    for h in hits:
        print(f"  - {h}  ({h.stat().st_size} bytes)")

    for path in hits:
        print("\n" + "=" * 70)
        print(f"FILE: {path}")
        print("=" * 70)
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception as e:
            print(f"  (not valid JSON on its own, or not a plain list/dict: {e})")
            continue

        if isinstance(data, dict):
            print(f"  Top-level type: dict, keys: {list(data.keys())[:20]}")
            for k, v in data.items():
                if isinstance(v, list):
                    data = v
                    print(f"  Using list under key '{k}' ({len(v)} items)")
                    break

        if isinstance(data, list):
            print(f"  Top-level type: list, {len(data)} items")
            # find a record that looks like a certificate-correction record
            sample = None
            for rec in data:
                if isinstance(rec, dict):
                    blob = json.dumps(rec, ensure_ascii=False)
                    if NEEDLE in blob and ("certificate" in blob.lower() or "সার্টিফিকেট" in blob):
                        sample = rec
                        break
            if sample is None and data and isinstance(data[0], dict):
                sample = data[0]

            if sample:
                print("  Sample record keys:", list(sample.keys()))
                print("  Sample record (pretty):")
                print(json.dumps(sample, ensure_ascii=False, indent=2))

            # count how many look education-certificate-correction related
            count = 0
            for rec in data:
                if isinstance(rec, dict):
                    blob = json.dumps(rec, ensure_ascii=False)
                    if NEEDLE in blob and ("certificate" in blob.lower() or "সার্টিফিকেট" in blob):
                        count += 1
            print(f"  Records matching 'certificate correction': {count}")


if __name__ == "__main__":
    main()
