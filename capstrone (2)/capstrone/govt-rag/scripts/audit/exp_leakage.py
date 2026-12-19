# -*- coding: utf-8 -*-
"""Shows how much of the reported Recall@5 comes from the eval queries being
literally present in the index, and what the real /ask pipeline scores."""
import json
from _common import ROOT, build, with_question, content_only, current_ask_pipeline
from app.evaluation.metrics import evaluate_retrieval

ev = json.load(open(ROOT / "data/evaluation/eval_set.json", encoding="utf-8"))


def run(retr, label, full=False):
    res, abstained = [], 0
    for r in ev:
        if full:
            _, final, a = current_ask_pipeline(retr, r["query"])
            abstained += a.should_abstain
            ids = [c["chunk_id"] for c in final]
        else:
            ids = [h.chunk_id for h in retr.retrieve(r["query"], top_k=10)]
        res.append({"retrieved_ids": ids, "relevant_ids": r["expected_chunk_ids"]})
    m = evaluate_retrieval(res, (1, 5))
    extra = f"  abstained={abstained}/{len(ev)}" if full else ""
    print(f"{label:58} R@1={m['recall@1']:.3f} R@5={m['recall@5']:.3f} MRR={m['mrr']:.3f}{extra}")


if __name__ == "__main__":
    A, B = build(with_question), build(content_only)
    run(A, "A. As reported (question text inside the index)")
    run(B, "B. Same queries, index = answer content only")
    run(A, "C. Full /ask pipeline (policy sort + abstention)", full=True)
