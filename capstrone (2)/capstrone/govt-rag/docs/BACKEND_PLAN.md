# Amar Sheba backend: Phase 0 audit and plan

- **Date:** 2026-10-14
- **Scope:** read-only audit of `govt-rag` and of this machine, plus the plan for Phases 1 to 7.
- **Code changed in Phase 0:** none. The only files written are this plan and the evidence files listed in `docs/evidence/INDEX.md`.
- **Secrets:** none appear in this document. Where a secret is described, only a status is given: present, empty, weak, default, or committed.

> **Status (updated 2026-10-14, Phase 0 addendum):**
> 1. **Frontend handoff received** in `docs/frontend/` (no `earlier-plan/`). §4 is now **Addendum A** and §8 is now **Addendum B**, both at the end of this document. They replace the provisional versions.
> 2. **Git:** the full `.gitignore` is written and dry-run checked (`docs/evidence/phase-0-gitignore-check.txt`). You can now run `git init` yourself (steps in §11, D2).
>
> **Corrected facts. These replace the brief (`docs/BACKEND.md`) wherever the two differ:**
> - `data/processed/kb_chunks_all.json` holds **1,862 records** (chunks), not 1,854.
> - `run()` defaults are **`top_k=10, candidate_k=20`**, not 5 and 15. `RagService` keeps these values.
> - Everything else in the brief's "facts read from the code" list was confirmed (§3.1).

---

## 1. Environment check

| Tool | Found | Status |
|---|---|---|
| Python | 3.13.7 (64-bit), the only interpreter (`py -0`) | OK, meets "3.12 or newer". Whether all new dependencies install and pass on 3.13 is **unverified** until Phase 1. |
| Virtual environment | **none**: packages are installed into the global Python | Recommend creating `.venv` (decision D3). |
| Git | 2.55.0 | Installed, but **this folder is not a repository** (blocker 2). |
| Docker / Docker Compose | **not installed** | Docker files will be written but marked **unverified** (decision 10). |
| PostgreSQL | **18 (native)**, Windows service `postgresql-x64-18`, running | `psql` is not on PATH (it lives in `C:\Program Files\PostgreSQL\18\bin`). **Listens on all interfaces**: see finding S2. |
| Mailpit | not installed | Download the Windows binary into a git-ignored `tools\` folder in Phase 1. |
| Ollama | 0.40.3, listening on `127.0.0.1:11434` only | OK (local only). |
| Node | 22.20.0 | Not needed here; relevant for Part 2. |
| Disk | about 37 GB free on C: | OK (10 GB required). `data/` is 118 MB. |
| RAM | 15.8 GB total, **about 1 GB free** when checked | Tight. A `python.exe` (PID 21884) listening on `127.0.0.1:8000` held about **4.7 GB** working set. This is most likely the existing RAG server; the command line was not inspected. |

Python packages already installed globally (relevant ones): fastapi 0.141.1, starlette 1.7.0, uvicorn 0.53.0, pydantic 2.13.5, pydantic-settings 2.15.0, SQLAlchemy 2.0.54, psycopg2-binary 2.9.13, pgvector 0.5.0, sentence-transformers 6.1.0, torch 2.14.0, transformers 5.17.0, numpy 2.5.3, httpx 0.28.1, pytest 9.1.1, pillow 12.3.0, python-dotenv 1.2.3, rank-bm25 0.2.2, anthropic 1.8.0, openai 3.19.2, redis 8.1.0.

**Missing for the planned stack:** alembic, psycopg (v3), argon2-cffi, ruff, bandit, pip-audit, detect-secrets.

**Your options**
- **Database:** use the native PostgreSQL 18 already running (recommended now), or install Docker Desktop to use the compose file. Both are supported by `scripts\dev.ps1`.
- **Mail:** use the Mailpit binary in `tools\` (recommended), or Mailpit in Docker if you install it.

## 2. Current state of `govt-rag`

### Structure
- `app/api/main.py` is the FastAPI app. `app/api/security.py` holds the rate limiter and error sanitizer. `app/config.py` holds the settings: a dataclass that reads `os.environ` at import and calls `load_dotenv()`. It is **not** pydantic-settings.
- `app/pipeline.py` runs the pipeline. The rest of the RAG lives in `app/retrieval/`, `app/indexing/`, `app/embeddings/`, `app/reranking/` and `app/generation/`.
- Supporting code: `app/evaluation/`, `app/ingestion/`, and `app/tools/mouza_lookup.py` (a CLI, not used by the API).
- `tests/` holds 13 unittest modules with about 99 `def test` functions. They are run with `python -m unittest discover -s tests`.
- `scripts/` and **about 60 one-off fix and diagnosis scripts in the repository root** (`apply_*.py`, `diag_*.py`, `check_*.py`, …). The root also holds large dumps (`cert_records_dump*.txt` at about 1.9 MB each, `*_for_summary.json`).
- **Backup copies of source modules sit inside the package**, e.g. `app/generation/direct.py.backup_before_fee_note_fix.py` and `app/pipeline.pre_topk_bump_backup.py`. Several backups of `kb_chunks_all.json` sit in `data/processed/`.
- `chat.html` is a standalone test page that calls `http://127.0.0.1:8000/ask`.
- `docker/Dockerfile` and `docker/docker-compose.yml` exist. There is no `.dockerignore`.

### Endpoints (verified by reading the code; not run in Phase 0)

| Method and path | Handler | Notes |
|---|---|---|
| `POST /ask` | plain `def ask` ✔ | Body: `question` (1–2000 characters, control characters stripped), `language` (`^(bn|en)$`, optional). Returns `AskResponse` (see §4.3). Returns 503 if the index is not loaded and 500 with a generic message on error. |
| `GET /health` | `def health` ✔ | `{"status":"ok","index_loaded":bool}` |
| `/docs`, `/redoc`, `/openapi.json` | FastAPI defaults | **Enabled in every environment.** |

### Existing security controls
- **Startup guard:** in production, the lifespan refuses to start with `EMBEDDING_BACKEND=mock` or `LLM_PROVIDER=stub` ✔.
- **Rate limiter:** see §3.6.
- **CORS:** added only when `CORS_ALLOWED_ORIGINS` is non-empty, with `allow_credentials=False`, methods GET and POST, and only the `Content-Type` header.
- **Errors:** `sanitize_error` always returns a fixed string ✔. The stack trace goes only to `logger.exception`.
- **Validation:** the Pydantic model above. There is no request body-size limit; the whole body is read before `max_length` is checked.
- **Security headers:** none, apart from `X-Process-Time-Ms`.

### Security findings

The `.env` audit was done by a script that printed only key names and a classification, never a value. The evidence is in `docs/evidence/phase-0-audit.txt`.

| # | Severity | Finding | Required action |
|---|---|---|---|
| S1 | **High** | **The folder is not under Git, and `.gitignore` covers only the embedding cache files.** It does not cover `.env`, `.venv`, `tools/`, uploads, `__pycache__`, the root dumps or the data backups. The first `git add .` would commit `.env`. Git history therefore **could not be checked** (N/A rather than clean). | Before any `git init`, add a full `.gitignore` (Phase 1). Then confirm with `git status` that `.env` is ignored. |
| S2 | **High** | **The native PostgreSQL 18 has `listen_addresses = '*'`** and is listening on `0.0.0.0:5432` and `[::]:5432`. This violates decision 9. `pg_hba.conf` only allows `127.0.0.1/32` and `::1/128` (scram-sha-256), so remote logins are rejected today, but the port is reachable on the network. | You set `listen_addresses = 'localhost'` in `C:\Program Files\PostgreSQL\18\data\postgresql.conf` as administrator, then restart the service (instructions in Phase 1). |
| S3 | **High** | **`DATABASE_URL` in `.env` uses the default credentials.** The value is identical to `.env.example`, the password is short and weak, and the same credentials are hard-coded in `docker/docker-compose.yml` and printed in `README.md`. Treat them as public and compromised. **Unverified:** whether this role exists in the native PostgreSQL 18, and whether it is a superuser. | Do not reuse this role. Phase 1's `scripts/db_setup.sql` creates a new limited role with a password you type. Rotate or drop `govt_rag`. |
| S4 | **High** | **Docker setup:** `ports: "5432:5432"` and `"8000:8000"` bind the database and the API on all interfaces. `POSTGRES_PASSWORD` is a hard-coded default. There is no `.dockerignore`, so `COPY . .` would **bake `.env`**, data backups and dumps into the image. The image runs as **root**. It uses `python:3.11-slim`, but the code is developed on 3.13. Requirements are unpinned. The API service has no health check. `version:` is obsolete. Since Docker is not installed, it is unclear whether an image was ever built or shared. | Rewrite in Phases 1 and 6: ports bound to `127.0.0.1`, secrets from env or secret files, `.dockerignore`, non-root user, multi-stage build, pinned dependencies. |
| S5 | **Medium** | **`CORS_ALLOWED_ORIGINS=*` in `.env`.** Credentials are off, so no cookies can leak, but any website can send `/ask` traffic from visitors' browsers (cost and abuse). | An explicit allow-list (Phase 1). With the one-domain layout and Caddy, production needs no cross-origin access at all. |
| S6 | **Medium** | **The rate limiter is keyed on `request.client.host`.** Behind a reverse proxy every user would share the proxy's IP, giving one 30-per-minute bucket for the whole site. It is in memory and per process, lost on restart, applies to `/health` too, and its key dictionary grows without bound (memory growth under many IPs). | PostgreSQL-backed limiter. Client IP is taken from `X-Forwarded-For` only when the request comes from a configured trusted proxy (Phase 1). |
| S7 | **Medium** | **The Ollama read timeout is 900 s per read**, so one slow model can hold a worker thread for a very long time. There is no connect timeout separate from it and no overall deadline. | Replace in Phase 5 (§6.5). |
| S8 | **Medium** | **OpenAPI docs are exposed in production**, there are **no security headers**, and there is **no body-size limit**. | Phase 1 middleware and production settings. |
| S9 | **Medium** | **The project lives in a OneDrive-synced folder**, so `.env` (and any future production secret) is copied to Microsoft's cloud. Today `.env` holds no provider keys, only the weak default database URL. | Keep real production secrets out of this folder (DEPLOYMENT.md). For development it is acceptable once S3 is fixed. |
| S10 | Low | `requirements.txt` uses `>=` ranges and pulls unused, high-surface packages: `anthropic`, `openai`, `redis`, `pdfplumber`, `beautifulsoup4`, `psycopg2-binary`, `pgvector`. | Pinned and justified requirements (decision D9). |
| S11 | Low | `chat.html`'s `esc()` does not escape quotes, and `href` accepts any URL scheme, including `javascript:`. The data comes from the project's own knowledge base, so the risk is low. It is a local test page only. | Fix or exclude from the deployment (Phase 6). |
| S12 | Low | The `X-Process-Time-Ms` header exposes timing on every response. | Keep only in development. |
| S13 | Low | Backup `.py` copies inside `app/` and about 60 root scripts would ship in an image and confuse imports and reviews. | Move out of the deployable tree with `.dockerignore` and an `archive/` folder (decision D12). Do not delete. |
| S14 | Info | `ANTHROPIC_API_KEY` and `OPENAI_API_KEY` are **empty**. No provider keys were found in `.env` or as hard-coded literals in `*.py`, `*.yml` or `*.html`. | Nothing to rotate for provider keys, unless a key was used and later removed from `.env` (unknown; please confirm). |
| S15 | Info | Ollama (`127.0.0.1:11434`) and the running API (`127.0.0.1:8000`) are bound to localhost. `pg_hba.conf` uses scram-sha-256. | Good. Keep it this way. |

