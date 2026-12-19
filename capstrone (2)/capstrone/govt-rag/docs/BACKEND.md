> **How to use (for the teammate who has the RAG project)**
> 1. Prerequisites: Python 3.12 or newer, Git, and either Docker Desktop **or** a native PostgreSQL install (Phase 0 checks and tells you what is missing). Free at least 10 GB of disk. Close heavy apps if the PC has little RAM.
> 2. Open the `govt-rag` folder in VS Code. Back it up first (copy the folder) and run `git status`; commit or stash any unfinished work.
> 3. Unzip the frontend handoff (`frontend-for-backend.zip`, sent by the frontend owner) so that these exist inside `govt-rag`:
>    `docs\frontend\API_CONTRACT.md`, `docs\frontend\PHASE_G.md`, `docs\frontend\PHASE_G_NOTES.md`, `docs\frontend\api\` (the frontend's API layer), `docs\frontend\utils\`, `docs\frontend\ChatBot.jsx`. If the owner also sent `BACKEND_PLAN.md` and `phase-0-audit.txt`, put them in `docs\frontend\earlier-plan\` (Phase 0 uses them as a draft).
> 4. Save this file as `govt-rag\docs\BACKEND.md`, open the Claude Code panel **in the `govt-rag` folder**, and send:
>    **"Read @docs/BACKEND.md and execute it. Do Phase 0 only, then stop and wait for my approval."**
> 5. Use a **fresh Claude Code session for each phase**. Between phases send: "Read @docs/BACKEND.md. Phase N is approved. Execute Phase N+1 only, then stop."
> 6. **Never paste passwords, API keys or the contents of `.env` into the chat or into any report.** Send the frontend owner only the reports, not secrets.
>
> Everything below this line is the prompt.

---

# Task: build the production backend for Amar Sheba on FastAPI, integrated with the existing RAG (security first)

## Context

Amar Sheba is a Bangladesh government-services guidance site that will serve **real users on the public internet**.

- **`govt-rag`** (this folder) is an existing **FastAPI + Python** RAG service. Facts below were **read from the code earlier, never run**. Verify every one in Phase 0:
  - `app/api/main.py`: the lifespan builds `ctx = build_context(use_settings=True)`; `POST /ask` is a plain `def`; `GET /health`.
  - `app/pipeline.py`: `run(question, ctx, answer_language=None, top_k=5, candidate_k=15)`; `ANSWER_MODE` env var, default `direct` (the other mode calls an LLM).
  - `app/retrieval/query_understanding.py`: `analyze_query` returns `likely_services`; `SERVICE_KEYWORDS` lists 10 service ids.
  - `app/generation/generator.py`: the Ollama call uses `urlopen(..., timeout=900)` (far too long for a web request).
  - `app/api/security.py`: an in-memory rate limiter keyed by client IP, 30 requests per 60 seconds.
  - Retrieval: hybrid BM25 plus bge-m3 embeddings plus a reranker, with citation validation and abstention. Data: `data/processed/kb_chunks_all.json`, **1,854 chunks**. A unittest suite exists (`python -m unittest discover -s tests`).
  - **Security problems already suspected in this project: `.env` content and docker-compose settings.** Audit them in Phase 0 **without printing any secret value** (report only "present", "weak", "default", "committed to git"). Treat any key that was ever committed or shared as compromised and say it must be rotated.
- **`amar-sheba`** (the React frontend, **not in this folder and not touched here**) runs accounts, chat history, announcements and admin on a **browser-only mock** behind async functions in `src/api/`. The handoff files in `docs/frontend/` describe exactly what it expects. The guide content (services, steps, screenshots, illustrations) is static data inside the frontend and is **not** part of this backend.
- The frontend's chat today uses a **local rule-based reply engine**. Its replies must keep working. The frontend gets a setting to choose between the local engine and this backend's `/api/ask`; Part 2 covers that.

Build **one FastAPI application** that implements the frontend contract and also serves the RAG, plus a **separate worker process** where needed.

```
Browser --HTTPS--> Reverse proxy (only public component, in production)
                        |
                        v
              FastAPI application ---- PostgreSQL
              (accounts, history, notices, files,
               /api/ask + RagService)
                        |
                        +---- Ollama (optional, private)

              Worker process (email outbox) ---- PostgreSQL, SMTP
