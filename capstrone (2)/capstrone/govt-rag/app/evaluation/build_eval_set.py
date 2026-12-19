# -*- coding: utf-8 -*-
"""Builds the ORIGINAL self-retrieval eval set: every stored question
becomes a test query against its own chunk_id. Kept as a "memorization
ceiling" comparison point -- see the technical audit's leakage finding
(Recall@5 drops from 0.922 to 0.445 once the question text is removed
from the index) -- NOT the primary evaluation. Use
app/evaluation/run_heldout_eval.py + build_heldout_testset.py for a
non-leaky number.

v2: portable paths (via app.config) instead of a sandbox-specific
absolute path."""
import sys, json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from app.config import DATA_DIR

PROCESSED_DIR = DATA_DIR / "processed"
EVAL_DIR = DATA_DIR / "evaluation"
EVAL_DIR.mkdir(parents=True, exist_ok=True)


def build_eval_set():
    with open(PROCESSED_DIR / "kb_chunks_all.json", encoding="utf-8") as f:
        chunks = json.load(f)

    eval_records = []
    for c in chunks:
        q_en, q_bn = c.get("_orig_question_en"), c.get("_orig_question_bn")
        if not q_en and not q_bn:
            continue
        for lang, q in (("en", q_en), ("bn", q_bn)):
            if not q:
                continue
            eval_records.append({
                "query": q, "language": lang, "expected_service": c["service_id"],
                "expected_topic": c["topic"], "expected_chunk_ids": [c["chunk_id"]],
                "expected_sources": [c["source_title"]],
            })

    with open(EVAL_DIR / "eval_set.json", "w", encoding="utf-8") as f:
        json.dump(eval_records, f, ensure_ascii=False, indent=2)

    print(f"Built {len(eval_records)} SELF-RETRIEVAL eval queries (memorization ceiling, not a real test).")
    from collections import Counter
    print("By language:", dict(Counter(r["language"] for r in eval_records)))
    return eval_records


if __name__ == "__main__":
    build_eval_set()
