# API contract addendum: showcase backend

**This file overrides `API_CONTRACT.md` wherever the two differ.** Read `API_CONTRACT.md` first for the endpoint list, shapes and error format, then apply the changes below. Where this file says "proposal", the backend developer may choose differently, but must tell the frontend owner.

Scope: the backend for the 18 November showcase, running on one laptop. It is not the public-launch version. Things deliberately left out are listed at the end.

## 1. Runtime layout

- The backend binds to `127.0.0.1` only, on port **8001**. (The RAG already uses 8000 on the same laptop.)
- In development the frontend's Vite server proxies `/api` and `/health` to `http://127.0.0.1:8001`, so the browser sees one origin and cookies work. The API base URL in the frontend stays empty.
- Frontend service ids, used everywhere: `nid`, `passport`, `driving`, `landtax`, `gd`, `ereturn`, `edu`.

## 2. Auth (changes)

- **Password minimum is 10 characters** (the contract says 8). Reject very common passwords. Hash with argon2id.
- **Registration logs the user in** and sets the session cookie, exactly as `API_CONTRACT.md` says. There is **no email verification and no password reset** in the showcase. This is a known limitation to be stated in the project report.
- **Delete account:** needs a valid session and the CSRF header. Asking for the password again is planned for after the showcase.
- **Sessions:** server-side, stored in PostgreSQL. Random 256-bit token in an `HttpOnly`, `SameSite=Lax` cookie (`Secure` when served over HTTPS); only a hash of the token is stored. Idle timeout 30 minutes, absolute timeout 7 days. A new token at login. Revoked on logout.
- **CSRF:** a separate cookie `csrf_token`, readable by JavaScript. Every non-GET request must send the same value in the `X-CSRF-Token` header. A missing or wrong value gives `403` with `error.code = "CSRF"`. There is no exception any more: `POST /api/ask` is login-only (decided 11 Nov), so it needs the header too. The backend sets the `csrf_token` cookie on any response when it is missing (for example on `GET /api/auth/session`, which the frontend calls on load), so the frontend can always send the header.
- **Roles:** `role` comes only from the database, never from the request. The first admin is created with a command-line tool. The demo accounts in the frontend mock (`demo@amarsheba.test`, `admin@amarsheba.test`) must **not** exist in the real backend.
- `GET /api/auth/session` answers `200` with the user, or `200` with `null` when signed out.
- Login errors: one generic `401 INVALID_CREDENTIALS` for an unknown email and for a wrong password, with similar timing. Throttle repeated failures per account and per IP.

## 3. Chat history (changes)

- Conversation ids are the client's `c_...` ids. Accept only `^c_[A-Za-z0-9_-]{1,64}$`. Unique per user. The primary key is an internal UUID.
- At most **200 conversations per user**. The 201st new conversation is refused with `422` and `error.code = "LIMIT_REACHED"` (proposal). Nothing is deleted silently.
- At most 5 MB of messages per user, and sensible limits on messages per conversation and on message size (proposal: 200 messages, 20,000 characters each).
- Every query filters by the signed-in user's id. Another user's conversation returns `404`, never `403`.
- `listConversations` returns all of the user's conversations, newest `updatedAt` first.

## 4. Announcements (changes)

- **PDF:** the file must start with `%PDF-` and have a PDF content type, and be at most 5 MB (configurable). Answers: `415` not a PDF, `413` too large, `422` otherwise. One PDF per announcement.
- **Attachments are in scope** (up to 5 per announcement, besides the PDF), with a **narrower type list than `API_CONTRACT.md`**:
  - Allowed: `.xlsx`, `.png`, `.jpg` (and `.jpeg`), `.webp`. Rejected with `415`: `.xls`, `.gif`, `.svg`, `.xlsm`, `.xlsb`, `.csv`, anything else. The frontend list is narrowed to match.
  - Validate by **content**, never by file name or the client's `Content-Type`, and require the extension to match the detected type: PNG starts `89 50 4E 47`, JPEG `FF D8 FF`, WebP `RIFF....WEBP`, XLSX `PK 03 04`.
  - **XLSX** is a zip. Open it safely on the server: it must contain `[Content_Types].xml` and `xl/workbook.xml`; reject it if it contains `vbaProject.bin` (macros); enforce limits on the number of entries (proposal: 1,000), total uncompressed size (proposal: 50 MB) and compression ratio, to stop zip bombs. Never extract to disk by entry name.
  - **Images:** re-encode with Pillow to strip metadata (EXIF, location). Enforce maximum pixel dimensions (proposal: 6000 by 6000) and treat Pillow's decompression-bomb warning as a rejection. No SVG.
  - Limits: 5 MB per file (configurable) gives `413`; more than 5 attachments gives `422`.
  - Multipart format as in `API_CONTRACT.md`: repeated file part `attachments`; `removeAttachmentIds` inside the `data` JSON on update.
  - Response shape: `attachments: [{ id, name, size, kind: "excel" | "image", mime, url }]`, with `url` like `/api/files/announcements/attachments/<attachmentId>`.
  - Serving: Excel files only as `Content-Disposition: attachment`; images `inline` with the exact detected `Content-Type` and `nosniff`; never as HTML. A draft's attachments are `404` to everyone except an admin. Deleting an announcement, or removing an attachment, deletes its file.
  - New dependencies allowed for this: `python-multipart` (uploads) and `Pillow` (images). Nothing else.
  - **Build order:** do the PDF first and finish its tests, then attachments. If time runs short, attachments are the first thing to switch off (return to `ATTACHMENTS_DISABLED`), not the PDF.
