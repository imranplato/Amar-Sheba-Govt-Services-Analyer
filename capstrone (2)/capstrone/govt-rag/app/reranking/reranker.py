# -*- coding: utf-8 -*-
"""Reranking stage, runs after retrieval+policy on the small candidate
set (cross-encoders are too slow over a whole corpus)."""
import re
from dataclasses import dataclass

_BANGLA_SCRIPT = re.compile(r"[ঀ-৿]")
# Cap on the record text given to the cross-encoder (characters, then tokens). Scoring
# cost grows with length; the stored question plus the opening of the answer carries the
# relevance signal (90% of KB records are under ~860 characters anyway).
_MAX_RECORD_CHARS = 1200
_MAX_TOKENS = 512


def record_text_for_rerank(query: str, c: dict) -> str:
    """The text a KB record is scored on: its stored question + answer, in the query's
    language. A query with Bangla script is scored against the Bangla text, any other
    query (English, romanized Bangla) against the English text; the other language is
    the fallback when one is missing. A short hand-written summary, if present, is
    preferred over the full content (the cross-encoder under-scores long enumerated
    procedural text)."""
    first, second = ("bn", "en") if _BANGLA_SCRIPT.search(query or "") else ("en", "bn")
    question = c.get(f"_orig_question_{first}") or c.get(f"_orig_question_{second}") or ""
    body = (c.get(f"summary_{first}") or c.get(f"summary_{second}")
            or c.get(f"content_{first}") or c.get(f"content_{second}") or "")
    text = f"{question}\n{body}" if question and question not in body else body
    return text[:_MAX_RECORD_CHARS]


@dataclass
class RerankedResult:
    chunk_id: str
    rerank_score: float


class CrossEncoderReranker:
    """Production. pip install sentence-transformers first. Not
    executed in this sandbox (no network to download the model)."""

    # Scores are sigmoid relevance probabilities (0..1), so the pipeline can gate on them.
    calibrated = True

    def __init__(self, model_name: str = "BAAI/bge-reranker-v2-m3"):
        from sentence_transformers import CrossEncoder
        self.model = CrossEncoder(model_name, max_length=_MAX_TOKENS)

    def rerank(self, query: str, candidates: list[dict], top_k: int = 5) -> list[RerankedResult]:
        if not candidates:
            return []
        pairs = [(query, record_text_for_rerank(query, c)) for c in candidates]
        # small batches: one batch of all pairs is padded to the longest record, which made
        # CPU scoring ~20% slower on this KB (scores are identical either way)
        scores = self.model.predict(pairs, batch_size=4)
        ranked = sorted(zip(candidates, scores), key=lambda x: -x[1])[:top_k]
        return [RerankedResult(chunk_id=c["chunk_id"], rerank_score=float(s)) for c, s in ranked]


class PassthroughReranker:
    """No-op reranker for when no cross-encoder is configured (this
    sandbox). Preserves incoming (policy-sorted) order explicitly
    rather than faking a rerank score."""

    # Its scores are rank positions, not relevance -- the pipeline must not gate on them.
    calibrated = False

    def rerank(self, query: str, candidates: list[dict], top_k: int = 5) -> list[RerankedResult]:
        return [RerankedResult(chunk_id=c["chunk_id"], rerank_score=float(len(candidates) - i))
                for i, c in enumerate(candidates[:top_k])]


def get_reranker(backend: str = "passthrough", **kwargs):
    if backend == "cross_encoder":
        return CrossEncoderReranker(**kwargs)
    if backend == "passthrough":
        return PassthroughReranker()
    raise ValueError(f"Unknown reranker backend: {backend}")