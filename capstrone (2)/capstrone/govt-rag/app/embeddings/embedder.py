# -*- coding: utf-8 -*-
"""Embedding backends. SentenceTransformerEmbedder is production
(BAAI/bge-m3) -- not executed in this sandbox (no network). MockHashEmbedder
is a deterministic hashing-trick vector used ONLY to exercise the
hybrid-fusion code path offline; it captures no real semantics."""
from __future__ import annotations
import hashlib
import re
import numpy as np


class BaseEmbedder:
    dim: int

    def encode(self, texts: list[str]) -> np.ndarray:
        raise NotImplementedError


class SentenceTransformerEmbedder(BaseEmbedder):
    def __init__(self, model_name: str = "BAAI/bge-m3"):
        from sentence_transformers import SentenceTransformer
        self.model = SentenceTransformer(model_name)
        # Newer sentence-transformers renamed this method; fall back for older versions.
        get_dim = getattr(self.model, "get_embedding_dimension", None) or self.model.get_sentence_embedding_dimension
        self.dim = get_dim()

    def encode(self, texts: list[str]) -> np.ndarray:
        return np.asarray(self.model.encode(texts, normalize_embeddings=True))


class MockHashEmbedder(BaseEmbedder):
    """Deterministic pseudo-embedding for offline pipeline testing ONLY.
    Never use for a real deployment -- see class docstring in the
    original design notes: this is bag-of-hashed-tokens, not a trained
    semantic model."""

    def __init__(self, dim: int = 256):
        self.dim = dim

    def _hash_vec(self, text: str) -> np.ndarray:
        v = np.zeros(self.dim)
        if not text:
            return v
        tokens = re.findall(r"[\w\u0980-\u09FF]+", text.lower())
        for tok in tokens:
            h = int(hashlib.md5(tok.encode("utf-8")).hexdigest(), 16)
            idx = h % self.dim
            sign = 1.0 if (h // self.dim) % 2 == 0 else -1.0
            v[idx] += sign
        norm = np.linalg.norm(v)
        return v / norm if norm > 0 else v

    def encode(self, texts: list[str]) -> np.ndarray:
        return np.stack([self._hash_vec(t) for t in texts])


def get_embedder(backend: str = "mock", **kwargs) -> BaseEmbedder:
    if backend == "sentence_transformers":
        return SentenceTransformerEmbedder(**kwargs)
    if backend == "mock":
        return MockHashEmbedder(**kwargs)
    raise ValueError(f"Unknown embedding backend: {backend}")
