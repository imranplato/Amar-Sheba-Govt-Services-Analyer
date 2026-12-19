# -*- coding: utf-8 -*-
"""Retrieval evaluation metrics: Recall@K, Precision@K, MRR, nDCG."""
import math


def recall_at_k(retrieved_ids, relevant_ids, k):
    if not relevant_ids:
        return 0.0
    top_k = set(retrieved_ids[:k])
    return len(top_k & relevant_ids) / len(relevant_ids)


def precision_at_k(retrieved_ids, relevant_ids, k):
    if k == 0:
        return 0.0
    top_k = retrieved_ids[:k]
    return sum(1 for r in top_k if r in relevant_ids) / k


def reciprocal_rank(retrieved_ids, relevant_ids):
    for i, rid in enumerate(retrieved_ids):
        if rid in relevant_ids:
            return 1.0 / (i + 1)
    return 0.0


def ndcg_at_k(retrieved_ids, relevant_ids, k):
    def dcg(ids):
        return sum((1.0 / math.log2(i + 2)) for i, rid in enumerate(ids[:k]) if rid in relevant_ids)
    ideal = dcg(list(relevant_ids) + [None] * k)
    actual = dcg(retrieved_ids)
    return actual / ideal if ideal > 0 else 0.0


def evaluate_retrieval(results, k_values=(1, 3, 5, 10)):
    metrics = {f"recall@{k}": [] for k in k_values}
    metrics.update({f"precision@{k}": [] for k in k_values})
    metrics.update({f"ndcg@{k}": [] for k in k_values})
    metrics["mrr"] = []

    for r in results:
        relevant = set(r["relevant_ids"])
        retrieved = r["retrieved_ids"]
        for k in k_values:
            metrics[f"recall@{k}"].append(recall_at_k(retrieved, relevant, k))
            metrics[f"precision@{k}"].append(precision_at_k(retrieved, relevant, k))
            metrics[f"ndcg@{k}"].append(ndcg_at_k(retrieved, relevant, k))
        metrics["mrr"].append(reciprocal_rank(retrieved, relevant))

    return {name: (sum(vals) / len(vals) if vals else 0.0) for name, vals in metrics.items()}
