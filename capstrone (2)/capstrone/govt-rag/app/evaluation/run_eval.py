# -*- coding: utf-8 -*-
"""Runs the SELF-RETRIEVAL eval set (build_eval_set.py) using raw
retrieval only (no policy/rerank/gate) -- this is the "memorization
ceiling" number the technical audit flagged as leaky, kept only for
before/after comparison. Use run_heldout_eval.py for the real,
non-leaky evaluation of the full pipeline."""
import sys, json, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from app.config import DATA_DIR
from app.pipeline import build_context
from app.evaluation.metrics import evaluate_retrieval

EVAL_DIR = DATA_DIR / "evaluation"


def run_eval():
    with open(EVAL_DIR / "eval_set.json", encoding="utf-8") as f:
        eval_set = json.load(f)

    ctx = build_context(use_settings=False)

    per_lang_results = {"en": [], "bn": []}
    per_service_results = {}
    t0 = time.time()

    for rec in eval_set:
        hits = ctx.retriever.retrieve(rec["query"], top_k=10)
        retrieved_ids = [h.chunk_id for h in hits]
        result = {"retrieved_ids": retrieved_ids, "relevant_ids": rec["expected_chunk_ids"]}
        per_lang_results[rec["language"]].append(result)
        per_service_results.setdefault(rec["expected_service"], []).append(result)

    elapsed = time.time() - t0

    report = {
        "n_queries": len(eval_set), "elapsed_seconds": round(elapsed, 2),
        "retrieval_stack": "BM25 (real) + MockHashEmbedder (placeholder, not semantic) via RRF fusion",
        "note": (
            "LEAKY: the query text is the exact question folded into the index (retrievable_text()). "
            "This measures memorization, not real-world retrieval. See "
            "app/evaluation/run_heldout_eval.py for the non-leaky number, and "
            "scripts/audit/exp_leakage.py for the measured gap (0.922 -> 0.445)."
        ),
        "overall": evaluate_retrieval(per_lang_results["en"] + per_lang_results["bn"]),
        "by_language": {lang: evaluate_retrieval(results) for lang, results in per_lang_results.items()},
        "by_service": {svc: evaluate_retrieval(results) for svc, results in per_service_results.items()},
    }

    with open(EVAL_DIR / "retrieval_eval_report.json", "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    print(f"Evaluated {report['n_queries']} queries in {report['elapsed_seconds']}s (LEAKY self-retrieval set)\n")
    print("=== OVERALL ===")
    for k, v in report["overall"].items():
        print(f"  {k}: {v:.3f}")
    return report


if __name__ == "__main__":
    run_eval()
