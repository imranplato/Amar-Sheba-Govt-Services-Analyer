# -*- coding: utf-8 -*-
"""Runs the held-out test set (build_heldout_testset.py) through the
REAL pipeline (app/pipeline.py) -- retrieval, service filtering,
policy filtering, rerank, and the abstention gate -- unlike the
original run_eval.py, which called retriever.retrieve() directly and
skipped policy/rerank/abstention entirely. Reports retrieval metrics
on the answerable queries and abstention precision/recall on the
unanswerable ones."""
import sys, json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from app.config import DATA_DIR
from app.pipeline import build_context, run as run_pipeline
from app.evaluation.metrics import evaluate_retrieval

HELDOUT_PATH = DATA_DIR / "evaluation" / "heldout_testset_v0.json"
OUT_PATH = DATA_DIR / "evaluation" / "heldout_eval_report.json"


def main():
    with open(HELDOUT_PATH, encoding="utf-8") as f:
        records = json.load(f)

    ctx = build_context(use_settings=False)  # same mock stack as the offline demo, for comparability

    retrieval_rows, per_lang = [], {}
    service_correct = service_total = 0
    unanswerable_correctly_abstained = unanswerable_total = 0
    answerable_wrongly_abstained = answerable_total = 0
    per_query = []

    for rec in records:
        result = run_pipeline(rec["query"], ctx)
        per_query.append({
            "query": rec["query"], "language": rec["language"], "answerable": rec["answerable"],
            "abstained": result["abstained"], "retrieved_top_service": result["likely_services"],
            "top_evidence_service": result["top_evidence"][0]["service_id"] if result["top_evidence"] else None,
        })

        if rec["answerable"]:
            answerable_total += 1
            if result["abstained"]:
                answerable_wrongly_abstained += 1
            retrieval_rows.append({"retrieved_ids": result["retrieved_ids"], "relevant_ids": rec["expected_chunk_ids"]})
            per_lang.setdefault(rec["language"], []).append(retrieval_rows[-1])

            service_total += 1
            top_service = result["top_evidence"][0]["service_id"] if result["top_evidence"] else None
            if top_service == rec["expected_service"]:
                service_correct += 1
        else:
            unanswerable_total += 1
            if result["abstained"]:
                unanswerable_correctly_abstained += 1

    retrieval_metrics = evaluate_retrieval(retrieval_rows, (1, 5)) if retrieval_rows else {}
    report = {
        "n_answerable": answerable_total, "n_unanswerable": unanswerable_total,
        "retrieval_on_answerable": retrieval_metrics,
        "retrieval_by_language": {lang: evaluate_retrieval(rows, (1, 5)) for lang, rows in per_lang.items()},
        "service_top1_accuracy": round(service_correct / service_total, 3) if service_total else None,
        "false_refusal_rate_on_answerable": round(answerable_wrongly_abstained / answerable_total, 3) if answerable_total else None,
        "correct_abstention_rate_on_unanswerable": round(unanswerable_correctly_abstained / unanswerable_total, 3) if unanswerable_total else None,
        "note": (
            "n=35 is a v0 starter set proving the harness and giving a first honest number -- "
            "the technical audit recommends ~360 queries (40/service + 60 unanswerable, authored "
            "by someone other than the dataset's author) for a real capstone evaluation. Retrieval "
            "still uses the MockHashEmbedder (no semantic signal); a real bge-m3 embedder is "
            "expected to materially change these numbers, especially on Banglish queries."
        ),
        "per_query": per_query,
    }

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    print(f"Answerable: {answerable_total}  Unanswerable: {unanswerable_total}\n")
    print("=== Retrieval on answerable queries (real pipeline: policy + rerank + gate) ===")
    for k, v in retrieval_metrics.items():
        print(f"  {k}: {v:.3f}")
    print(f"\nService top-1 accuracy: {report['service_top1_accuracy']}")
    print(f"False-refusal rate on answerable queries: {report['false_refusal_rate_on_answerable']}")
    print(f"Correct-abstention rate on unanswerable queries: {report['correct_abstention_rate_on_unanswerable']}")
    print(f"\nFull report -> {OUT_PATH}")


if __name__ == "__main__":
    main()
