# -*- coding: utf-8 -*-
"""Hybrid retrieval: BM25 + vector search fused via Reciprocal Rank
Fusion. RRF is used instead of raw score blending because BM25 and
cosine-similarity scores live on incomparable scales; RRF only needs
rank order, sidestepping that problem."""
from dataclasses import dataclass


@dataclass
class RetrievalResult:
    chunk_id: str
    fused_score: float
    bm25_rank: int | None = None
    vector_rank: int | None = None
    bm25_raw_score: float = 0.0   # raw score, not rank-based -- RRF alone
                                    # can't tell "top of a strong list" from
                                    # "top of a list where nothing matched"


def reciprocal_rank_fusion(ranked_lists: list[list[str]], k: int = 60) -> list[tuple[str, float]]:
    scores: dict[str, float] = {}
    for ranked in ranked_lists:
        for rank, doc_id in enumerate(ranked):
            scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (k + rank + 1)
    return sorted(scores.items(), key=lambda x: -x[1])


class HybridRetriever:
    def __init__(self, bm25_index, vector_store, embedder, chunk_lookup: dict):
        self.bm25 = bm25_index
        self.vector_store = vector_store
        self.embedder = embedder
        self.chunk_lookup = chunk_lookup

    def retrieve(self, query: str, service_filter: list[str] | None = None,
                 top_k: int = 10, candidate_k: int = 30) -> list[RetrievalResult]:
        # v17 fix (found in real testing): service_filter was applied AFTER
        # pulling only the global top-`candidate_k` hits -- so once the corpus
        # grew large enough (1164 -> 1854 chunks, +59%, from adding 690
        # education-board records sharing heavy vocabulary overlap with NID
        # correction questions: সংশোধন/correction, ভুল/wrong, নাম/name), those
        # new records could fill the ENTIRE global top-30 before service
        # filtering ever got a chance to run, leaving zero candidates for
        # nid_correction even though matching NID content existed. When a
        # service_filter is active, request a much larger global candidate
        # pool before filtering, so a growing corpus elsewhere can't crowd a
        # smaller service out entirely. BM25/vector search score the whole
        # corpus internally regardless of how many results are returned, so
        # asking for more back is cheap at this corpus size.
        search_k = max(candidate_k, 1000) if service_filter else candidate_k

        bm25_hits = self.bm25.score(query, top_k=search_k)
        bm25_ids = [cid for cid, _ in bm25_hits]

        q_vec = self.embedder.encode([query])[0]
        vector_hits = self.vector_store.search(q_vec, top_k=search_k)
        vector_ids = [cid for cid, _ in vector_hits]

        if service_filter:
            bm25_ids = [c for c in bm25_ids if self.chunk_lookup.get(c, {}).get("service_id") in service_filter]
            vector_ids = [c for c in vector_ids if self.chunk_lookup.get(c, {}).get("service_id") in service_filter]

        fused = reciprocal_rank_fusion([bm25_ids, vector_ids])[:top_k]
        bm25_rank = {cid: i for i, cid in enumerate(bm25_ids)}
        vector_rank = {cid: i for i, cid in enumerate(vector_ids)}
        bm25_raw = {cid: score for cid, score in bm25_hits}

        return [
            RetrievalResult(chunk_id=cid, fused_score=score, bm25_rank=bm25_rank.get(cid),
                             vector_rank=vector_rank.get(cid), bm25_raw_score=bm25_raw.get(cid, 0.0))
            for cid, score in fused
        ]
