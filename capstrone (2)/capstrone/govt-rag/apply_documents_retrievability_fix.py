# -*- coding: utf-8 -*-
"""
Fixes the THIRD distinct bug in this investigation: for "what documents
are needed for correcting the Education Certificate?", qa_74570f2b4b9f
(our merged overview record) is missing from retrieval entirely -- not
just ranked low, but absent even from a wide top-30 candidate window.

Root cause (confirmed by reading app/pipeline.py's retrievable_text(),
which builds the text BM25 indexes): that function already folds in
content_en, which DOES mention required documents (e.g. "Scan and
upload the required documents in PDF format"). But BM25 normalizes by
document length, and after merging in the full 20+13 step process,
qa_74570f2b4b9f is now a much LONGER document than the short, single-
purpose records it competes against. Its term frequency for
"documents" is diluted by everything else in that long text, so BM25
systematically under-scores it for this phrasing -- a structural
length-penalty effect, confirmed consistent with its unusually low raw
BM25 scores (3.17, 6.46) seen for the other two queries even where it
still won on the final ranking.

Fix: add a new field, "search_keywords_en" / "search_keywords_bn",
restating EXISTING content (the required-documents step already in
the record) in short, document-focused phrasing, and extend
retrievable_text() to fold it into the indexed text. This is
deliberately a NEW field, not a change to _orig_question_en or
content_en:
  - _orig_question_en / _orig_question_bn are used elsewhere for the
    displayed heading and for _overlap_score's category detection --
    leaving them untouched avoids any interaction with the fix
    already shipped for those.
  - content_en / content_bn are shown verbatim as the answer -- adding
    keyword-stuffing text there would show up in the actual answer
    users read.
  - No new facts are added -- the keyword field only restates what
    the record's own content already says (required documents must be
    scanned/uploaded as part of the process).

This script does TWO things, both safe and idempotent:

  1. Adds "search_keywords_en" / "search_keywords_bn" to
     qa_74570f2b4b9f in data/processed/kb_chunks_all.json (and ONLY
     that record).
  2. Patches retrievable_text() in app/pipeline.py to also fold in
     these two fields for every chunk (harmless no-op for any chunk
     that doesn't have them, since chunk.get(...) or "" is empty).

Run from the govt-rag project root:

    python3 apply_documents_retrievability_fix.py

SAFE and IDEMPOTENT. Reuses the existing kb_chunks_all backup file if
present, otherwise makes a new one
(kb_chunks_all.pre_keywords_backup.json).
"""

import json
import pathlib
import sys

KB_PATH = pathlib.Path("data/processed/kb_chunks_all.json")
KB_BACKUP_PATH = pathlib.Path("data/processed/kb_chunks_all.pre_keywords_backup.json")
PIPELINE_PATH = pathlib.Path("app/pipeline.py")

TARGET_CHUNK_ID = "qa_74570f2b4b9f"

KEYWORDS_EN = (
    "What documents are needed to correct an education certificate? "
    "Required documents: a scanned copy of the required supporting "
    "documents and the applicant's photo, uploaded in PDF format."
)
KEYWORDS_BN = (
    "শিক্ষা সনদ সংশোধনের জন্য কী কী ডকুমেন্ট বা কাগজপত্র প্রয়োজন? "
    "প্রয়োজনীয় কাগজপত্র: প্রয়োজনীয় সহায়ক কাগজপত্র এবং আবেদনকারীর ছবি স্ক্যান "
    "করে PDF ফরম্যাটে আপলোড করতে হয়।"
)

OLD_BLOCK = '''def retrievable_text(chunk: dict) -> str:
    """Fold the service name, topic, and original question into the
    indexed text. Folding in the question fixes near-identical short
    answers (five different "Yes." FAQ answers) being indistinguishable
    to the index. Folding in service_name/topic fixes the 87 step
    questions that never name their own service (e.g. "What do I need
    to do in the 'Login' step?" existed identically under both Driving
    License and Online GD with no way to tell them apart lexically)."""
    parts = [
        chunk.get("service_name_en") or "", chunk.get("topic") or "",
        chunk.get("_orig_question_bn") or "", chunk.get("_orig_question_en") or "",
        chunk.get("content_bn") or "", chunk.get("content_en") or "",
        chunk.get("source_title") or "",
    ]
    return " ".join(p for p in parts if p)'''

