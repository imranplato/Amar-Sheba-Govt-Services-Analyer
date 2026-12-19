# -*- coding: utf-8 -*-
"""Shared helpers for the audit experiments. Place the audit/ folder at
<repo>/scripts/audit/ and run from the repo root, e.g.:
    python scripts/audit/exp_leakage.py
Uses the project's own modules and data/processed/kb_chunks_all.json with the
mock embedder (same stack as the README numbers)."""
import sys, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from app.indexing.keyword_index import BM25Index
from app.indexing.vector_store import LocalNumpyStore
from app.embeddings.embedder import get_embedder
from app.retrieval.hybrid import HybridRetriever
from app.retrieval.query_understanding import analyze_query
from app.retrieval.policy import apply_policy
from app.reranking.reranker import get_reranker
from app.generation.confidence import assess

CHUNKS = json.load(open(ROOT / "data/processed/kb_chunks_all.json", encoding="utf-8"))
LOOKUP = {c["chunk_id"]: c for c in CHUNKS}


def with_question(c):
    parts = [c.get("_orig_question_bn"), c.get("_orig_question_en"), c.get("content_bn"), c.get("content_en"), c.get("source_title")]
    return " ".join(p for p in parts if p)


def content_only(c):
    return " ".join(p for p in [c.get("content_bn"), c.get("content_en"), c.get("source_title")] if p)


def build(textfn=with_question):
    ids = [c["chunk_id"] for c in CHUNKS]
    texts = [textfn(c) for c in CHUNKS]
    bm = BM25Index().fit(ids, texts)
    emb = get_embedder("mock", dim=256)
    vs = LocalNumpyStore()
    vs.upsert(ids, emb.encode(texts), [{}] * len(ids))
    return HybridRetriever(bm, vs, emb, LOOKUP)


def current_ask_pipeline(retr, q, top_k=5):
    """Mirrors app/api/main.py::ask (policy re-sort + passthrough rerank + abstention)."""
    qa = analyze_query(q)
    hits = retr.retrieve(q, service_filter=qa.likely_services or None, top_k=15)
    hc = [LOOKUP[h.chunk_id] for h in hits]
    dec = {d.chunk_id: d for d in apply_policy(hc)}
    usable = [c for c in hc if dec[c["chunk_id"]].usable]
    usable.sort(key=lambda c: -dec[c["chunk_id"]].trust_score)
    final = [LOOKUP[x.chunk_id] for x in get_reranker("passthrough").rerank(q, usable, top_k=top_k)]
    raw = {h.chunk_id: h.bm25_raw_score for h in hits}
    a = assess([(c, dec[c["chunk_id"]]) for c in final], qa, retrieval_scores=raw)
    return qa, final, a