No `eval`, `exec`, `shell=True`, `pickle` or `yaml.load` calls were found in `app/` or `scripts/`. The grep matches were all on `evaluate_retrieval`.

## 3. RAG inventory

Everything below was found by reading the code; **nothing was executed** in Phase 0.

### 3.1 Verification of the brief's facts

| Claim in the brief | Result |
|---|---|
| The lifespan builds `ctx = build_context(use_settings=True)` | ✔ Confirmed. The result is stored in the module-level `_state["ctx"]`. |
| `POST /ask` is a plain `def`; `GET /health` exists | ✔ |
| `run(question, ctx, answer_language=None, top_k=5, candidate_k=15)` | ✘ **Differs.** The real defaults are **`top_k=10, candidate_k=20`**, and the retriever is always called with an internal `candidate_k=30`, which becomes 1000 when a service filter is active. `/ask` relies on these defaults. The settings `RETRIEVAL_TOP_K`, `RETRIEVAL_CANDIDATE_K` and `MIN_BM25_RELEVANCE` are **not read anywhere** outside `config.py`. |
| `ANSWER_MODE`, default `direct` | ✔ It is read from `os.environ` **on every request** (`pipeline.py:394`), so it can be switched without a restart. Any value other than `llm` means direct. |
| `analyze_query` returns `likely_services`; `SERVICE_KEYWORDS` has 10 ids | ✔ The 10 ids: `driving_license`, `nid_registration`, `nid_correction`, `epassport`, `online_gd`, `ereturn`, `vehicle_ownership_tax`, `education_certificate_correction`, `land_development_tax`, `land_mutation_records`. |
| Ollama `urlopen(..., timeout=900)` | ✔ `generator.py:67`. Streaming, so the timeout applies **per read**. |
| In-memory limiter, 30 requests per 60 s, keyed by IP | ✔ Configurable with environment variables. A Redis variant also exists. |
| `kb_chunks_all.json` has **1,854** chunks | ✘ **It has 1,862** (the file was changed on 10 Oct). Per service: education_certificate_correction 1003, online_gd 558, driving_license 94, land_development_tax 64, ereturn 60, nid_correction 26, epassport 22, nid_registration 18, land_mutation_records 14, vehicle_ownership_tax 2, **platform 1** (not a `SERVICE_KEYWORDS` id). Verification status: provider_asserted 1838, needs_review 20, verified 3, unverified 1. |
| A unittest suite exists | ✔ Two modules (`test_nid_gap_audit`, `test_nid_paraphrase`) call `build_context`. See the side effect in 3.2. **I did not run the suite** in Phase 0. Phase 1 runs it first and saves the result as the baseline. |

### 3.2 Index loading and first-request latency
- Loading happens **at startup in the lifespan**, not at import. Imports only read environment variables and `.env` (cheap).
- `build_context(use_settings=True)` does the following in order:
  1. Loads the JSON.
  2. Fits BM25 in pure Python.
  3. Constructs `SentenceTransformer("BAAI/bge-m3")` (a model of about 2.2 GB).
  4. Loads or computes embeddings through the per-chunk hash cache.
  5. Constructs `CrossEncoder("BAAI/bge-reranker-v2-m3")` (also large).
- **Side effect:** step 4 **rewrites** `embeddings_<backend>_manifest.json` and `_vectors.npy` on every start. The data directory must therefore be writable, and two processes starting together could race on these files. The new worker must **never** import the RAG.
- **Startup time and first-request time are unknown.** Phase 1 measures both and adds a warm-up call.

### 3.3 Thread safety (read, not run)
- **Read-only after construction:** `BM25Index.score`, `LocalNumpyStore.search` and `HybridRetriever.retrieve`. They allocate new arrays per call.
- **Constants only:** the module-level structures in `direct.py`, `query_understanding.py` and `pipeline.py`. No `global` mutation was found.
- **Uses torch modules from multiple threads:** `SentenceTransformer.encode` and `CrossEncoder.predict` for inference. This usually works, but it is **not documented as thread-safe**, and parallel calls on CPU compete for the same cores.
- **Holds the GIL:** BM25 scoring is a pure-Python loop over all documents for each query term, so threads add latency rather than throughput.
- **Conclusion:** treat the pipeline as "safe to call concurrently, but no faster". Cap concurrency with a semaphore (default **2**), and Phase 5 runs a concurrency test against the golden set.

### 3.4 Where the data lives, and adding or removing a record
- **Source of truth:** `data/processed/kb_chunks_all.json`, a list of chunks keyed by `chunk_id`, with fields such as `service_id`, `content_bn/en`, `source_title`, `source_url`, `verification_status`, `is_stale` and `superseded_by`.
- **Adding or removing a record:** edit the JSON (today done with one-off scripts that write backups first), then **restart**. The incremental embedding cache re-embeds only the changed chunks.
- **There is no hot reload and no database.** `pgvector` support exists, but `.env` uses `VECTOR_STORE_BACKEND=local`.

### 3.5 Answer modes
- **`direct`** (the default) uses `answer_direct` and builds the answer from the records alone, without an LLM.
- **`llm`** uses `answer_query` with the generator chosen by `LLM_PROVIDER`. `.env` sets `ollama` with `OLLAMA_MODEL=llama3.1:8b`; `LLM_MODEL` is ignored for Ollama.
- **Ollama timeout:** 900 s per streamed read, and no overall deadline.
- **Logging:** the generator prints timing only, never content ✔. No `print` or `logger` call logs a question or an answer ✔.

### 3.6 Rate limiter behaviour
- **Mechanism:** an HTTP middleware applied to **every** route. It keeps a sliding window of timestamps per `request.client.host` and returns 429 `{"detail":"Rate limit exceeded"}`.
- **Problems:** it is per process, reset on restart, and wrong behind a proxy. Keys are never evicted.
- **Configuration:** it reads its settings from `os.environ` at import, separately from `Settings`.

### 3.7 Memory at startup
- **Not measured** in Phase 0.
- **Indirect evidence:** the process on `127.0.0.1:8000` held about **4.7 GB**. Two large models plus torch is consistent with that.
- **Consequence:** every additional uvicorn worker process loads its own copy. On a 16 GB machine this rules out `--workers 4` (as the README suggests for Path B).
- **Plan:** one API process, a thread pool, and a semaphore. Phase 1 records the measured resident memory in evidence.

### 3.8 Service ids: 10 backend ids against the frontend's 7

The 7 frontend ids are now **confirmed** from `docs/frontend/API_CONTRACT.md` ("Service ids"), which `utils/announcementInput.js` also validates against. The contract's "TODO: confirm with backend" about the mapping is resolved by this table.

| Frontend id | Backend ids (all exist in `SERVICE_KEYWORDS` ✔) |
|---|---|
| `nid` | `nid_registration`, `nid_correction` |
| `passport` | `epassport` |
| `driving` | `driving_license` |
| `landtax` | `land_development_tax` (see D8 on `land_mutation_records`) |
| `gd` | `online_gd` |
| `ereturn` | `ereturn` |
| `edu` | `education_certificate_correction` |
| *(none)* | `vehicle_ownership_tax` (2 chunks), `land_mutation_records` (14). These are reachable only when the question names them, never by hint. |

## 4. Contract map