NEW_BLOCK = '''def retrievable_text(chunk: dict) -> str:
    """Fold the service name, topic, and original question into the
    indexed text. Folding in the question fixes near-identical short
    answers (five different "Yes." FAQ answers) being indistinguishable
    to the index. Folding in service_name/topic fixes the 87 step
    questions that never name their own service (e.g. "What do I need
    to do in the 'Login' step?" existed identically under both Driving
    License and Online GD with no way to tell them apart lexically).

    v2 fix: also folds in search_keywords_en/search_keywords_bn, an
    optional per-chunk field for restating existing content in
    alternate phrasing that BM25's length normalization would
    otherwise under-score (e.g. a long merged overview record losing
    to short single-purpose records on a narrow sub-topic query like
    "what documents are needed"). Empty/absent for a chunk that
    doesn't need it -- contributes nothing to its indexed text."""
    parts = [
        chunk.get("service_name_en") or "", chunk.get("topic") or "",
        chunk.get("_orig_question_bn") or "", chunk.get("_orig_question_en") or "",
        chunk.get("content_bn") or "", chunk.get("content_en") or "",
        chunk.get("source_title") or "",
        chunk.get("search_keywords_en") or "", chunk.get("search_keywords_bn") or "",
    ]
    return " ".join(p for p in parts if p)'''


def patch_data():
    if not KB_PATH.exists():
        print(f"ERROR: {KB_PATH} not found. Run this from the govt-rag "
              f"project root.")
        sys.exit(1)

    raw = KB_PATH.read_text(encoding="utf-8")
    data = json.loads(raw)

    chunks = data if isinstance(data, list) else data.get("chunks", data.get("data"))
    if chunks is None:
        print(f"ERROR: could not find a list of chunks in {KB_PATH} "
              f"(unexpected JSON shape). Nothing changed.")
        sys.exit(1)

    matches = [c for c in chunks if c.get("chunk_id") == TARGET_CHUNK_ID]
    if len(matches) != 1:
        print(f"ERROR: expected exactly one chunk with chunk_id == "
              f"{TARGET_CHUNK_ID!r}, found {len(matches)}. Nothing changed.")
        sys.exit(1)

    target = matches[0]

    if target.get("search_keywords_en") == KEYWORDS_EN:
        print(f"Already applied: {TARGET_CHUNK_ID} already has the "
              f"search_keywords fields. No data changes made.")
        return False

    if not KB_BACKUP_PATH.exists():
        KB_BACKUP_PATH.write_text(raw, encoding="utf-8")
        print(f"Backup of the pre-fix file saved to {KB_BACKUP_PATH}.")

    target["search_keywords_en"] = KEYWORDS_EN
    target["search_keywords_bn"] = KEYWORDS_BN

    KB_PATH.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"Success: added search_keywords_en/search_keywords_bn to "
          f"{TARGET_CHUNK_ID} in {KB_PATH}.")
    return True


def patch_code():
    if not PIPELINE_PATH.exists():
        print(f"ERROR: {PIPELINE_PATH} not found. Run this from the "
              f"govt-rag project root.")
        sys.exit(1)

    text = PIPELINE_PATH.read_text(encoding="utf-8")

    if "v2 fix: also folds in search_keywords_en" in text:
        print("Already applied: retrievable_text() already folds in "
              f"search_keywords fields in {PIPELINE_PATH}. No code "
              f"changes made.")
        return False

    count = text.count(OLD_BLOCK)
    if count != 1:
        print(f"ERROR: expected the exact retrievable_text() block once "
              f"in {PIPELINE_PATH}, found it {count} time(s). Nothing "
              f"changed. Paste this output back so the fix can be "
              f"adjusted to match your actual file.")
        sys.exit(1)

    updated = text.replace(OLD_BLOCK, NEW_BLOCK, 1)
    PIPELINE_PATH.write_text(updated, encoding="utf-8")
    print(f"Success: patched retrievable_text() in {PIPELINE_PATH} to "
          f"also index search_keywords_en/search_keywords_bn.")
    return True


def main():
    patch_data()
    patch_code()
    print()
    print("Done. qa_74570f2b4b9f now has extra document-focused search "
          "keywords folded into its BM25-indexed text. Every other "
          "chunk is unaffected (the new field is empty/absent for "
          "them, contributing nothing). NOTE: the BM25 index is built "
          "fresh each time build_context()/run() is called, so this "
          "takes effect on your very next query -- no separate "
          "re-indexing step needed.")


if __name__ == "__main__":
    main()