- Stored files get random UUID names in a private directory, never served directly. The display name is sanitized (no path parts, control or bidi characters, length-limited).
- **File URLs live under `/api/files/`**, for example `/api/files/announcements/<id>.pdf` (the contract says `/files/...`). Serve with `Content-Type: application/pdf`, `X-Content-Type-Options: nosniff`, and `Content-Disposition: inline` (preview) or `attachment` (download). Only this endpoint may send `X-Frame-Options: SAMEORIGIN` and `frame-ancestors 'self'`, so the inline PDF preview works. Everything else uses `DENY`.
- A draft returns `404` to everyone except an admin, including its file.
- `updatedBy` appears only in admin responses.
- `sourceUrl` is empty or `http:` or `https:` only, checked on the server.
- List responses are `{ items, total, page, pageSize, hasMore }` with a hard maximum `pageSize` (proposal: 50).
- No demo-reset endpoint. Admin actions are written to an audit log (who, what, when, target id), with no file contents.

## 5. Assistant: `POST /api/ask` (new)

**Signed-in users only** (decided 11 Nov): a guest gets `401 UNAUTHENTICATED`. Needs the CSRF header. The backend does **not** contain the RAG. It forwards to the RAG over HTTP at `RAG_URL` (default `http://127.0.0.1:8000`).

Request (JSON):

```json
{ "question": "NID card fee koto", "service_hint": "nid" }
```

- `question`: required, 1 to 500 characters (configurable). Normalize Unicode and strip control characters and null bytes.
- `service_hint`: optional, one of `nid`, `passport`, `driving`, `landtax`, `gd`, `ereturn`, `edu`. Anything else gives `422`. The RAG's own `/ask` currently takes only `question`, so for the showcase the hint is validated but **not forwarded** unless the RAG owner adds an optional `service_hint` field. When he does, the mapping is: `nid` to `nid_registration` and `nid_correction`; `passport` to `epassport`; `driving` to `driving_license`; `landtax` to `land_development_tax`; `gd` to `online_gd`; `ereturn` to `ereturn`; `edu` to `education_certificate_correction` (confirm each id against the RAG's `query_understanding.py`). A service named in the question always wins over the hint.

Success: `200` with the RAG's JSON **unchanged**:

```json
{ "answer": "markdown text", "language": "bn | en | banglish | mixed",
  "service": "nid_registration",
  "sources": [ { "marker": "[E1]", "source_title": "...", "source_url": "https://...",
                 "published_date": null, "authority_level": 4 } ],
  "confidence": 0.82, "grounded": true, "abstained": false }
```

Pass `language` through as the RAG sends it. The frontend maps the values.

Errors and limits:

- `422` invalid input.
- `429` rate limit exceeded, with `Retry-After`. Proposal: 30 per minute per signed-in user, stored in PostgreSQL (configurable).
- `503` when the RAG is unreachable, returns an error, is busy (concurrency cap, proposal: 2 at once), or exceeds the **RAG timeout** (setting `RAG_TIMEOUT_SECONDS`, default **60**; real answers take about 10 to 12 seconds for small questions and about 35 for big ones). Include `Retry-After`. The frontend gives up after **70 seconds** and falls back to its local reply on `429`, `503` and network errors.
- Never log the question or the answer. Log only: request id, question length, language, service, abstained flag, duration, status.
- The endpoint is a plain `def` (not `async def` with blocking calls), or uses an async HTTP client.

## 6. Cross-cutting rules

- Every route declares exactly one of: public, require_user, require_admin. A test enumerates the routes and fails if one has no declaration.
- Every query on user-owned data filters by the signed-in user's id inside the query.
- Explicit response models. Never return database objects directly. Password hashes, tokens and internal fields never appear in any response.
- Errors keep the shape `{ "error": { "code": "...", "message": "..." } }` (with `fields` for `422 VALIDATION`). No stack traces or raw exception text.
- Security headers on every response: `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY` (except the file endpoint), `Referrer-Policy`, a restrictive `Content-Security-Policy`, and `Cache-Control: no-store` on authenticated responses.
- CORS: explicit allow-list, never `*` together with credentials.
- Body-size limit on every endpoint.
- The application connects to PostgreSQL as its own limited role, never the superuser.
- Configuration only through environment variables. `.env` is never committed. Provide `.env.example` with no real values.

## 7. Left out of the showcase

Email verification, password reset and the outbox and worker; password re-entry on account deletion; saved items, reminders and notifications; indexing announcement PDFs into the RAG; Docker, the HTTPS proxy, backups and monitoring; the independent security review. Each stays in the long-term plan and is described as a known limitation in the report.
