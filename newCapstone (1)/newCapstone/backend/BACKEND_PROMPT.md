# Backend build prompt: Amar Sheba (showcase, 18 November)

You are building the backend for Amar Sheba, a Bangladeshi government-services helper. Work only inside this folder.

## Ground rules

- **Project root:** `C:\Users\imran\Desktop\newCapstone\backend`. `go.mod` stays here (`module amar_sheba`, Go 1.23.5) and `main.go` stays here.
- **Do not move or delete anything outside this folder.** The parent folder has its own `go.mod` and `API_CONTRACT_SHOWCASE.md`. Leave them alone.
- `.env` stays where it is and is never committed. Keep `.env.example` up to date, with no real values.
- **Specs:**
  - `API_CONTRACT.md` is the source of truth for **routes and field names**.
  - `API_CONTRACT_SHOWCASE.md` overrides it for **limits and security rules**. Where the two really conflict, use the showcase file and list the conflict in your report. Known conflicts are in `DECISIONS.md` (D3).
  - `DECISIONS.md` records decisions that change the contract (for example WebP saved as PNG). Add new ones there, and only there.
- **Read-only reference:** `C:\Users\imran\Desktop\amar_sheba_old` is the old Go backend that implemented and tested these routes. You may read it for patterns; never modify it. Its limits are the old ones, so the showcase values still win. The frontend repo is not on this machine; do not look for it.
- Never read or print `.env`. Use `.env.example` for variable names.
- If a spec says "proposal", you may choose differently, but say so in your summary so the frontend owner can be told.

## Stack

The showcase file was written with a Python backend in mind. This backend is **Go**. Use these equivalents:

| Showcase says | Use in Go |
|---|---|
| plain `def` or an async HTTP client for `/api/ask` | `net/http` client with a context timeout, plus a semaphore for the concurrency cap |
| `python-multipart` | standard `mime/multipart` with `http.MaxBytesReader` |
| Pillow re-encode and decompression-bomb check | `image.DecodeConfig` to check dimensions **before** decoding, then decode and re-encode: PNG as PNG, JPEG as JPEG, **WebP as PNG** (decoded with `golang.org/x/image/webp`, stored and served as `image/png`, name ending in `.png`; see `DECISIONS.md` D1) |
| argon2id | `golang.org/x/crypto/argon2` (IDKey) with a random salt, stored in PHC string format |
| zip checks for XLSX | `archive/zip` reading from memory; never write entries to disk by name |

Allowed dependencies: the standard library, `github.com/jackc/pgx/v5` (PostgreSQL), `golang.org/x/crypto`, `golang.org/x/image`, `golang.org/x/text` (Unicode normalization). Ask before adding anything else.

Routing: Go 1.22+ `http.ServeMux` method patterns (`"GET /api/auth/session"`). No web framework.

## Configuration (environment variables)

| Name | Default | Meaning |
|---|---|---|
| `SERVICE_NAME` | `AMAR_SHEBA` | Name used in logs |
| `HTTP_ADDR` | `127.0.0.1:8001` | Bind address. Localhost only. |
| `ALLOWED_ORIGINS` | `http://localhost:5173,http://127.0.0.1:5173` | CORS allow-list, comma-separated |
| `TRUST_PROXY` | `false` | Read `X-Forwarded-For` only when `true` (behind a real proxy) |
| `DATABASE_URL` | none (required) | PostgreSQL URL for the limited app role, never the superuser |
| `SESSION_IDLE_TIMEOUT` | `30m` | Idle timeout (Go duration) |
| `SESSION_MAX_AGE` | `168h` | Absolute timeout (Go duration), at least the idle timeout; also the JWT's lifetime |
| `JWT_SECRET` | none (required) | HS256 signing secret, at least 32 characters. Never log it. |
| `JWT_ISSUER` | `amar-sheba` | JWT `iss` claim |
| `RAG_URL` | `http://127.0.0.1:8000` | RAG service |
| `RAG_TIMEOUT_SECONDS` | `60` | RAG request timeout |
| `RAG_MAX_CONCURRENT` | `2` | Concurrency cap for `/api/ask` |
| `ASK_RATE_PER_MINUTE` | `30` | `/api/ask` limit per signed-in user |
| `ASK_GUEST_RATE_PER_MINUTE` | `10` | `/api/ask` limit per IP for guests (`DECISIONS.md` D4) |
| `ASK_MAX_QUESTION_CHARS` | `500` | Question length limit |
| `UPLOAD_DIR` | `./data/uploads` | Private file store, never served directly |
| `MAX_FILE_BYTES` | `5242880` | Per-file limit (5 MB) |
| `ATTACHMENTS_ENABLED` | `true` | Switch attachments off (`ATTACHMENTS_DISABLED`) |

Load `.env` at startup if present (a small parser is fine; real environment variables win).

## Suggested layout

```
backend/
  main.go                  only calls cmd.Serve()
  cmd/                     entry points: serve.go (HTTP API); later the create-admin command
  config/                  config.go: env and .env loading, defaults, validation
  rest/                    server.go (router, http.Server, /health)
  rest/middlewares/        headers, CORS, body limit, auth (Bearer JWT), logging
  rest/handlers/<area>/    user, conversation, announcement, chat (ask), admin
  repo/                    database access (pgx), one file per table
  infra/db/                pgx pool and migration runner
  migrations/              *.sql, embedded into the binary
  util/                    JSON responses, error shape, validation, pagination
```

## Build order

Finish each step with tests passing (`go test ./...`) and `go vet ./...` clean before starting the next.

1. **Skeleton:** config, `GET /health`, error format, security headers, body-size limit, request-id logging. Route registry where every route declares `public`, `user` or `admin`, plus the test that fails on an undeclared route.
2. **Database:** pgx pool, embedded migrations run at startup.
3. **Auth:** register, login, logout, session, delete account; Bearer JWT backed by sessions in PostgreSQL (token hash only, so logout revokes it); idle and absolute timeouts (DECISIONS.md D8); login throttling; `create-admin` CLI.
4. **Chat history:** conversations CRUD with id pattern, per-user limits and owner filtering in every query.
5. **Assistant:** `POST /api/ask` proxy with validation, rate limit in PostgreSQL, concurrency cap, timeout, privacy-safe logging. Return the RAG's JSON unchanged.
6. **Announcements and PDF:** CRUD, drafts, pagination, audit log, PDF upload and serving.
7. **Attachments:** only after step 6 is done and tested. Only `.xlsx`, `.png`, `.jpg`, `.jpeg`, `.webp` (no `.xls`, no `.gif`). If time runs short, ship with `ATTACHMENTS_ENABLED=false`.
8. **Admin users, stats and audit log** (`API_CONTRACT.md` section 7).

## Must-haves (check before calling it done)

- No route without an access declaration.
- Every user-owned query filters by user id inside the SQL. Another user's item gives `404`.
- Response structs are separate from DB structs. No password hashes, token hashes or internal fields in any response.
- Errors use `{ "error": { "code", "message", "fields?" } }`, never raw error text.
- Questions and answers are never logged.
- No demo accounts (`demo@amarsheba.test`, `admin@amarsheba.test`) are created.
- `.env.example` lists every variable above with placeholder values.

## When you finish a step

Report briefly: what was built, how it was tested (with the command and result), any "proposal" values you chose differently, and anything the frontend owner needs to change.