```

**In scope:** optional accounts with roles (user, admin); per-user chat history; government announcements (public list, admin management, PDF and attachment upload); email verification, password reset and account deletion; the RAG endpoint with limits and a service hint; an evaluation harness; deployment and operations documents.

**Deferred (Phase 8, only if the frontend has the feature by then):** saved items, reminders, reminder emails and notifications. The frontend does not have these yet, so there is no contract; do not guess one now.

**Out of scope:** personal document upload by users; Google or social login; payments; push notifications; any frontend UI change (Part 2 touches only the frontend API layer); the production deployment itself (but write the documents).

**This must be genuinely secure and defensible, not generic.** When convenience conflicts with security, choose security and say so.

## Decisions already made (apply them; Phase 0 may challenge one only with a reason)

1. **Password minimum is 10.** The frontend's current 8 is changed in Part 2.
2. **Attachments:** only `.xlsx`, `.png`, `.jpg`, `.webp` (no legacy `.xls`, no `.gif`). The frontend list is narrowed in Part 2.
3. **Conversation ids:** accept the frontend's client ids (`c_...`), validated against a strict pattern and unique per user; the primary key is an internal UUID. No frontend change needed.
4. **Cap of 200 conversations per user;** the list endpoint returns them all up to that cap.
5. **`updatedBy`** is never in public responses; admin responses only.
6. **Files** are served under `/api/files/...` (one-domain layout). `X-Frame-Options: SAMEORIGIN` and `frame-ancestors 'self'` apply **only** on the file endpoint (for the inline PDF preview); everything else keeps `DENY`.
7. **Dependencies:** no `pypdf` until announcement indexing is switched on, no `psycopg-pool` (the SQLAlchemy pool is enough), no Redis, no JWT library, no `email-validator`; `uvicorn` without extras; **rate limiting stored in PostgreSQL**.
8. **Email:** all email, including verification and password reset, goes through a database outbox processed by the worker, so SMTP never runs in a request handler. Verification and reset emails are at-most-once (the user can request another); reminder emails (Phase 8) are at-least-once with a unique key (a rare duplicate is acceptable, a missed reminder is not). Verification and reset emails are the **only** emails allowed to an unverified address.
9. **Database access:** the application uses its **own limited PostgreSQL role**, never the superuser. Write `scripts/db_setup.sql` that the developer runs themselves as superuser (they type the password; it never goes into the chat or a file in the repository). PostgreSQL must listen on `localhost` only; report if it does not.
10. **Python:** use the installed version if the dependencies install and every test passes; otherwise say which version to install. Docker is optional: write the Docker files in any case, and mark them **unverified** if Docker is not available on this machine.

## Working environment

The developer uses **Windows**. Provide PowerShell scripts in `scripts\`: `dev.ps1` (start services), `test.ps1` (run every test suite), `check.ps1` (linters, scanners, audits). All commands in documents must work in PowerShell. Use `docker compose` for PostgreSQL and Mailpit if Docker exists; otherwise use a native PostgreSQL and the Mailpit binary (kept in a git-ignored `tools\` folder).

## Working rules (every phase)

1. **Never break what exists.** `/ask`, `/health` and the existing unittest suite keep passing. Do not change the RAG logic unless a phase says so.
2. **Plan first.** Phase 0 writes documents only. Do not start Phase 1 until I approve.
3. **One phase at a time.** At the end of each phase: run **all** tests (the original unittest suite and the new pytest suite), report results, list every file changed or created, list anything unverified, then **stop and wait for my "continue"**. Do not commit with git; I commit after approving.
4. **Evidence.** Save the output of every test run and check to `docs/evidence/phase-N-<name>.txt` (with the date and the command used), and keep `docs/evidence/INDEX.md`. This material is used in the project report. **Redact secrets in all evidence.**
5. **No secrets in the repository.** Configuration only through environment variables (`pydantic-settings`), with a `.env.example` that has no real values and a `.gitignore` covering `.env`, `.venv`, `tools/`, uploads and private data. In production mode the app refuses to start with a missing, default or too-short secret.
6. **Banned patterns** (fail the phase if present): string-built SQL, `eval` or `exec`, `shell=True` with user-influenced input, wildcard CORS together with credentials, returning stack traces or raw exception text to clients, logging passwords, tokens, chat or question text or email bodies, trusting a role or user id sent by the client, `pickle` on untrusted data, unbounded reads of request bodies.
7. **Explicit authorization on every route.** Each route declares exactly one of `public`, `require_user`, `require_admin` as a FastAPI dependency. A test enumerates `app.routes` and fails if any route lacks a declaration.
8. **Object-level authorization.** Every query on user-owned data filters by the authenticated user's id inside the query. Another user's resource returns **404**, not 403.
9. **Explicit response models.** Never return ORM objects directly. Password hashes, tokens and internal fields never appear in any response.
10. **IDs** are random UUIDs internally; timestamps are stored in UTC; every list has a hard maximum; every input has a length limit.
11. **Endpoints that call the RAG are plain `def`** (they run in the thread pool), never `async def` with blocking calls.
12. **Be honest.** Never say the system is "secure". State what was tested and what was not. Mark anything you could not verify.

## Stack (defaults; Phase 0 confirms or challenges each, with a reason)

FastAPI, Pydantic v2, SQLAlchemy 2, Alembic, PostgreSQL, `psycopg`, `argon2-cffi`, `pydantic-settings`, `pytest` with `httpx`/`TestClient`, `ruff` (with security rules), `bandit`, `pip-audit`, `detect-secrets`, `Pillow` (images), the standard `email` and `smtplib`, Caddy, Docker Compose. Minimal third-party dependencies, exact pinned versions, each justified (see decision 7).

---

## Phase 0: read-only audit and plan (write documents only)

Read the existing service (`app/`, `tests/`, config, README, `.env.example`, the `.env` **for security findings only, never printing values**), `docs/frontend/` (including `earlier-plan/` if present, as a draft to verify and extend, not to trust), and check the tools on this machine (Python, Git, Docker, PostgreSQL, disk, RAM). Write **`docs/BACKEND_PLAN.md`** containing:

1. **Environment check:** tool versions, what is missing, my options.
2. **Current state of `govt-rag`:** structure, endpoints, existing security (rate limiter, CORS, validation), how tests run, and **every security finding** (secrets in git history, weak or default values, exposed ports in docker-compose, debug settings), with severity, redacted.
3. **RAG inventory** (answer from the code, mark what you did not run): is the index loaded at import or at startup and how long the first request takes; is the pipeline safe to call from several threads; where the data lives and how a record is added or removed; what switches `direct` and `llm` mode and the Ollama timeout; the rate limiter's behaviour; memory use at startup; how the 10 service ids relate to the frontend's 7 service ids.
4. **Contract map:** every function in `docs/frontend/api/*.js` mapped to an endpoint (method, path, request, response, status codes, auth rule, ownership check, rate limit, body-size limit); every gap or inconsistency in `API_CONTRACT.md`; the exact response shape the frontend's chat adapter expects from `/ask`; anything marked UNSEEN and now resolvable from `utils/` and `ChatBot.jsx`.
5. **Architecture:** module layout (default: add the backend as a new package in this repository that imports the existing pipeline, leaving `app/api/main.py` working until Phase 6; recommend otherwise only with reasons), PostgreSQL schema, migration approach, session design, the outbox and worker, how `RagService` is created and shared.
6. **RAG integration design:** the seam class, the golden-baseline test, `/api/ask` (and whether to keep `/ask` as an alias), the `service_hint` mapping, concurrency and timeouts (including replacing the 900-second Ollama timeout), how announcements would later be indexed.
7. **Threat model:** assets, actors (guest, user, other user, admin, malicious uploader, prompt injector, someone registering with another person's email), and the top 20 threats with a mitigation for each.
8. **Endpoint authorization table.**
9. **Production requirements people forget**, each marked launch-blocking or later: email verification, password reset, account deletion, abuse and cost control on `/api/ask`, backups and restore, monitoring and alerting.
10. **Privacy inventory.**
11. **Decisions for me**, each with a recommended default. Note which of the "Decisions already made" you challenge, if any.

Stop and wait for my approval.

---

## Phase 1: foundation and the RAG seam

- Project structure (config, db, models, schemas, routers, services, security, workers, rag), SQLAlchemy connection pool, Alembic migrations, `docker-compose.yml` (PostgreSQL and Mailpit; ports bound to `127.0.0.1` only), `scripts/db_setup.sql`, a separate test database, `pytest` alongside the unittest suite (both must pass).
- Settings through environment variables, with `development` and `production` modes (production: API docs off, `Secure` cookies, debug off, refuse weak secrets).
- Middleware: request id; **security headers** (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY` except the file endpoint, `Referrer-Policy`, a restrictive `Content-Security-Policy` for API responses, `Cache-Control: no-store` on authenticated responses); body-size limit; **CORS from an explicit allow-list**; a PostgreSQL-backed rate limiter per route and client that survives restarts.
- Global exception handler: generic error body with a request id; details only in the log, **with redaction** of secrets, tokens, emails and chat or question text.
- `/health` (cheap) and `/ready` (database and index loaded); graceful shutdown.
- **The RAG seam.** First, **before changing anything**, record a **golden baseline**: about 30 questions (Bangla, English, Banglish; every service; fees, documents, steps, time; ambiguous ones; several outside the data) run through the current `/ask` in direct mode, saved as `tests/golden/ask_baseline.json` (service, abstained flag, source titles). Then wrap the pipeline in a `RagService` class created **once in the lifespan function**, no slow work at import time, same response shape as today. A test requires the same service, abstained flag and sources for every golden question. Add a warm-up call at startup.
- Tests: route-authorization enumeration (only `/ask` and `/health` at this stage), headers, CORS, error shape and redaction, readiness, the golden test.

## Phase 2: accounts and sessions

- Register, login, logout, current user, update profile and **delete account**, per the contract.
- **Passwords:** argon2id (parameters in configuration, rehash when they change), minimum length 10, reject very common passwords, never log or echo them.
- **Sessions:** server-side in PostgreSQL. A random 256-bit token in an `HttpOnly; Secure; SameSite=Lax` cookie; the database stores only a **hash**. Idle and absolute timeouts, a new token at login, revocation on logout and password change, "log out everywhere".
- **CSRF:** a separate, JavaScript-readable `csrf_token` cookie; state-changing requests must carry a matching `X-CSRF-Token` header. Document exactly what the frontend must send.
- **Login hardening:** generic error text; equalized timing for unknown email versus wrong password (dummy hash); per-account and per-IP throttling with backoff; a registration rate limit.
- **Email verification** (single-use, hashed, short-lived token) and **password reset** (same properties, no account enumeration, revokes all sessions), both through the outbox and worker. List the new frontend screens needed; do not build them.
- **Roles:** `user` and `admin` in the database. A request can never set a role. First admin by a command-line tool: `python -m <package>.cli create-admin --email <address>`.
- **Delete account:** removes chats, sessions, tokens and outbox rows for the user in one transaction.
- Tests: enumeration resistance, session fixation, expiry and revocation, replay after logout, CSRF failure, role escalation, token reuse and expiry, account deletion removing all data.

## Phase 3: chat history

- List, get, save (upsert), rename and delete conversations, per the contract, keeping the message shapes the frontend stores, with the decisions above (client ids, cap of 200).
- Ownership filter in every query; limits on messages per conversation and message size.
- Tests: user A cannot read, change or delete user B's conversation by id (expect 404); limits; deletion really deletes; two users using the same client id do not collide.

## Phase 4: announcements and files

- Public endpoints return **published items only**; a draft is a 404 to everyone except an admin. Admin endpoints per the contract. The demo-reset endpoint must not exist in production mode.
- **PDF upload:** only a file that begins with `%PDF-` **and** has a PDF content type; size limit from configuration (default 5 MB); reject everything else with 415, 413 or 422. **Attachments:** allow-list `.xlsx`, `.png`, `.jpg`, `.webp`; validate by content (an xlsx is a zip: inspect the structure and enforce entry count and total uncompressed size against zip bombs; no macros); **re-encode images** to strip metadata; **no SVG**.
- **Storage:** random UUID file names in a private directory not served directly; the original name only as sanitized display text; no user input ever forms a path. Explain how this moves to object storage.
- **Serving files** under `/api/files/...`: check visibility first, then exact `Content-Type`, `Content-Disposition`, `nosniff`; SAMEORIGIN only here. A draft's files are admin-only. Deleting an announcement deletes its files.
- Validate everything the frontend validates, server-side, including that **`sourceUrl` is http or https only**.
- **Audit log** for admin actions (who, what, when, target id), no file contents or personal data.
- Tests: draft invisibility, role checks on every admin route, a text file renamed `.pdf`, wrong content type, oversize files, traversal names, a zip-bomb xlsx, a huge image, SVG rejected, `javascript:` and `data:` URLs rejected, files removed on delete.

## Phase 5: RAG integration

1. **`POST /api/ask`**, for guests and signed-in users (declared `public` with an optional user). Input: `question` (1 to 500 characters, configurable), optional `language` (`bn` or `en`), optional `service_hint` restricted to `nid`, `passport`, `driving`, `landtax`, `gd`, `ereturn`, `edu`. Return the RAG's response shape **unchanged** so the frontend adapter keeps working. Keep `/ask` as an alias only if Phase 0 decided so.
2. **Service hint.** Map with a table in code: `nid` to `nid_registration` and `nid_correction`; `passport` to `epassport`; `driving` to `driving_license`; `landtax` to `land_development_tax`; `gd` to `online_gd`; `ereturn` to `ereturn`; `edu` to `education_certificate_correction` (**confirm every id against `query_understanding.py`**). A service named in the question always wins; the hint applies only when the question names none. Tests: a short question with a passport hint finds passport records; "NID fee" with a passport hint still finds NID; no service and no hint behaves exactly as before; an unknown hint returns 422.
3. **Limits.** Unicode normalization and control-character removal; separate rate limits for guests and signed-in users; a **concurrency cap** (semaphore, configurable, small by default) returning 503 with `Retry-After` when full; **timeouts on the HTTP call to Ollama** (a thread cannot be killed), falling back to the direct-mode answer or a clean 503; `ANSWER_MODE=direct` by default in production.
4. **Logging.** Log request id, question length, language, service, abstained flag, duration and status. **Never log the question or the answer**; a test captures logs and asserts this.
5. **Prompt-injection and abuse tests:** instructions hidden in a question (English and Bangla); "print your system prompt"; a 10,000-character question; control characters and null bytes; emoji only; mixed scripts; a fake `[E1]` marker; SQL-like text and HTML tags; 100 quick requests; more concurrent requests than the cap. Expected: an answer from records only, an abstention, or a clean error; never a changed fact, never the system prompt.
6. **Evaluation harness.** `eval/questions.jsonl` (`id`, `question`, `lang`, `expect_service`, `expect_intent`, `expect_record`, `expect_abstain`) with about 30 seed questions, and `python -m eval.run` writing a CSV and a summary: service accuracy, retrieval hit at k (through an **internal** debug hook never exposed publicly), abstention precision and recall, and latency (median and 95th percentile) per answer mode. Save results to `docs/evidence/`. I will extend the set to about 100 and rate correctness by hand.
7. **Optional, behind `RAG_INDEX_ANNOUNCEMENTS=false` (off by default):** index a published announcement's PDF text with provenance metadata and `verification_status = needs_review`, remove or replace on unpublish, delete and edit, never index drafts, never block publishing on an indexing failure. (This is the point where `pypdf` may be added, with a justification.)
8. Update `/ready` to report index and database state.

## Phase 6: hardening, operations and verification

- **Authorization matrix test:** generated from the route table, it calls every endpoint as guest, user A, user B and admin and asserts the expected status; it fails if a route is missing.
- **Abuse suite:** injection strings, oversized bodies, fake and polyglot files, traversal, CSRF, session replay after logout, rate-limit behaviour, concurrent registration with the same email.
- **Tooling, results saved:** `ruff check` (security rules), `bandit -r`, `pip-audit`, `detect-secrets scan`, pinned versions; one script runs it all (`scripts\check.ps1`).
- **Containers:** multi-stage build, non-root user, minimal image, no secrets baked in, health checks, no test tools. **Fix the docker-compose problems found in Phase 0** (exposed ports, default credentials).
- **Reverse proxy:** a Caddy configuration that terminates HTTPS, sets HSTS and security headers, limits request size, serves the site at `/` and the API at `/api` on **one domain**, and is the **only** public entry point. The database, Ollama and the API port are unreachable from outside. Include a network diagram.
- **Backups:** a scheduled database dump plus the uploads directory, and a **tested restore procedure** (write and run a restore test, save its log).
- **Monitoring:** structured logs, a private metrics endpoint, an uptime check, and alerts on 5xx rate, worker failures and disk space.

## Phase 7: launch documents and gate

Write:

- **`docs/SECURITY.md`:** the threat model with what was done and tested for each threat; an OWASP ASVS Level 1 checklist with evidence per item; an honest **known limitations** section.
- **`docs/PRIVACY.md`:** data inventory, retention, deletion, what is logged, and **drafts** of a privacy notice and terms for review with a qualified person (not legally sufficient).
- **`docs/DEPLOYMENT.md`:** environment variables, first-admin creation, migrations, DNS, **email deliverability (SPF, DKIM, DMARC with a real domain and provider)**, certificates, **rotation of every secret that was ever in `.env` or git**, update and patch process.
- **`docs/RUNBOOK.md`:** restore from backup, rotate secrets, revoke all sessions, disable a user, read-only mode, a suspected breach.
- **`docs/LAUNCH_CHECKLIST.md`** with these **launch-blocking** items: all guide content and RAG records verified against official sources (or the site stays visibly labelled as unverified guidance); real-user data handling reviewed by someone qualified and checked against the legal requirements in Bangladesh; an independent review of the authorization matrix and upload handling by someone other than the author; a backup restored successfully at least once; every previously exposed secret rotated; the site clearly states it is not an official government website.

## Phase 8 (later, only when the frontend has saved items and reminders)

Needs a contract from the frontend first. Then: saved items and reminders with ownership filters, per-user limits and validation; notifications; the reminder worker (`SELECT ... FOR UPDATE SKIP LOCKED`, time zone Asia/Dhaka, unique (reminder, window) constraint, at-least-once with the unique key, retry with backoff, per-user daily cap, only verified addresses, one-click signed unsubscribe, safe message building against header injection); and tests for once-only sending, window boundaries (month and year ends, leap day), header injection, ownership and crash-restart idempotency.

---

## Part 2: the frontend client (run by the frontend owner, in `amar-sheba`, after the backend is approved)

Implement real-backend versions of the functions in `src/api/*.js` behind `VITE_USE_MOCK_API=false`; the mock stays the default.

- A single `src/api/http/request.js` helper: `credentials: "include"`, the `X-CSRF-Token` header from the `csrf_token` cookie on every non-GET request, JSON bodies, `FormData` for uploads (no manual `Content-Type`), and mapping of the backend's error shape and status to the existing `ApiError` codes (401 logs the user out; 403 `FORBIDDEN`; 413 `PAYLOAD_TOO_LARGE`; 415 `UNSUPPORTED_MEDIA`; 422 validation with field names; 429 and 503 busy).
- **Store no tokens in `localStorage` or `sessionStorage`.** Never render API text as HTML; keep the existing URL checker.
- Replace modules **one at a time**: authentication, history, announcements. After each, run `npm test` and `npm run build`.
- Align the frontend with the decisions: password minimum 10, attachment list `.xlsx .png .jpg .webp`, file URLs under `/api/files`.
- **The assistant:** add `VITE_CHAT_SOURCE=local|backend` (default `local`). With `backend`, call `/api/ask` with `service_hint` set to the guide's service id (omitted when there is none) and show citations through the existing adapter; keep the local reply engine as a fallback when the backend returns 503 or is unreachable. Tests: with `local` no request to `/api/ask` is made; the hint is sent on a guide page and omitted on Home; a 503 falls back to the local reply.
- Add the Vite dev proxy for `/api` and `/health` to `http://127.0.0.1:8000`; the API base URL stays empty so the browser uses one origin.
- Make **no UI changes**, keep every existing test passing, and add contract tests that run against the real backend when it is available.
- List, but do not build, the screens still needed: a "check your email" notice, a verification landing page, a password-reset request and form.
- Report what could not be verified.

## Report format for every phase

1. Files changed and created.
2. What changed and why.
3. Test results (counts and exact commands), and where the evidence files are.
4. Security checks run and their results (secrets redacted).
5. Anything unverified, deviations, or decisions I need to make.

Then stop and wait for "continue".
