# -*- coding: utf-8 -*-
"""
Centralized configuration. Nothing here is hard-coded -- every value
has an env var with a safe local-dev default. See .env.example for
the full documented list.
"""
import os
from pathlib import Path
from dataclasses import dataclass

try:
    from dotenv import load_dotenv
    load_dotenv()  # no-op if python-dotenv isn't installed or no .env exists
except ImportError:
    pass

# Repo root, computed from this file's location -- never hard-coded.
# All previous versions of this project hard-coded /home/claude/govt-rag,
# which only worked inside one review sandbox. Everything now resolves
# relative to ROOT so the repo runs on any machine/CI runner.
ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = Path(os.environ.get("DATA_DIR", ROOT / "data"))


@dataclass
class Settings:
    # --- retrieval stack ---
    embedding_backend: str = os.environ.get("EMBEDDING_BACKEND", "mock")   # mock | sentence_transformers
    embedding_model: str = os.environ.get("EMBEDDING_MODEL", "BAAI/bge-m3")
    reranker_backend: str = os.environ.get("RERANKER_BACKEND", "passthrough")  # passthrough | cross_encoder
    reranker_model: str = os.environ.get("RERANKER_MODEL", "BAAI/bge-reranker-v2-m3")

    # --- vector store ---
    vector_store_backend: str = os.environ.get("VECTOR_STORE_BACKEND", "local")  # local | pgvector
    database_url: str = os.environ.get(
        "DATABASE_URL", "postgresql://govt_rag:govt_rag@localhost:5432/govt_rag"
    )

    # --- LLM ---
    llm_provider: str = os.environ.get("LLM_PROVIDER", "stub")  # stub | anthropic | openai
    llm_model: str = os.environ.get("LLM_MODEL", "claude-sonnet-5")
    anthropic_api_key: str | None = os.environ.get("ANTHROPIC_API_KEY")
    openai_api_key: str | None = os.environ.get("OPENAI_API_KEY")

    # --- retrieval tuning ---
    retrieval_candidate_k: int = int(os.environ.get("RETRIEVAL_CANDIDATE_K", 30))
    retrieval_top_k: int = int(os.environ.get("RETRIEVAL_TOP_K", 5))
    min_bm25_relevance: float = float(os.environ.get("MIN_BM25_RELEVANCE", 7.5))

    # --- API ---
    rate_limit_max_requests: int = int(os.environ.get("RATE_LIMIT_MAX_REQUESTS", 30))
    rate_limit_window_seconds: int = int(os.environ.get("RATE_LIMIT_WINDOW_SECONDS", 60))
    rate_limit_backend: str = os.environ.get("RATE_LIMIT_BACKEND", "memory")  # memory | redis
    redis_url: str = os.environ.get("REDIS_URL", "redis://localhost:6379/0")

    # --- API network binding ---
    # 127.0.0.1 = local-PC only, not reachable from other machines.
    # 0.0.0.0 = reachable over the network/internet (put behind a
    # reverse proxy with TLS -- see README "Public internet deployment").
    api_host: str = os.environ.get("API_HOST", "127.0.0.1")
    api_port: int = int(os.environ.get("API_PORT", 8000))
    cors_allowed_origins: list[str] = tuple(
        o.strip() for o in os.environ.get("CORS_ALLOWED_ORIGINS", "").split(",") if o.strip()
    )

    # --- environment ---
    app_env: str = os.environ.get("APP_ENV", "development")  # development | production

    # --- data paths ---
    kb_chunks_path: str = os.environ.get("KB_CHUNKS_PATH", str(DATA_DIR / "processed" / "kb_chunks_all.json"))
    raw_qa_path: str = os.environ.get(
        "RAW_QA_PATH", str(DATA_DIR / "raw" / "bd_govt_services_qa_dataset" / "00_master_all_qa_combined.json")
    )
    raw_overviews_path: str = os.environ.get(
        "RAW_OVERVIEWS_PATH", str(DATA_DIR / "raw" / "bd_govt_services_qa_dataset" / "00_service_overviews.json")
    )
    mouza_csv_path: str = os.environ.get(
        "MOUZA_CSV_PATH", str(DATA_DIR / "raw" / "bd_govt_services_qa_dataset" / "mouza_data_all.csv")
    )


settings = Settings()