**Superseded by Addendum A** (end of this document), written after the frontend handoff arrived. The provisional endpoint list and error shape that stood here were replaced. In particular, the error code is `VALIDATION` (not `VALIDATION_ERROR`), and the paths follow `API_CONTRACT.md` (for example `GET /api/auth/session`, not `/api/auth/me`).

## 5. Architecture

### 5.1 Module layout
I recommend the brief's default: a new package **`backend/`** next to `app/`, which imports `app.pipeline`. `app/api/main.py` keeps working unchanged until Phase 6.

```
backend/
  main.py            # create_app(): lifespan, middleware, routers
  config.py          # pydantic-settings; production validation of secrets
  db.py              # SQLAlchemy engine + session dependency (psycopg 3)
  models/            # ORM: user, session, token, conversation, announcement, file, outbox, audit, ratelimit
  schemas/           # Pydantic request/response models (no ORM leakage)
  routers/           # auth, users, conversations, announcements, admin, files, ask, ops
  services/          # business logic (auth, history, announcements, storage, email)
  security/          # passwords, sessions, csrf, authz deps (public/require_user/require_admin), headers, ratelimit, redaction
  rag/               # RagService seam, service-hint table, concurrency gate
  workers/outbox.py  # `python -m backend.workers.outbox`
  cli.py             # `python -m backend.cli create-admin --email …`
  migrations/        # Alembic
tests_backend/       # pytest (unittest suite stays in tests/)
scripts/ dev.ps1 test.ps1 check.ps1 db_setup.sql
```

The package name `backend` is decision D11.

### 5.2 PostgreSQL schema (first draft; columns are finalized once the contract arrives)
All primary keys are UUIDv4 and all timestamps are `timestamptz` in UTC.

| Table | Purpose and notable columns |
|---|---|
| `users` | `email` (citext, unique), `email_verified_at`, `password_hash`, `role` (`user` or `admin`, CHECK), `display_name` (length-limited), `password_changed_at`, `disabled_at`, `created_at` |
| `sessions` | `token_hash` (sha256, unique), `user_id`, `csrf_hash`, `created_at`, `last_seen_at`, `expires_at`, `revoked_at`, coarse `user_agent` |
| `email_tokens` | `purpose` (`verify` or `reset`), `token_hash`, `user_id`, `expires_at`, `used_at` |
| `conversations` | `user_id`, `client_id` (validated `^c_[A-Za-z0-9_-]{1,64}$`), `title`, `messages` (JSONB, capped count and size), `created_at`, `updated_at`. UNIQUE(`user_id`, `client_id`). A trigger or service enforces at most 200 per user. |
| `announcements` | `title`, `body`, `status` (`draft` or `published`), `source_url` (http/https CHECK), `published_at`, `created_by`, `updated_by` (admin responses only), timestamps |
| `files` | `announcement_id`, `kind` (`pdf` or `attachment`), `storage_key` (UUID), `display_name` (sanitized), `content_type`, `size_bytes`, `sha256` |
| `outbox` | `kind`, `to_user_id`, `to_email`, `template`, `params` (JSONB, no secrets beyond the one-time link), `status`, `attempts`, `not_before`, `sent_at`, `last_error_code`, `dedupe_key` (unique, for Phase 8) |
| `audit_log` | `actor_user_id`, `action`, `target_type`, `target_id`, `at`, `request_id` (no contents and no personal data) |
| `rate_limits` | `bucket_key` (route class + client), `window_start`, `count`. PRIMARY KEY(`bucket_key`, `window_start`). |

### 5.3 Migrations
- **Alembic.** Migrations are written by hand and reviewed, with autogenerate used only as a diff aid. One revision per phase.
- **Role separation:** a **separate migration role** (DDL) and an **application role** (DML on its tables only). `scripts/db_setup.sql` creates both, plus a test database. You run it yourself as superuser.

### 5.4 Sessions
- An opaque random 256-bit token sits in an `HttpOnly; Secure; SameSite=Lax; Path=/` cookie. In production it is named `__Host-session`, which forces Secure, no Domain and Path=/.
- The database stores only `sha256(token)`.
- **Timeouts:** 30 minutes idle sliding with a 7-day absolute limit by default (configurable).
- **Revocation:** rotated at login, revoked on logout, revoked for all sessions on password change, reset or "log out everywhere".
- **CSRF:** a `csrf_token` cookie readable by JavaScript, checked against the `X-CSRF-Token` header on every non-GET request. It is bound to the session through `csrf_hash`, which is the double-submit pattern plus a server-side check.

### 5.5 Outbox and worker
- The request handler inserts an outbox row **in the same transaction** as the action. The worker loops: `SELECT … FOR UPDATE SKIP LOCKED LIMIT n`, builds the message with `email.message.EmailMessage` (headers checked for CR and LF), sends through `smtplib` with a timeout, and marks the row sent.
- **Verification and reset emails are at most once:** the row is marked `sending` before SMTP and is **not** retried after an ambiguous failure, so the user requests another.
- The worker also prunes expired sessions, tokens and old rate-limit windows.
- It **never** imports the RAG, so its memory stays small.

### 5.6 How `RagService` is created and shared
- It is created **once** in the FastAPI lifespan and stored on `app.state.rag`.
- Routes reach it through a dependency. Nothing slow runs at import.
- `/ready` stays false until the context is built and the warm-up question has been answered.
- **There is one API process.** Additional uvicorn workers would duplicate about 4.7 GB each (D10).

## 6. RAG integration design

### 6.1 The seam
```python
class RagService:
    def __init__(self, ctx: PipelineContext, max_concurrency: int, ...): ...
    def ask(self, question: str, language: str | None, service_hint: str | None) -> AskResult  # same fields as today's AskResponse
    def warm_up(self) -> None
    def ready(self) -> bool
```
It moves the response-building code now in `main.py::ask` (citations from `retrieved_ids`, the `service` rule, the `language` rule) into one place, so `/ask` and `/api/ask` cannot drift apart. It calls `run()` with today's defaults (`top_k=10`, `candidate_k=20`).

### 6.2 Golden baseline
- **Before any change**, about 30 questions go through the **current** pipeline in direct mode with the real backends from `.env`. They cover Bangla, English and Banglish; all 10 services; fees, documents, steps and time; ambiguous questions; at least 5 out of scope; greetings; and the personal-data and status gates.
- For each question, `service`, `abstained` and the source titles are saved to `tests/golden/ask_baseline.json`.
- The golden test then asserts the same values through `RagService`.
- **It requires the real models**, so it is marked `@pytest.mark.slow` and runs in `test.ps1`, with a skip only when `EMBEDDING_BACKEND=mock` and a stated reason.

### 6.3 `/api/ask` and the `/ask` alias
- `POST /api/ask` is declared `public` with an optional user.
- **Recommendation (D7):** keep `/ask` as an alias that **uses the same handler, limits and logging**, so `chat.html` and old scripts keep working, but **Caddy does not route it**, so it is local only. Remove it once Part 2 ships.

### 6.4 `service_hint`
- **Validation:** an enum of the 7 frontend ids. Anything else returns 422.
- **Mapping:** the table in §3.8, kept as a constant in `backend/rag/service_hint.py`.
- **Implementation:** this needs one small, opt-in change to the RAG. `run()` gains a keyword-only `service_hint_ids: list[str] | None = None`. Only when `qa.likely_services` is empty **and** the greeting and pre-gate checks have passed does it set `qa.likely_services = service_hint_ids`, before retrieval.
- **Effect:** a service named in the question always wins; "hi" with a hint still gets the greeting; `None` behaves exactly as today. The golden test proves the last point.

### 6.5 Concurrency and timeouts
- **Concurrency gate:** a `threading.BoundedSemaphore(RAG_MAX_CONCURRENCY=2)` taken with a short wait (`RAG_QUEUE_WAIT_S=2`). When the wait fails, the API returns **503 with `Retry-After`**.
- **Ollama timeout:** the 900 s is replaced by a configurable connect timeout (5 s), a per-read timeout (10 s), and an overall deadline (`LLM_DEADLINE_S=20`) checked inside the streaming loop. *(Corrected in the addendum: the frontend aborts after 30 s, `AbortSignal.timeout(30000)` in `api/chat.js`, so the whole `/api/ask` request must finish well under 30 s. The earlier 60 s would always lose the race.)* Any timeout or error falls back to the **direct-mode answer**; if that also fails, a clean 503.
  - The change is limited to `OllamaGenerator`, with old defaults kept when the new environment variables are absent. This keeps the change minimal.
  - A Python thread cannot be killed, so the deadline must live inside the loop.
- **Production default:** `ANSWER_MODE=direct`, enforced through settings validation (warn if `llm`).

### 6.6 Indexing announcements later (Phase 5.7, off by default)
- **When:** on publish, if `RAG_INDEX_ANNOUNCEMENTS=true`.
- **What:** PDF text is extracted (adding `pypdf` with a justification at that point) into chunks with `source_type=announcement`, `parent_document_id=<announcement uuid>`, `verification_status=needs_review` and provenance fields.
- **How:** the chunks are added to an **overlay** list in `RagService`: an in-memory BM25 and vector index merged with the base index. The base JSON is never edited.
- **Removal:** unpublish, delete and edit remove the overlay chunks by `parent_document_id`.
- **Failure handling:** indexing runs after commit, and a failure is logged and never blocks publishing.
- **Not yet decided:** whether the existing policy layer treats `needs_review` the way we want. Phase 5 checks it.

## 7. Threat model

### Assets
User accounts and password hashes; session tokens; chat history (it may contain NID numbers, names and addresses even though the gate warns against it); email addresses; the admin role; announcements (public trust: a forged government notice is the worst case); uploaded files; the RAG answers' integrity; server resources (CPU and RAM for the models); secrets (DB password, SMTP credentials).

