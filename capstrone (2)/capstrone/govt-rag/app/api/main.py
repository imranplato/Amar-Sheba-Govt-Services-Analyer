# -*- coding: utf-8 -*-
"""Phase 7 production API. pip install fastapi uvicorn pydantic first
(blocked in this sandbox). Wired to app/pipeline.py, the single shared
implementation also used by scripts/demo_offline.py and
app/evaluation/run_eval.py.

v2 fix (from the technical audit): `_state` was declared but never
populated anywhere -- there was no FastAPI startup event, so `/ask`
would return its 503 "Index not loaded" branch on every request in a
real deployment. This was never caught because the API was never
actually run in the original sandbox (no network to install fastapi).
A `lifespan` handler now builds the pipeline context at startup, and
refuses to start in production if it would silently be serving mock
embeddings or a stub LLM."""
from __future__ import annotations
import time, logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, field_validator

from app.config import settings
from app.pipeline import build_context, run as run_pipeline
from app.api.security import rate_limiter, sanitize_error

logger = logging.getLogger("govt_rag.api")

_state = {"ctx": None}


@asynccontextmanager
async def lifespan(app: FastAPI):
    if settings.app_env == "production" and (
        settings.embedding_backend == "mock" or settings.llm_provider == "stub"
    ):
        raise RuntimeError(
            "Refusing to start with APP_ENV=production while EMBEDDING_BACKEND=mock or "
            "LLM_PROVIDER=stub -- this would silently serve fake retrieval/answers to real "
            "users. Set both to their real backends in .env, or unset APP_ENV for local dev."
        )
    logger.info("Building pipeline context (embedding_backend=%s, llm_provider=%s) ...",
                settings.embedding_backend, settings.llm_provider)
    _state["ctx"] = build_context(use_settings=True)
    logger.info("Pipeline context ready.")
    yield
    _state["ctx"] = None


app = FastAPI(title="Bangladesh Government Service RAG", version="0.1.0", lifespan=lifespan)

# CORS: only needed when the API is called from a browser on a
# different origin than where it's hosted -- i.e. the internet-facing
# deployment case (a public website's frontend calling this API), not
# the local-PC case (calling it from a script or the same machine).
# CORS_ALLOWED_ORIGINS is empty by default (nothing allowed) --
# explicitly list your frontend's real origin(s) in .env before
# deploying publicly. Never use "*" once real user data/cookies are
# involved.
if settings.cors_allowed_origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(settings.cors_allowed_origins),
        allow_credentials=False,
        allow_methods=["POST", "GET"],
        allow_headers=["Content-Type"],
    )


class AskRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=2000)
    language: str | None = Field(None, pattern="^(bn|en)$")

    @field_validator("question")
    @classmethod
    def no_control_chars(cls, v: str) -> str:
        cleaned = "".join(ch for ch in v if ch.isprintable() or ch.isspace())
        if not cleaned.strip():
            raise ValueError("question is empty after sanitization")
        return cleaned


class CitationOut(BaseModel):
    marker: str
    source_title: str
    source_url: str | None
    published_date: str | None
    authority_level: int


class AskResponse(BaseModel):
    answer: str | None
    language: str
    service: str | None
    sources: list[CitationOut]
    confidence: float
    grounded: bool
    abstained: bool


@app.middleware("http")
async def add_rate_limit_and_timing(request: Request, call_next):
    client_id = request.client.host if request.client else "unknown"
    if not rate_limiter.allow(client_id):
        return JSONResponse(status_code=429, content={"detail": "Rate limit exceeded"})
    start = time.time()
    response = await call_next(request)
    response.headers["X-Process-Time-Ms"] = str(round((time.time() - start) * 1000, 1))
    return response


@app.post("/ask", response_model=AskResponse)
@app.post("/api/ask", response_model=AskResponse)  # path the amar-sheba frontend calls (via its Vite /api proxy)
def ask(req: AskRequest):
    ctx = _state["ctx"]
    if ctx is None:
        raise HTTPException(status_code=503, detail="Index not loaded")
    try:
        result = run_pipeline(req.question, ctx, answer_language=req.language)
        citations = []  # populated from result["retrieved_ids"] via chunk_lookup for the response model
        # an abstained answer (knowledge-base fallback message) cites nothing
        for cid in ([] if result["abstained"] else result["retrieved_ids"]):
            c = ctx.chunk_lookup.get(cid)
            if c:
                citations.append(CitationOut(
                    marker=f"[E{len(citations) + 1}]", source_title=c.get("source_title") or "Unknown source",
                    source_url=c.get("source_url"), published_date=c.get("published_date"),
                    authority_level=c.get("authority_level", 8),
                ))
        return AskResponse(
            answer=result["answer"], language=result["detected_language"] if req.language is None else req.language,
            service=result["likely_services"][0] if len(result["likely_services"]) == 1 else None,
            sources=citations, confidence=result["confidence"],
            grounded=result["grounded"], abstained=result["abstained"],
        )
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Unhandled error in /ask")
        raise HTTPException(status_code=500, detail=sanitize_error(exc))


@app.get("/health")
def health():
    return {"status": "ok", "index_loaded": _state["ctx"] is not None}
