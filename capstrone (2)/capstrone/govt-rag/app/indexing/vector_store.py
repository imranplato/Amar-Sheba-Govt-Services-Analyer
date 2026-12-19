# -*- coding: utf-8 -*-
"""Vector storage. LocalNumpyStore runs in this sandbox (demo/testing
scale only). PgVectorStore is the real production path -- needs
`pip install sqlalchemy psycopg2-binary` and a running Postgres with
pgvector; not executed here (no DB server, no network in sandbox)."""
from __future__ import annotations
import numpy as np


class BaseVectorStore:
    def upsert(self, ids, vectors, metadata):
        raise NotImplementedError

    def search(self, query_vec, top_k: int = 10):
        raise NotImplementedError


class LocalNumpyStore(BaseVectorStore):
    def __init__(self):
        self.ids: list[str] = []
        self.vectors = None
        self.metadata: list[dict] = []

    def upsert(self, ids, vectors, metadata):
        self.ids = list(ids)
        self.vectors = vectors
        self.metadata = metadata

    def search(self, query_vec, top_k: int = 10):
        if self.vectors is None or len(self.ids) == 0:
            return []
        sims = self.vectors @ query_vec
        order = np.argsort(-sims)[:top_k]
        return [(self.ids[i], float(sims[i])) for i in order]


PGVECTOR_DDL = """
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS kb_chunks (
    chunk_id            TEXT PRIMARY KEY,
    parent_document_id  TEXT NOT NULL,
    version             INTEGER NOT NULL DEFAULT 1,
    content_hash        TEXT NOT NULL,
    service_id          TEXT NOT NULL,
    agency               TEXT,
    topic                 TEXT NOT NULL,
    subtopic               TEXT,
    content_bn               TEXT,
    content_en                 TEXT,
    language                     TEXT,
    source_title                  TEXT NOT NULL,
    source_url                      TEXT,
    source_type                       TEXT NOT NULL,
    authority_level                     SMALLINT NOT NULL CHECK (authority_level BETWEEN 1 AND 8),
    jurisdiction                          TEXT,
    published_date                          DATE,
    effective_from                            DATE,
    effective_to                                DATE,
    last_verified                                 DATE,
    is_stale                                        BOOLEAN NOT NULL DEFAULT FALSE,
    superseded_by                                     TEXT,
    verification_status                                 TEXT NOT NULL,
    confidence_notes                                      TEXT,
    embedding                                               vector(1024),
    created_at                                                TIMESTAMPTZ DEFAULT now(),
    updated_at                                                  TIMESTAMPTZ DEFAULT now()
);

CREATE INDEX IF NOT EXISTS kb_chunks_embedding_idx ON kb_chunks USING hnsw (embedding vector_cosine_ops);
CREATE INDEX IF NOT EXISTS kb_chunks_service_idx ON kb_chunks (service_id);
CREATE INDEX IF NOT EXISTS kb_chunks_authority_idx ON kb_chunks (authority_level);
CREATE INDEX IF NOT EXISTS kb_chunks_stale_idx ON kb_chunks (is_stale);

ALTER TABLE kb_chunks ADD COLUMN IF NOT EXISTS content_tsv tsvector
    GENERATED ALWAYS AS (to_tsvector('simple', coalesce(content_bn,'') || ' ' || coalesce(content_en,''))) STORED;
CREATE INDEX IF NOT EXISTS kb_chunks_tsv_idx ON kb_chunks USING gin (content_tsv);
"""

# Explicit allow-list of real kb_chunks columns, derived from the DDL
# above. v2 fix: build_production_index.py previously sent several
# fields that aren't columns here (service_name_en, agency_name_bn,
# extracted_by, processing_time) to an INSERT, which would fail the
# first time this ran against a real Postgres instance. Keep this list
# in sync with PGVECTOR_DDL if the schema changes.
KB_TABLE_COLUMNS = {
    "chunk_id", "parent_document_id", "version", "content_hash", "service_id", "agency", "topic",
    "subtopic", "content_bn", "content_en", "language", "source_title", "source_url", "source_type",
    "authority_level", "jurisdiction", "published_date", "effective_from", "effective_to",
    "last_verified", "is_stale", "superseded_by", "verification_status", "confidence_notes",
    "created_at", "updated_at",
}


class PgVectorStore(BaseVectorStore):
    def __init__(self, dsn: str):
        from sqlalchemy import create_engine, text
        self.engine = create_engine(dsn)
        with self.engine.begin() as conn:
            for stmt in PGVECTOR_DDL.strip().split(";\n\n"):
                if stmt.strip():
                    conn.execute(text(stmt))

    @staticmethod
    def _vec_literal(vec) -> str:
        # v2 fix: passing a Python list straight into a pgvector column
        # via a plain bound parameter is driver-dependent and untested
        # here (no DB server in this sandbox) -- pgvector's documented,
        # driver-agnostic approach is a literal string cast, which is
        # what this produces.
        return "[" + ",".join(f"{float(x):.8f}" for x in vec) + "]"

    def upsert(self, ids, vectors, metadata):
        from sqlalchemy import text
        with self.engine.begin() as conn:
            for cid, vec, meta in zip(ids, vectors, metadata):
                meta = dict(meta)
                meta["chunk_id"] = cid
                meta["embedding"] = self._vec_literal(vec)
                cols = ", ".join(meta.keys())
                placeholders = ", ".join(
                    f"CAST(:{k} AS vector)" if k == "embedding" else f":{k}" for k in meta.keys()
                )
                updates = ", ".join(f"{k} = EXCLUDED.{k}" for k in meta.keys() if k != "chunk_id")
                conn.execute(text(
                    f"INSERT INTO kb_chunks ({cols}) VALUES ({placeholders}) "
                    f"ON CONFLICT (chunk_id) DO UPDATE SET {updates}"
                ), meta)

    def search(self, query_vec, top_k: int = 10, service_filter: list[str] | None = None):
        from sqlalchemy import text
        qv = self._vec_literal(query_vec)
        where = "WHERE service_id = ANY(:svc)" if service_filter else ""
        with self.engine.begin() as conn:
            rows = conn.execute(text(
                f"SELECT chunk_id, 1 - (embedding <=> CAST(:qv AS vector)) AS score "
                f"FROM kb_chunks {where} ORDER BY embedding <=> CAST(:qv AS vector) LIMIT :k"
            ), {"qv": qv, "k": top_k, "svc": service_filter}).fetchall()
        return [(r[0], float(r[1])) for r in rows]