### Actors
- **Guest:** anonymous internet user.
- **User:** signed-in.
- **Other user:** signed in, targeting someone else's data.
- **Admin.**
- **Compromised admin account.**
- **Malicious uploader:** an admin or an attacker with a stolen admin session.
- **Prompt injector:** through a question or a future indexed PDF.
- **Email squatter:** registers with another person's email.
- **Bot or scraper:** cost and DoS.
- **Network attacker:** on public Wi-Fi.
- **Insider with server access.**

### Top 20 threats

| # | Threat | Mitigation |
|---|---|---|
| T1 | Credential stuffing and brute force on login | Per-account and per-IP throttling with backoff in PostgreSQL; argon2id; generic errors |
| T2 | Account enumeration (login, register, reset) | Identical responses and timing (dummy hash); reset always returns 202 |
| T3 | Session theft or fixation | HttpOnly Secure `__Host-` cookie; new token at login; hashed storage; idle and absolute expiry |
| T4 | CSRF on state-changing routes | SameSite=Lax plus a session-bound `X-CSRF-Token` header; CORS allow-list |
| T5 | IDOR on conversations | `WHERE user_id = :me` inside every query; 404 for others; matrix test |
| T6 | Privilege escalation to admin | Role only in the database, set only by the CLI; never read from the request; `require_admin` on each admin route, verified by the enumeration test |
| T7 | Forged or defaced announcement | Admin-only with an audit log; drafts invisible; `sourceUrl` http/https only; frontend never renders HTML |
| T8 | Malicious PDF or attachment (polyglot, zip bomb, SVG script, EXIF leakage) | Magic bytes plus content type; xlsx structure, entry and size limits, `vbaProject.bin` rejected; images re-encoded with Pillow and decompression-bomb limits; no SVG; `nosniff`; `Content-Disposition` |
| T9 | Path traversal through file names | UUID storage keys; the user's name is display text only; no user input in paths |
| T10 | Stored XSS through any text field | Output is JSON only; strict CSP on API responses; frontend renders text, not HTML (Part 2 rule) |
| T11 | Prompt injection to change facts or leak the system prompt | Direct mode has no LLM by default; in LLM mode, citation validation and abstention; abuse tests (Phase 5); indexed announcements stay `needs_review` |
| T12 | RAG resource exhaustion (CPU, RAM) | Question length cap; guest and user rate limits; semaphore with 503; Ollama deadline; single process |
| T13 | Huge request bodies or slowloris | Body-size middleware; Caddy `request_body` limit and timeouts |
| T14 | Someone registers with another person's email | Verification required before any non-verification email; unverified accounts expire; the token is single-use |
| T15 | Password-reset token theft or reuse | 256-bit, hashed, 30-minute expiry, single use; revokes all sessions |
| T16 | SQL injection | ORM or bound parameters only; ruff and bandit rules; banned-pattern check |
| T17 | Secrets leak (git, image, logs, OneDrive) | `.gitignore` and `.dockerignore`; detect-secrets; log redaction; production refuses weak secrets; rotation runbook |
| T18 | Sensitive data in logs (questions, chats, tokens) | Structured logging with an allow-list of fields; redaction filter; log-capture tests |
| T19 | Database exposed to the network | `listen_addresses=localhost`; compose binds 127.0.0.1; the app role is not a superuser; Caddy is the only public port |
| T20 | Email header injection or SMTP abuse | `EmailMessage`, CR/LF rejected in headers; only fixed templates; per-user send limits; outbox in a single worker |

## 8. Endpoint authorization table

**Superseded by Addendum B** (end of this document). The provisional table below is kept only for comparison. **Do not build from it.**

<details><summary>Provisional table (obsolete)</summary>

| Endpoint (proposed) | Auth | Ownership | Rate limit (default) | Body limit |
|---|---|---|---|---|
| `GET /health` | public | – | none (cheap) | – |
| `GET /ready` | public (returns only booleans) | – | 60/min/IP | – |
| `POST /api/ask` (and the local `/ask` alias) | public, optional user | – | guest 10/min, user 30/min, plus the semaphore | 8 KB |
| `POST /api/auth/register` | public | – | 5/hour/IP | 4 KB |
| `POST /api/auth/login` | public | – | 10/15 min/IP and 5/15 min/account, with backoff | 4 KB |
| `POST /api/auth/logout` | require_user | own session | – | 1 KB |
| `POST /api/auth/logout-all` | require_user | own sessions | – | 1 KB |
| `GET /api/auth/me` | require_user | self | – | – |
| `PATCH /api/users/me` | require_user | self | 20/hour | 4 KB |
| `DELETE /api/users/me` (password required) | require_user | self | 5/hour | 4 KB |
| `POST /api/auth/verify-email` | public (token) | the token's user | 20/hour/IP | 1 KB |
| `POST /api/auth/resend-verification` | require_user | self | 3/hour/account | 1 KB |
| `POST /api/auth/password-reset/request` | public | – | 3/hour/email-hash and 10/hour/IP | 1 KB |
| `POST /api/auth/password-reset/confirm` | public (token) | the token's user | 10/hour/IP | 4 KB |
| `GET /api/conversations` | require_user | `user_id = me` | 60/min | – |
| `GET /api/conversations/{clientId}` | require_user | `user_id = me`, else 404 | 60/min | – |
| `PUT /api/conversations/{clientId}` (upsert) | require_user | `user_id = me` | 60/min | 256 KB |
| `PATCH /api/conversations/{clientId}` (rename) | require_user | `user_id = me` | 60/min | 2 KB |
| `DELETE /api/conversations/{clientId}` | require_user | `user_id = me` | 60/min | – |
| `GET /api/announcements`, `GET /api/announcements/{id}` | public | published only (a draft is a 404) | 120/min/IP | – |
| `GET /api/files/{id}` | public, optional user | the owning announcement is published, or the caller is an admin | 120/min/IP | – |
| `GET /api/admin/announcements` (all, including drafts) | require_admin | – | 120/min | – |
| `POST`, `PATCH`, `DELETE /api/admin/announcements[/{id}]` | require_admin | – | 60/min | 32 KB |
| `POST /api/admin/announcements/{id}/pdf` and `/attachments` | require_admin | – | 20/min | 5 MB (configurable) |
| `POST /api/admin/demo-reset` | require_admin, **development mode only** (not registered in production) | – | – | – |
| `GET /internal/metrics` | require_admin, or bound to localhost and not proxied | – | – | – |

</details>

## 9. Production requirements people forget

| Item | Launch-blocking? | Plan |
|---|---|---|
| Email verification | **Yes** | Phase 2. Needs a real SMTP provider plus SPF, DKIM and DMARC (Phase 7 docs). |
| Password reset | **Yes** | Phase 2. |
| Account deletion (and a data export, as a courtesy) | **Yes** (deletion); export later | Phase 2, in one transaction. |
| Abuse and cost control on `/api/ask` | **Yes** | Phase 5: rate limits, semaphore, length cap, direct mode. |
| Backups and a **tested** restore | **Yes** | Phase 6: `pg_dump` plus uploads, a restore test with a log. |
| Monitoring and alerting (5xx, worker failures, disk, uptime) | **Yes** (basic) | Phase 6. |
| Content verified against official sources, or a visible "unverified" label | **Yes** | 1,838 of 1,862 chunks are only `provider_asserted`. |
| "Not an official government website" notice | **Yes** | Frontend copy (Part 2 lists it). |
| Legal and privacy review (Bangladesh) | **Yes** | PRIVACY.md is a draft for a qualified reviewer. |
| Secret rotation of everything ever in `.env`, compose or the README | **Yes** | The DB credentials, at minimum (S3). |
| Log retention and rotation | Later (before scale) | Phase 6. |
| Data export (download my data) | Later | – |
| Admin two-factor authentication | Later, strongly advised | Out of scope now; documented as a known limitation. |
| Unverified-account cleanup job | Later | Worker, Phase 2 or 6. |

## 10. Privacy inventory

