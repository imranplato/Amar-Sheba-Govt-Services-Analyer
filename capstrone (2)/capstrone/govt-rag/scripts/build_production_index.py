# -*- coding: utf-8 -*-
"""
Production index build: real embedder (bge-m3) + pgvector. Requires
`pip install -r requirements.txt` and a running Postgres with pgvector
(see docker/docker-compose.yml). NOT executable in the review sandbox
(no network to download the model, no DB server) -- this is what you
run in your own environment per the Phase 9 instructions in README.md.

v2 fix (from the technical audit): the metadata dict previously
excluded a few list-valued keys but still included several fields
(`service_name_en`, `agency_name_bn`, `extracted_by`, `processing_time`)
that are not columns in the kb_chunks table (see PGVECTOR_DDL in
app/indexing/vector_store.py), which would have raised a SQL error the
first time this script actually ran against a real database -- it was
never executed in the original sandbox (no DB server, no network), so
this was never caught. Now built from an explicit allow-list of real
columns instead of an exclude-list of known-bad ones.
"""
import sys, json, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.config import settings
from app.embeddings.embedder import get_embedder
from app.indexing.vector_store import PgVectorStore, KB_TABLE_COLUMNS
from app.indexing.keyword_index import BM25Index
from app.pipeline import retrievable_text


def main():
    with open(settings.kb_chunks_path, encoding="utf-8") as f:
        chunks = json.load(f)

    print(f"Loaded {len(chunks)} chunks from {settings.kb_chunks_path}")

    embedder = get_embedder(settings.embedding_backend, model_name=settings.embedding_model)
    ids = [c["chunk_id"] for c in chunks]
    texts = [retrievable_text(c) for c in chunks]

    print(f"Embedding {len(texts)} chunks with {settings.embedding_model} ...")
    vectors = embedder.encode(texts)

    print("Connecting to Postgres and upserting into pgvector ...")
    store = PgVectorStore(settings.database_url)
    # Explicit allow-list of real kb_chunks columns -- see
    # app/indexing/vector_store.py::KB_TABLE_COLUMNS / PGVECTOR_DDL.
    metadata = [{k: v for k, v in c.items() if k in KB_TABLE_COLUMNS} for c in chunks]
    store.upsert(ids, vectors, metadata)
    print(f"Indexed {len(ids)} chunks into pgvector.")

    # BM25 index is rebuilt in-process at API startup (cheap, <1s for
    # this corpus size) rather than persisted -- see app/api/main.py
    # startup wiring. For a much larger corpus, persist this instead.
    print("Done. BM25 keyword index is built at API startup from the same chunk file.")


if __name__ == "__main__":
    main()