| Data | Where | Why | Retention (proposed) | Logged? |
|---|---|---|---|---|
| Email | `users` | login, verification, reset | until account deletion; unverified accounts deleted after 7 days | No (redacted; hashed bucket keys only) |
| Display name | `users` | UI | until deletion | No |
| Password hash (argon2id) | `users` | auth | until deletion | Never |
| Session token hash, coarse user agent, timestamps | `sessions` | auth | expiry plus 7 days | No token |
| Verification and reset token hashes | `email_tokens` | flows | expiry plus 7 days | No |
| **Chat history** (may include personal identifiers the user typed) | `conversations` | user feature | until the user deletes it or the account; cap 200 | **Never** |
| Questions sent to `/api/ask` | memory only | answering | not stored server-side (only the user's own history when signed in) | **Never**: length, language, service, flags and duration only |
| Client IP | `rate_limits` keys and access logs | abuse control | rate-limit windows pruned within a day; access logs 14 days | IP in access logs only (decision D13) |
| Outbox rows (email, template, link) | `outbox` | delivery | deleted 7 days after sending | No bodies |
| Admin actions | `audit_log` | accountability | 1 year | ids only |
| Announcements and files | `announcements`, `files`, the uploads directory | public content | until deleted | – |

## 11. Decisions for you

The brief's "Decisions already made" are **not challenged**. One clarification: an `.xlsx` cannot hold macros by design (that is `.xlsm`). The validator still rejects any `xl/vbaProject.bin` entry and any macro-enabled content type, as defense in depth.

| # | Decision | Recommended default |
|---|---|---|
| **D1** | **Provide the frontend handoff** (`docs/frontend/…`). §4 and the final §8 are then completed as a short Phase 0 addendum before Phase 1. | Required. Phase 1 can technically start without it (it touches no contract endpoints), but I recommend completing §4 first. |
| **D2** | **Git:** add the hardened `.gitignore` first, then you run `git init`, check `git status` shows no `.env`, and commit yourself. | Yes, at the start of Phase 1. I write the `.gitignore`; you run the git commands. |
| **D3** | **Virtual environment:** create `.venv` with Python 3.13.7 and install pinned requirements there, rather than into the global Python. | `.venv` on 3.13. If any dependency fails, I report and propose 3.12. |
| **D4** | **Database and mail for development:** native PostgreSQL 18 plus the Mailpit binary in `tools\`; Docker files written but marked unverified. | Native. |
| **D5** | **Fix `listen_addresses`** to `localhost` (you edit and restart the service as administrator). | Do it before Phase 1. |
| **D6** | **Database roles:** stop using `govt_rag`. `db_setup.sql` creates `amar_migrator` and `amar_app` (limited) plus a test database; you type the passwords. Also tell me whether `govt_rag` exists on PG 18 and whether it is a superuser. | New roles; rotate or drop `govt_rag`. |
| **D7** | **`/ask` alias:** keep it, sharing the handler and limits, for local use only and not routed by Caddy; remove after Part 2. | Keep as a local alias. |
| **D8** | **`landtax` hint:** map only to `land_development_tax` (per the brief), or also to `land_mutation_records` (14 chunks about land records)? | Only `land_development_tax`, as in the brief. Revisit with eval data. |
| **D9** | **Requirements:** add a pinned `requirements/base.txt` (RAG runtime plus backend) and `requirements/dev.txt` (pytest, ruff, bandit, pip-audit, detect-secrets). Leave the old `requirements.txt` as a documented legacy file. Unused `anthropic`, `openai`, `redis`, `pdfplumber`, `bs4` and `psycopg2-binary` drop out of the new pins, so cloud LLM providers would need an explicit opt-in. | Yes. |
| **D10** | **One API process** (no `--workers N`) because of the about 4.7 GB of model memory; concurrency comes from the semaphore and the thread pool. | Yes, `RAG_MAX_CONCURRENCY=2`. |
| **D11** | **Package name:** `backend` (CLI: `python -m backend.cli create-admin --email …`). | `backend`. |
| **D12** | **Clean-up without deleting:** move the about 60 root fix and diagnosis scripts, root dumps and `*.backup*.py` copies into `archive/` (git-ignored, or committed separately as you prefer), and exclude them from images. This moves files but changes no RAG logic. | Yes, in Phase 1, as a separate listed step, **only after** the baseline unittest run and the golden baseline (`tests/golden/ask_baseline.json`) are saved. After the move, both are re-run and must match. |
| **D13** | **IP addresses in access logs:** keep them for 14 days (abuse investigation), or store a truncated or hashed IP only. | Truncated IP (/24 for IPv4, /48 for IPv6) in app logs; Caddy access logs with full IP for 14 days. |
| **D14** | **Session timeouts:** 30 minutes idle and 7 days absolute. | As stated. |

Your answers, the defaults applied, and the new decisions D15 to D21 that the contract raised are in **Addendum C**.

---

# Phase 0 addendum (2026-10-14): contract map, authorization table, decisions

**Read for this addendum:**
- `docs/frontend/API_CONTRACT.md`, `PHASE_G.md` and `PHASE_G_NOTES.md`.
- Every file in `docs/frontend/api/` (including `mock/`).
- Every file in `docs/frontend/utils/` that touches the API, validation or chat, and `docs/frontend/ChatBot.jsx`.

**Duplicates:** `docs/frontend/api/api/` and `docs/frontend/utils/utils/` are byte-identical copies of their parent folders (checked with `cmp`). Only the outer copies are referenced below. See D21.

**No code was changed.** Files changed: this document, `.gitignore` (D2), and the evidence files.

## Addendum A. Contract map (replaces §4)

### A.1 Conventions that apply to every endpoint

**Base and format**
- Every endpoint lives under `/api` (plus `/health` and `/ready`).
- Bodies are JSON in UTF-8, except the two announcement write endpoints, which take `multipart/form-data`.
- Timestamps are ISO 8601 UTC. Announcement dates are `YYYY-MM-DD`.

**Error body.** It is the contract's shape plus a request id:
```json
{ "error": { "code": "VALIDATION", "message": "Invalid announcement", "fields": { "titleBn": "required" }, "requestId": "…" } }
```
- `message` is a fixed English sentence per code. It never contains input values, exception text or stack traces.
- **FastAPI's default 422 handler must be replaced.** Its body echoes the submitted `input` (it would echo a password back) and does not match the contract.

**Error codes.**
- The frontend already knows: `EMAIL_TAKEN`, `INVALID_CREDENTIALS`, `UNAUTHENTICATED`, `FORBIDDEN`, `NOT_FOUND`, `VALIDATION`, `PAYLOAD_TOO_LARGE`, `UNSUPPORTED_MEDIA`.
- The backend adds:

| Code | Status |
|---|---|
| `RATE_LIMITED` | 429 + `Retry-After` |
| `BUSY` | 503 + `Retry-After` |
| `CSRF_FAILED` | 403 |
| `INTERNAL` | 500 |
| `EMAIL_NOT_VERIFIED` | 403 (D15) |
| `TOKEN_INVALID` | 400 |
| `LIMIT_REACHED` | 409 (D17, D18) |

- `utils/apiErrors.js` maps any unknown code to `errGeneric`, so the new codes degrade safely until Part 2 maps them.

**Field error codes (stable, machine-readable).** The contract asks for these instead of the mock's UI keys (`errRequired`):

| Code | Meaning |
|---|---|
| `required` | missing or blank |
| `too_long` | over the length limit |
| `too_short` | under the length limit |
| `invalid` | wrong format or value |
| `scheme` | URL is not `http:` or `https:` |
| `min_one` | at least one item required |
| `date` | not a real `YYYY-MM-DD` date |
| `limit` | too many items |
| `too_large` | file over the size limit |
| `unsupported` | file type not allowed |
| `common_password` | password is on the common-password list |

Field names follow the frontend form: `name`, `email`, `password`, `titleBn`, `titleEn`, `summaryBn`, `summaryEn`, `issuerBn`, `issuerEn`, `services`, `type`, `date`, `sourceUrl`, `status`, `pdf`, `attachments`, `title`, `messages`, `memo`.

**Cookies**
- **Session cookie:** `__Host-session` in production (`session` in development, where there is no HTTPS). `HttpOnly; Secure; SameSite=Lax; Path=/`.
- **CSRF cookie:** `csrf_token`, readable by JavaScript. `Secure; SameSite=Lax; Path=/`.
- Both cookies are rotated at login and at registration.

**CSRF rule.** It applies to every request that is not `GET`, `HEAD` or `OPTIONS`:
1. `Origin` (or `Referer` when `Origin` is absent) must be on the allow-list. Otherwise the request gets 403 `CSRF_FAILED`. This also covers requests made without a session (login, register, ask, resolve, password reset), which closes login CSRF.
2. If a session cookie is present, `X-CSRF-Token` must equal the session-bound token. Otherwise the request gets 403 `CSRF_FAILED`.

**Who the client is**
- **Client IP:** taken from `X-Forwarded-For` only when the request comes from a configured trusted proxy.
- **Per-user limits:** keyed on the session's user id.
- **Per-account limits:** keyed on `HMAC(server key, normalised email)`. The address itself is never stored in the bucket key.

**Response codes the frontend relies on**
- `401` is treated as "signed out".
- A guest calling an admin endpoint gets `401` and a non-admin gets `403`. This is the contract's rule; the mock answers `FORBIDDEN` for both.

### A.2 Auth (`api/auth.js`)

`User` response = `{ id, name, email, lang, role, createdAt }`.
- `id` is the user's UUID.
- No hash, no session data and no verification timestamp.

| Function | Method and path | Request (limits) | Success | Errors |
|---|---|---|---|---|
| `getSession()` | `GET /api/auth/session` | cookie only | `200 User`, or `200 null` when signed out. An invalid or expired cookie also gives `200 null` and clears the cookie. Re-issues `csrf_token` if it is missing. | none |
| `register(data)` | `POST /api/auth/register` | `name` 1–80 characters after trimming, no control characters. `email` up to 254, trimmed and lowercased, simple syntax check. `password` 10–128 (decision 1) and not on the common-password list. `lang` `bn` or `en` (default `bn`). Any other field is ignored, **including `role`**. | Contract: `201 User` plus session. **Recommended: see D15** (`202`, no session, identical for new and existing emails). | `409 EMAIL_TAKEN` (contract only; removed under D15), `422 VALIDATION`, `429` |
| `login(data)` | `POST /api/auth/login` | `email` up to 254, `password` up to 128 (no minimum at login). | `200 User`, a new session (any old session from the cookie is revoked) and a new `csrf_token`. | `401 INVALID_CREDENTIALS` (same body and timing for an unknown email and a wrong password). `403 EMAIL_NOT_VERIFIED`, only after a correct password (D15). `429` |
| `logout()` | `POST /api/auth/logout` | cookie | `204`. Revokes the session and clears both cookies. No session also gives `204`. | none (contract) |
| `updateProfile(data)` | `PATCH /api/auth/profile` | `name?` 1–80, `lang?` `bn` or `en`. `role` and every other field are ignored. | `200 User` | `401`, `422` |
| `deleteAccount()` | `DELETE /api/auth/account` | Contract: no body. **Recommended (D16):** `{ password }`. | `204`, clears the cookies. One transaction deletes the user, sessions, email tokens, conversations and outbox rows. Audit rows keep only the bare actor UUID (no personal data). | `401`, `401 INVALID_CREDENTIALS` (D16) |

**Added by the backend (not in the contract; the frontend screens come later, see Part 2 of the brief):**

| Endpoint | Request | Success | Notes |
|---|---|---|---|
| `POST /api/auth/verify-email` | `{ token }` (43 characters, base64url) | `204` | `400 TOKEN_INVALID` for a used, expired or unknown token. The token is single-use and hashed, and expires in 24 h. |
| `POST /api/auth/resend-verification` | `{ email }` | always `202` | No enumeration. Only sends if the account exists and is unverified. |
| `POST /api/auth/password-reset/request` | `{ email }` | always `202` | No enumeration. The token expires in 30 minutes. |
| `POST /api/auth/password-reset/confirm` | `{ token, password }` | `204` | Revokes **all** of the user's sessions. `400 TOKEN_INVALID`, `422`. |
| `POST /api/auth/logout-all` | cookie | `204` | Revokes every session of the caller. |

The contract says "password reset is out of scope for the demo". The brief makes it launch-blocking (G7).

### A.3 Chat history (`api/history.js`)

`Conversation` = `{ id, title, createdAt, updatedAt, memo, messages }`.
- `id` is the client's `c_…` id. Decision 3: the internal UUID is never exposed.
- `messages` and `memo` are stored as opaque JSONB and returned exactly as received.

| Function | Method and path | Request (limits) | Success | Errors |
|---|---|---|---|---|
| `listConversations()` | `GET /api/conversations` | – | `200 Conversation[]`, newest `updatedAt` first, at most 200 (decision 4). Full objects, as in the contract; see D17. | `401` |
| `getConversation(id)` | `GET /api/conversations/{id}` | `id` must match `^c_[A-Za-z0-9_-]{1,64}$`. A malformed id gets `404` (no difference from a missing one). | `200 Conversation` | `401`, `404 NOT_FOUND` |
| `saveConversation(conv)` | `PUT /api/conversations/{id}` | See the limits below. | `200 Conversation`, for both insert and update (contract). `createdAt` is kept from the first save; `updatedAt` is set to now. | `401`, `409 LIMIT_REACHED` (D17, D18), `413`, `422` |
| `renameConversation(id, title)` | `PATCH /api/conversations/{id}` | `{ title }` 1–120 characters after trimming | `200 Conversation`. `updatedAt` is **not** changed. | `401`, `404`, `422` (blank) |
| `deleteConversation(id)` | `DELETE /api/conversations/{id}` | – | `204` | `401`, `404` |

**Limits on `PUT`:**
- **`title`:** up to 120 characters. Blank becomes `"Untitled"`, as in the mock.
- **`createdAt`:** ISO 8601. If it is in the future (beyond 5 minutes of clock skew) or invalid, it is replaced by now.
- **`memo`:** a JSON object, at most 4 KB serialised.
- **`messages`:** an array of at most 200 objects. Each object is at most 16 KB serialised, with JSON nesting depth at most 8.
- **Whole body:** at most 256 KB.
- **`id` in the body:** ignored if it equals the path id. A different id gets `422`.

**Ownership:** every query includes `user_id = :session_user` and `client_id = :id`, with `UNIQUE(user_id, client_id)`, so two users can use the same client id without colliding.

**Size note:** `ChatBot.jsx` spreads the whole reply into each bot message (`{ from: "bot", ...res }`), so **`memo` is copied into every bot message**. A RAG reply also stores parsed `md` blocks plus `sources`. Phase 3 measures the largest golden-set reply against the 16 KB per-message limit before fixing that limit.

### A.4 Announcements (`api/announcements.js`)

**Public `Announcement`:**
```
{ id, title:[bn,en], summary:[bn,en], issuer:[bn,en], services, type, date, sourceUrl,
  sample, status, createdAt, updatedAt, hasPdf, pdfUrl, pdfName, pdfSize, attachments }
```
- **`updatedBy`** is admin responses only (decision 5).
- **`id`:** the announcement UUID. A malformed id gets `404`.
- **`pdfUrl`:** `/api/files/{fileId}`, also in list results (the contract asks for this).
- **`attachments`:** `[{ id, name, size, kind, mime, url }]`, with `url` set to `/api/files/{fileId}`.
- **`sample`:** always `false`. The server starts with no sample items (G19).

**Public**

| Function | Method and path | Request (limits) | Success | Errors |
|---|---|---|---|---|
| `listAnnouncements(p)` | `GET /api/announcements` | **Query parameters:** `service` (one of the 7 ids) and `type` (one of the 5); an unknown value matches nothing, as in the mock. `q` up to 100 characters. `page` and `pageSize` are clamped: page 1 to 1000, pageSize 1 to 50, default 10. | `200 { items, total, page, pageSize, hasMore }`. **Published only**, newest `date` first, ties broken by newest `createdAt`. `q` uses NFC, lowercase, and every word must appear in title, summary or issuer in either language. It runs as bound parameters with escaped `LIKE` wildcards. | `422` (`q` too long) |
| `getAnnouncement(id)` | `GET /api/announcements/{id}` | – | `200 Announcement` | `404` for a missing item and **for a draft**, unless the caller is an admin |
| `resolveAnnouncements(ids)` | `POST /api/announcements/resolve` | `{ ids }`: at most 100 unique strings of up to 64 characters each | `200 [{ id, available, announcement }]`. A draft, deleted, unknown or malformed id gives `available: false`, never an error. | `422` (more than 100 ids, or not a list) |

**Admin.** Every endpoint answers `401` without a session and `403 FORBIDDEN` for a non-admin, and writes an audit row on success.

| Function | Method and path | Request (limits) | Success | Errors |
|---|---|---|---|---|
| `listAllAnnouncements(p)` | `GET /api/admin/announcements` | the public filters plus `status` (`draft` or `published`) | `200` list including drafts, newest `updatedAt` first, with `updatedBy` | `401`, `403` |
| `createAnnouncement(input, pdf, {attachments})` | `POST /api/admin/announcements` | `multipart/form-data` with these parts: `data` (JSON, up to 32 KB), an optional `pdf`, and up to 5 `attachments`. Validation is listed below. | `201 Announcement` | `401`, `403`, `413`, `415`, `422` |
| `updateAnnouncement(id, patch, pdf, opts)` | `PUT /api/admin/announcements/{id}` | **Multipart, as for create.** `data` holds only the fields being changed, plus `removePdf` and `removeAttachmentIds` (at most 5 ids). A new `pdf` part wins over `removePdf`. `attachments` parts are added. Kept plus added attachments may be at most 5 (`422`, `attachments: limit`). | `200 Announcement` | `401`, `403`, `404`, `413`, `415`, `422` |
| `setAnnouncementStatus(id, status)` | `PATCH /api/admin/announcements/{id}/status` | `{ status }`: `draft` or `published` | `200 Announcement` | `401`, `403`, `404`, `422` |
| `deleteAnnouncement(id)` | `DELETE /api/admin/announcements/{id}` | – | `204`. The files are deleted after the commit. | `401`, `403`, `404` |
| `resetDemoAnnouncements()` | **no endpoint** | – | – | The mock only. The contract says it has **no** endpoint, which supersedes the brief's development-only demo reset (G18). |

**Validation**

The rules mirror `utils/announcementInput.js`:
- `title` and `issuer`: both languages required, at most 200 characters each.
- `summary`: both languages required, at most 1000 characters each.
- `services`: at least one, unique, each one of the 7 ids.
- `type`: one of `notice`, `gazette`, `circular`, `deadline`, `press`.
- `date`: a real `YYYY-MM-DD` date.
- `sourceUrl`: empty, or an `http:` or `https:` URL of at most 2048 characters with no whitespace or control characters.
- `status`: `draft` or `published`, default `draft`.
- Server-owned fields are ignored if sent: `id`, `createdAt`, `updatedAt`, `updatedBy`, `sample`.

**Files**
- **PDF:** must start with `%PDF-` **and** have the part type `application/pdf`. Otherwise `415`.
- **Attachments:** `.xlsx`, `.png`, `.jpg` (and `.jpeg`, D20), `.webp`, validated by content, as in brief Phase 4.
- **Size:** at most 5 MB per file, checked while streaming. Too large gives `413`.

**Order of work.** Everything is validated before anything is stored. Files go to a temporary name first and are renamed after the commit. A failure removes the temporary files. Replaced and removed files are deleted only after the commit.

**Files endpoint (all announcement files)**

`GET /api/files/{fileId}` with an optional `?download=1`.
- **Visibility:** the parent announcement must be published, or the caller must be an admin. Otherwise `404`.
- **PDF:** served `inline`, or as `attachment` with `download=1`.
- **Images:** served `inline`, with the type of the re-encoded image.
- **`.xlsx`:** always served as `attachment`.
- **Headers:** an exact `Content-Type`, `X-Content-Type-Options: nosniff`, and `X-Frame-Options: SAMEORIGIN` with `frame-ancestors 'self'` (this endpoint only, decision 6).
- **Download for signed-in users only:** see D19.

### A.5 Chat and `/api/ask` (`api/chat.js`, `utils/ragAnswer.js`, `ChatBot.jsx`)

**How the frontend calls the RAG today**
- `askAssistant(question, {sid, gid}, memo)` is the only entry point.
- With `VITE_USE_RAG=true` it sends `POST /__rag/ask {question}`. This is a **development-only** path: Vite proxies it, and production builds never take it.
- The request carries a **30 s** `AbortSignal` timeout.
- On any failure, or a reply that cannot be used, it falls back to the local engine (`utils/chatEngine.js`).
- `memo` stays in the browser and is **never** sent.

**What the adapter (`mapRagResponse`) needs from the response**
- `answer`: a **non-empty string**. A `null` or blank answer means the frontend falls back to the local engine.
- `language`: mapped through `{ bangla: "bn", banglish: "bn", english: "en" }`, with anything else becoming `"en"`.
- `sources[]`: each with `marker`, `source_title` and `source_url`. A link is shown only for `https://` URLs.
- The adapter ignores `service`, `confidence`, `grounded`, `abstained`, `published_date` and `authority_level`. The backend still returns the full `AskResponse` **unchanged** (brief Phase 5):
```json
{ "answer": "string|null", "language": "bn|en|mixed|banglish", "service": "string|null",
  "sources": [{"marker":"[E1]","source_title":"…","source_url":"…|null","published_date":"…|null","authority_level":0}],
  "confidence": 0.0, "grounded": true, "abstained": false }
```

**The `/api/ask` endpoint**

| | |
|---|---|
| **Path** | `POST /api/ask` |
| **Request** | `question` 1–500 characters after NFC normalisation and control-character removal. `language?` `bn` or `en`. `service_hint?` one of the 7 ids (anything else gets `422`). |
| **Success** | `200 AskResponse` |
| **Errors** | `422`, `429 RATE_LIMITED`, `503 BUSY` with `Retry-After`, `500 INTERNAL` |
| **Auth** | `public`, with an optional user |

**Inconsistencies found**

| # | Problem | Fix |
|---|---|---|
| I1 | **Language codes do not match.** `/ask` returns `bn`, `en`, `mixed` or `banglish` (`app/retrieval/query_understanding.py:299-315`). The adapter expects `bangla`, `banglish` or `english`, so a **Bangla answer is labelled `en`**, and so is `mixed`. | Frontend (Part 2): add `bn → bn`, `en → en`, `mixed → bn` to `LANGS`. The backend shape stays unchanged. |
| I2 | **The client gives up after 30 s.** | The whole `/api/ask` must finish in under about 25 s: queue wait 2 s, LLM deadline 20 s, then the direct-mode fallback. §6.5 is corrected. |
| I3 | **Abstention may be invisible.** If an abstention returns `answer: null` or an empty string, the user silently gets a local keyword-engine reply instead of the RAG's "I don't know". The pre-gate path returns a message (`app/pipeline.py:161`); the main path passes `result.get("answer")` through (`app/pipeline.py:417`). Whether it can be empty is **unverified**. | The golden baseline (Phase 1) records it. If it can be empty, Part 2 should show a fixed "no answer found" text instead of falling back. |
| I4 | **No length cap in the chat box.** The chat input has no `maxLength` (none found in `ChatBot.jsx`), so a question over 500 characters gets `422` and falls back to local. | Part 2: the API layer skips the backend for questions over the limit. |
| I5 | **`gid` is not used.** `context.sid` is the frontend service id and becomes `service_hint`. `context.gid` (the guide) is not used by the backend. | None needed. |
| I6 | **The comment in `api/chat.js` is stale.** It describes a "Go + RAG backend" at `/api/chat` with `{question, service, guide, memo}`. | The real endpoint is `/api/ask` with `{question, language?, service_hint?}`. There is no `/api/chat` and no `memo` on the server. |

### A.6 Gaps and inconsistencies in `API_CONTRACT.md`

| # | Gap or inconsistency | Resolution |
|---|---|---|
| G1 | Password minimum is 8 (`validate.js`, the mock, the contract) | 10 (decision 1); the frontend changes in Part 2 |
| G2 | Attachments include `.xls` and `.gif` | Narrowed (decision 2). `.jpeg` per D20 |
| G3 | File URLs are `/files/announcements/…` | `/api/files/{fileId}` (decision 6) |
| G4 | `updatedBy` is in the public `Announcement` | Admin only (decision 5) |
| G5 | `register` returns `409 EMAIL_TAKEN` and signs the user in at once. This enumerates accounts and conflicts with email verification (brief). | D15 |
| G6 | `deleteAccount` has no re-authentication | D16 |
| G7 | "Password reset is out of scope for the demo" | In scope and launch-blocking (§9); endpoints in A.2 |
| G8 | Mock errors use `details.fields` with UI keys; the contract uses `error.fields` with machine codes | Machine codes as in A.1; Part 2 maps them |
| G9 | No error codes for 429, 503, CSRF or 500 | New codes in A.1 |
| G10 | The mock answers a guest on an admin route with `FORBIDDEN` | `401` (the contract's rule) |
| G11 | The conversation list returns full messages with no size limits | D17 and the limits in A.3 |
| G12 | Behaviour for the 201st conversation is undefined | D18 |
| G13 | No length limits on `name`, `title`, `memo` or `messages` | Set in A.2 and A.3 |
| G14 | `createdAt` is supplied by the client | Kept from the first save, clamped (A.3) |
| G15 | `PUT /api/admin/announcements/{id}` is actually a partial update | Kept as written (no frontend change); documented |
| G16 | "Download PDF is login-only" is left to the server | D19 |
| G17 | The announcement id format is unspecified (the mock uses `ann_…`) | Server UUIDs. Saved items pointing at mock seed ids resolve to `available: false`. |
| G18 | `resetDemoAnnouncements` has no endpoint, but the brief planned a development-only one | No endpoint at all (the contract wins: smaller surface) |
| G19 | `sample` and the seed data | The server stores no seeds; `sample` is always `false`. The frontend's `[SAMPLE]` seeds stay mock-only. |
| G20 | "Service ids: TODO, confirm with backend" | Resolved: §3.8 mapping, confirmed against `SERVICE_KEYWORDS` |
| G21 | Multipart parsing needs **`python-multipart`**. FastAPI requires it for form and file parts, and decision 7 does not list it. | Add it pinned and justified in Phase 4. Parse with explicit limits (`max_files=6`, `max_fields=4`, `max_part_size`) and stream files to disk. |
| G22 | The attachment size limit reuses the PDF's 5 MB, so one request can carry 1 PDF plus 5 attachments, about 30 MB | A per-route body cap of 31 MB on the two admin write routes only, plus 5 MB per file. Every other route keeps a small cap (Addendum B). |
| G23 | `logout` lists no errors | `public` and idempotent (`204` even without a session) |
| G24 | Requests carry no CSRF header today | Part 2's `request.js` sends `X-CSRF-Token` on every non-GET request (brief Part 2) |

### A.7 Items that were unseen, now resolved or still open

**Resolved from `utils/`, `api/` and `ChatBot.jsx`**
- **Frontend service ids:** the 7 ids are confirmed.
- **RAG response mapping:** `ragAnswer.js` (see A.5 and I1).
- **Conversation id format:** `"c_" + base36(time) + 6 base36 characters` (`chatSession.js`). It fits `^c_[A-Za-z0-9_-]{1,64}$`.
- **Shape saved to history:** `toConversation()` produces `{ id, title, createdAt, memo, messages }`.
- **Service context in the chat:** `{ sid, gid }` from the route.
- **Validation rules:** announcement fields, PDF magic bytes, attachment magic bytes, and `safeHttpUrl` for URLs.
- **Display-name sanitising:** `sanitizeFileName`. The server mirrors it.
- **Login timing:** the mock already hashes a dummy value for an unknown email. The server does the same with argon2.

**Still unseen (not in the handoff)**
- `src/data/services.js` and `src/data/announcements.js`. The ids and the 5 types are taken from the contract text.
- The chat-session hook or `AuthContext` that calls `history.js`. It decides whether the list's `messages` are used (D17).
- `BotMessage.jsx` and `HistoryPanel.jsx`. That RAG text is never rendered as HTML is stated in `ragAnswer.js` but not seen in the renderer.
- `vite.config.js` (the `/__rag` proxy) and the i18n strings.

## Addendum B. Endpoint authorization table (replaces §8)

**Reading the table**
- **Declaration** is the single FastAPI dependency the route-enumeration test checks: `public`, `require_user` or `require_admin`. "Optional user" means `public` plus a lookup of the current session that never fails.
- **CSRF** is the rule in A.1:
  - **O** means the Origin check only.
  - **O+T** means the Origin check, plus the token check whenever a session cookie is present.
  - A dash means none (GET).
- **Rate limits** live in PostgreSQL. A `429` always carries `Retry-After`.

| Route | Declaration | Ownership or visibility rule | Rate limit (default) | Body cap | CSRF |
|---|---|---|---|---|---|
| `GET /health` | public | – | none (cheap, no database) | – | – |
| `GET /ready` | public | Returns booleans only (database, index) | 60/min/IP | – | – |
| `POST /api/ask` | public, optional user | – | guest 10/min and 100/day per IP; user 30/min per user; plus the concurrency semaphore (`503 BUSY`) | 8 KB | O+T |
| `POST /ask` (local alias, D7) | public | Same handler, limits and logging as `/api/ask`. **Not routed by Caddy.** | as `/api/ask` | 8 KB | O+T |
| `GET /api/auth/session` | public, optional user | the caller's own user only | 120/min/IP | – | – |
| `POST /api/auth/register` | public | – | 5/hour and 20/day per IP | 4 KB | O |
| `POST /api/auth/login` | public | – | 10 per 15 min per IP, 5 per 15 min per account, exponential backoff | 4 KB | O |
| `POST /api/auth/logout` | public, optional user | revokes only the session in the cookie | 60/min/IP | 1 KB | O+T |
| `POST /api/auth/logout-all` | require_user | `user_id = me` | 10/hour/user | 1 KB | O+T |
| `PATCH /api/auth/profile` | require_user | the session's user only; the request carries no user id | 20/hour/user | 4 KB | O+T |
| `DELETE /api/auth/account` | require_user | `user_id = me`; password re-check (D16) | 5/hour/user | 1 KB | O+T |
| `POST /api/auth/verify-email` | public | the token's user only | 20/hour/IP | 1 KB | O |
| `POST /api/auth/resend-verification` | public | – (always `202`) | 3/hour/account, 10/hour/IP | 1 KB | O |
| `POST /api/auth/password-reset/request` | public | – (always `202`) | 3/hour/account, 10/hour/IP | 1 KB | O |
| `POST /api/auth/password-reset/confirm` | public | the token's user only | 10/hour/IP | 4 KB | O |
| `GET /api/conversations` | require_user | `WHERE user_id = me` | 120/min/user | – | – |
| `GET /api/conversations/{id}` | require_user | `user_id = me AND client_id = id`, else `404` | 120/min/user | – | – |
| `PUT /api/conversations/{id}` | require_user | `user_id = me`, with the user id from the session only; caps of 200 conversations and 5 MB per user | 60/min/user | 256 KB | O+T |
| `PATCH /api/conversations/{id}` | require_user | `user_id = me`, else `404` | 60/min/user | 2 KB | O+T |
| `DELETE /api/conversations/{id}` | require_user | `user_id = me`, else `404` | 60/min/user | – | O+T |
| `GET /api/announcements` | public | `status = 'published'` inside the query | 120/min/IP | – | – |
| `GET /api/announcements/{id}` | public, optional user | published, or the caller is an admin; else `404` | 120/min/IP | – | – |
| `POST /api/announcements/resolve` | public | published only (`available: false` otherwise) | 60/min/IP | 8 KB | O+T |
| `GET /api/files/{fileId}` | public, optional user | the parent is published, or the caller is an admin; else `404` | 120/min/IP | – | – |
| `GET /api/admin/announcements` | require_admin | – | 120/min/user | – | – |
| `POST /api/admin/announcements` | require_admin | `createdBy` and `updatedBy` come from the session | 20/min/user | 31 MB (5 MB per file, 32 KB `data`) | O+T |
| `PUT /api/admin/announcements/{id}` | require_admin | as above | 20/min/user | 31 MB | O+T |
| `PATCH /api/admin/announcements/{id}/status` | require_admin | as above | 60/min/user | 1 KB | O+T |
| `DELETE /api/admin/announcements/{id}` | require_admin | – | 60/min/user | – | O+T |
| `/docs`, `/redoc`, `/openapi.json` | public, **development mode only** | Not registered in production | – | – | – |

**Removed compared with the provisional §8**
- **`POST /api/admin/demo-reset`:** the contract defines no endpoint for it (G18).
- **`GET /api/auth/me`:** replaced by `GET /api/auth/session`.
- **`PATCH /api/users/me`:** replaced by `PATCH /api/auth/profile`.
- **`DELETE /api/users/me`:** replaced by `DELETE /api/auth/account`.
- **`GET /internal/metrics`:** moves **off the public app**. Phase 6 serves metrics from a separate small listener bound to `127.0.0.1` that is not proxied, so it never appears in `app.routes` and needs no session.

**Default for every other request**
- An unknown path gets `404`.
- The default body cap is 16 KB.
- A wrong method gets `405`.

**Tests that enforce this table**
- **Phase 1:** the enumeration test (every route has exactly one declaration).
- **Phase 6:** the matrix test (guest, user A, user B and admin, against every route).

## Addendum C. Decisions: your answers and the defaults applied

**Your answers**

| # | Status |
|---|---|
| D1 | **Done.** The handoff was received; Addenda A and B are complete. |
| D2 | **Done.** The full `.gitignore` is written and dry-run checked (`docs/evidence/phase-0-gitignore-check.txt`). Of the 262 files that would be added, none is `.env`, a key, a backup, a vector file, a dump or a cache. `.env.example` is kept. **You can run `git init` now:** see "Git steps" below. |
| D3 | **Yes.** A new `.venv` on Python 3.13.7, created in Phase 1. |
| D5 | **Done by you.** Phase 1 re-checks that PostgreSQL listens on `127.0.0.1` and `::1` only, and saves the evidence. |
| D6 | **Pending.** You will report on it. Phase 1 needs your answer before `db_setup.sql` is run. |
| D12 | **Yes, with your condition.** Phase 1 moves the files only after the baseline unittest run and the golden baseline are saved, then re-runs both. |

**Recommended defaults applied.** None of them reduces security, so all are applied.

| # | Default applied |
|---|---|
| D4 | Native PostgreSQL 18, with the Mailpit binary in the git-ignored `tools\`. Docker files are written but marked **unverified**. |
| D7 | Keep `/ask` as a **local-only** alias. It shares the handler, limits, logging and CSRF Origin check, Caddy does not route it, and it is removed after Part 2. |
| D8 | `landtax` maps only to `land_development_tax`. Revisit with evaluation data. |
| D9 | Pinned `requirements/base.txt` and `requirements/dev.txt`. The old `requirements.txt` is kept as legacy. `anthropic`, `openai`, `redis`, `pdfplumber`, `beautifulsoup4`, `psycopg2-binary` and `pgvector` are dropped. Adds `python-multipart` (G21). |
| D10 | One API process with `RAG_MAX_CONCURRENCY=2`. |
| D11 | The package name is `backend`. |
| D13 | Application logs keep a truncated IP (/24 for IPv4, /48 for IPv6). Caddy access logs keep the full IP for 14 days. |
| D14 | Sessions time out after 30 minutes idle and 7 days absolute. |

**New decisions raised by the contract.** Each has a recommended default. **D15, D16 and D20 change frontend behaviour or the contract, so the frontend owner must agree.** The rest need no frontend change.

| # | Decision | Recommended default |
|---|---|---|
| **D15** | **Registration and account enumeration.** The contract's `409 EMAIL_TAKEN` plus an immediate session reveals which emails are registered and lets anyone hold an account on someone else's address. | **Non-enumerating:** `register` always answers `202 { "status": "verification_sent" }` with no session. If the email already exists, its owner gets a "someone tried to register with your address" email instead. Login works only after verification: an unverified account gets `403 EMAIL_NOT_VERIFIED`, **only after a correct password**, and a fresh link is sent. **Cost:** the frontend's register no longer signs the user in, and it needs the "check your email" screen (already on the brief's list). The alternative is to keep the contract as written and rely on rate limits; this is weaker, and I do not recommend it. |
| **D16** | **Re-authentication for account deletion.** | `DELETE /api/auth/account` requires `{ "password": "…" }`; a wrong password gets `401 INVALID_CREDENTIALS`. **Cost:** a password field in the delete confirmation (a small UI change). |
| D17 | **Conversation list size.** | Keep the contract (full conversations, because the frontend hook that uses the list is unseen), and add a **per-user total cap of 5 MB** (`409 LIMIT_REACHED`), so a list response stays under about 5 MB. If the hook uses only titles, switch the list to summaries later. |
| D18 | **The 201st conversation.** | `409 LIMIT_REACHED`, never a silent deletion of old chats. Until Part 2 maps the code, the frontend shows its generic error. |
| D19 | **"Download PDF" for signed-in users only.** | **Not enforced on the server.** The same bytes are publicly viewable inline, so a server check would add no security, only a false impression of it. The UI keeps its login prompt as UX, and `SECURITY.md` says so. |
| **D20** | **`.jpeg` extension.** | Accept `.jpeg` as an alias of `.jpg`. It is the same format, validated by content and re-encoded either way, so there is no security difference. This is a small widening of decision 2's wording. If you want the strict wording instead, the frontend list drops `.jpeg`. |
| D21 | **Duplicate folders in the handoff** (`docs/frontend/api/api/`, `docs/frontend/utils/utils/`, byte-identical). | Delete the nested copies before the first commit. I have **not** deleted them; it is your call. |

### Git steps (D2): you can run them now

```powershell
cd "C:\Users\Tanvir Alam\OneDrive\Desktop\capstrone\govt-rag"
git init
git status --ignored       # .env must appear under "Ignored files", never under "Untracked files"
git check-ignore -v .env   # must print the .gitignore rule that matches .env
```

- **Before the first commit:**
  - Decide D21.
  - Remember that root scripts which are committed now stay in history after D12 moves them to `archive/`. That is harmless; none contain secrets (§2, S14).
- **Not included in the repository:**
  - `data/processed/mouza_lookup.sqlite` (24 MB, derived, rebuilt by `scripts/build_mouza_lookup.py`). Only the `app/tools/mouza_lookup.py` CLI uses it.
  - The embedding cache. The application rebuilds it at startup.

---

**Phase 0 (with addendum) ends here. Phase 1 has not started.** Waiting for your approval, your D6 report, and answers on D15, D16 and D20 (these can come before Phase 2; Phase 1 does not depend on them).
