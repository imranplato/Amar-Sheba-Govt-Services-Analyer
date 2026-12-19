# API contract: Amar Sheba backend

> **Where this file comes from.** The frontend's `docs/API_CONTRACT.md` is not on this machine. This file was rebuilt (16 Nov 2026) from the routes, request structs and response structs of the old Go backend in `C:\Users\imran\Desktop\amar_sheba_old`, which implements and tests the frontend's `src/api` calls. Use it as the source of truth for **routes and field names**. `API_CONTRACT_SHOWCASE.md` overrides it for **limits and security rules**. Places where the showcase changes something are marked **[showcase]**.

## 0. General

- All endpoints are under `/api`, plus `GET /health`.
- JSON in and out (`application/json; charset=utf-8`), except the multipart announcement uploads. JSON bodies must have `Content-Type: application/json`; unknown trailing data is rejected. Body limit for JSON: 1 MB.
- **No envelope.** A success body is the object or array itself (for example `POST /api/auth/login` returns the User object, not `{ "user": ... }`).
- Field names are `camelCase`, except the `POST /api/ask` body and reply, which mirror the RAG (`snake_case`).
- Times are ISO 8601 UTC. Announcement `date` is `YYYY-MM-DD`.
- Service ids: `nid`, `passport`, `driving`, `landtax`, `gd`, `ereturn`, `edu`.
- **Auth is a bearer token** (`DECISIONS.md` D8). Login and register return a JWT in `token`; every request from a signed-in user sends `Authorization: Bearer <token>`. No cookies are used and there is no CSRF header.
- Lists are `{ items, total, page, pageSize, hasMore }` with `?page=` (from 1) and `?pageSize=`. Bad values fall back to defaults. **[showcase]** hard maximum `pageSize` 50.

### Errors

```json
{ "error": { "code": "VALIDATION", "message": "Invalid registration data",
             "fields": { "email": "invalid", "password": "too_short" } } }
```

`fields` holds short machine codes: `required`, `invalid`, `too_short`, `too_long`, and for announcements also `min_one`, `scheme`, `too_many`, `not_pdf`, `type`, `unexpected`. `fields` can also appear on `413` and `415` to say which upload was refused (for example `{ "pdf": "not_pdf" }`).

| Status | `code` |
|---|---|
| 400 | `BAD_REQUEST` |
| 401 | `UNAUTHENTICATED`, `INVALID_CREDENTIALS` |
| 403 | `FORBIDDEN`, `ACCOUNT_SUSPENDED` (the `CSRF` code was removed with cookies, D8) |
| 404 | `NOT_FOUND` |
| 405 | `METHOD_NOT_ALLOWED` |
| 409 | `CONFLICT`, `EMAIL_TAKEN` |
| 413 | `PAYLOAD_TOO_LARGE` |
| 415 | `UNSUPPORTED_MEDIA` |
| 422 | `VALIDATION`, `ATTACHMENTS_DISABLED`, `LIMIT_REACHED` **[showcase]** |
| 429 | `RATE_LIMITED` (with `Retry-After`) |
| 500 | `SERVER_ERROR` (generic message, no details) |
| 503 | `SERVICE_UNAVAILABLE` (with `Retry-After`) |

## 1. Health

`GET /health` (public) → `200`, a small JSON status object.

## 2. Auth and profile

### User

```json
{ "id": "uuid", "name": "Rahim Uddin", "email": "rahim@example.com",
  "lang": "bn", "role": "user", "createdAt": "2026-11-16T06:45:00Z" }
```

`lang` is `"bn"` or `"en"`. `role` is `"user"` or `"admin"`. Nothing else (status, password hash) is ever in this object.

### AuthResponse (login and register only)

The User fields plus the token, flat (no envelope):

```json
{ "id": "uuid", "name": "Rahim Uddin", "email": "rahim@example.com",
  "lang": "bn", "role": "user", "createdAt": "2026-11-16T06:45:00Z",
  "token": "eyJhbGciOiJIUzI1NiIs..." }
```

Send it on every later request as `Authorization: Bearer <token>` (the scheme is case-insensitive). See D8 for what the token contains, how long it lives and when it stops working.

| Route | Access | Body | Success | Errors |
|---|---|---|---|---|
| `POST /api/auth/register` | public | `{ name, email, password, lang? }` (`lang` defaults to `"bn"`) | `201` AuthResponse | `409 EMAIL_TAKEN`, `422` |
| `POST /api/auth/login` | public | `{ email, password }` | `200` AuthResponse (a new token; if the request carried a valid token, that one is revoked) | `401 INVALID_CREDENTIALS`, `403 ACCOUNT_SUSPENDED`, `429` |
| `GET /api/auth/session` | public | none | `200` User for a valid token, or `200 null` for no, expired or revoked token (never 401) | none |
| `GET /api/auth/me` | public | none | alias of `/api/auth/session` | none |
| `POST /api/auth/logout` | public | none | `204` always; the token's session is deleted, so the token stops working at once. The frontend discards its copy. | none |
| `PATCH /api/auth/profile` | user | `{ name?, lang? }` (email and role cannot be changed) | `200` User | `401`, `422` |
| `DELETE /api/auth/account` | user | none | `204`; deletes the user, sessions, conversations and messages, so the token stops working | `401`, `403` (admins cannot delete themselves here) |

A missing, malformed, expired or revoked token is treated as a guest: routes that need a user answer `401 UNAUTHENTICATED`. On any `401` from such a route the frontend should drop the stored token and show the user as signed out.

Validation: `name` 1 to 100 characters after trimming and collapsing spaces, no control or bidi characters. `email` valid, lower-cased, unique. `password` 8 to 128 characters; **[showcase]** minimum is **10**, and very common passwords are rejected. Any `role` field sent by the client is ignored.

## 3. Conversations (all require a user)

### Conversation

```json
{ "id": "c_m3x9k2p4q1", "title": "NID card fee",
  "memo": { },
  "createdAt": "...", "updatedAt": "...",
  "messages": [ { "from": "user", "text": "NID card fee koto" },
                { "from": "bot", "text": "...", "sources": [] } ] }
```

- `id` is created by the frontend. Old pattern `^c_[a-z0-9]{4,40}$`; **[showcase]** `^c_[A-Za-z0-9_-]{1,64}$`.
- `memo` is a JSON object holding chat-engine state (at most 16 KB), stored and returned as sent.
- `messages` is an array of JSON objects, each with `"from": "user"` or `"bot"`. The rest of each message is not interpreted: it is stored and returned exactly as sent. At least one `user` message is required (field code `no_user_message`).

| Route | Body | Success | Errors |
|---|---|---|---|
| `GET /api/conversations` | none | `200 [Conversation, ...]` (a bare array, **with** messages), newest `updatedAt` first | `401` |
| `GET /api/conversations/{id}` | none | `200` Conversation | `404` |
| `PUT /api/conversations/{id}` | `{ title, createdAt?, memo?, messages }` | `200` Conversation. Idempotent upsert: the first save creates it, later saves replace title, memo and messages. The server keeps the first `createdAt` and sets `updatedAt` to now. | `404` (id belongs to another user), `422`, **[showcase]** `422 LIMIT_REACHED` |
| `PATCH /api/conversations/{id}` | `{ title }` | `200` Conversation. Renaming does **not** change `updatedAt`. | `404`, `422` (blank title) |
| `DELETE /api/conversations/{id}` | none | `204`, messages deleted too | `404` |

Limits: old backend used `title` at most 200 characters (blank title becomes `"Untitled"` on save), at most 500 messages of 64 KB each, and lists capped at 100. **[showcase]** 200 conversations per user (the 201st new one is refused, nothing is deleted silently), 200 messages per conversation, 20,000 characters per message, 5 MB of messages per user, and the list returns **all** of the user's conversations.

Another user's conversation always gives `404`, never `403`.

## 4. Announcements

### Announcement

```json
{ "id": "uuid",
  "title":   ["বাংলা শিরোনাম", "English title"],
  "summary": ["...", "..."],
  "issuer":  ["...", "..."],
  "services": ["passport"],
  "type": "notice",
  "date": "2026-11-10",
  "sourceUrl": "https://...",
  "sample": false,
  "status": "published",
  "createdAt": "...", "updatedAt": "...",
  "updatedBy": "admin-user-id",
  "hasPdf": true,
  "pdfUrl": "/api/files/announcements/<id>.pdf",
  "pdfName": "notice.pdf",
  "pdfSize": 123456,
  "attachments": [ { "id": "uuid", "name": "fees.xlsx", "size": 2048, "kind": "excel",
                     "mime": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                     "url": "/api/files/announcements/attachments/<attachmentId>" } ] }
```

- `title`, `summary`, `issuer` are `[bn, en]` pairs. Limits: title 200, summary 1000, issuer 200 characters each.
- `services`: at least one valid service id (`min_one`), duplicates removed.
- `type`: `notice`, `gazette`, `circular`, `deadline` or `press`.
- `date`: a real calendar date, `YYYY-MM-DD`.
- `sourceUrl`: empty, or `http:`/`https:` only (`scheme`), at most 2048 characters.
- `status`: `draft` or `published`.
- `pdfUrl`, `pdfName`, `pdfSize` are `null` when `hasPdf` is false. `attachments` lists only the extra files, never the PDF, and is `[]` when empty.
- **[showcase]** `updatedBy` appears only in admin responses.
- **[showcase]** file URLs: the PDF at `/api/files/announcements/<announcementId>.pdf`, attachments at `/api/files/announcements/attachments/<attachmentId>`. (The old backend served both at `/api/files/announcements/{fileId}`. The frontend uses the URLs from the response, so it doesn't need to build them itself.)

### Public

| Route | Access | Success |
|---|---|---|
| `GET /api/announcements?service=&type=&q=&page=&pageSize=` | public | `200` list, published only, newest `date` first; `q` searches title, summary and issuer in both languages. Default `pageSize` 10. |
| `GET /api/announcements/{id}` | public | `200` Announcement; `404` for missing **and** for drafts, except an admin may read drafts |
| `POST /api/announcements/resolve` | public | `{ ids: [...] }` → `200 [ { id, available, announcement }, ... ]` in the order of the ids; unknown, draft or deleted ids give `available: false, announcement: null`. Used for saved items. **[showcase]** Saved items are out of scope for the showcase (see the conflicts list). |

### Admin (require admin)

| Route | Body | Success | Errors |
|---|---|---|---|
| `GET /api/admin/announcements?status=&service=&q=&page=&pageSize=` | none | `200` list including drafts, newest `updatedAt` first | `401`, `403` |
| `POST /api/admin/announcements` | multipart: `data` JSON `{ title, summary, issuer, services, type, date, sourceUrl, status }`; optional `pdf`; optional repeated `attachments` | `201` Announcement | `401`, `403`, `413`, `415`, `422` |
| `PUT /api/admin/announcements/{id}` | multipart: `data` JSON with **only the fields to change**, plus optional `removePdf: true` and `removeAttachmentIds: [...]`; optional `pdf` replaces the current one (wins over `removePdf`); `attachments` are **added** (at most 5 in total) | `200` Announcement | `401`, `403`, `404`, `413`, `415`, `422` |
| `PATCH /api/admin/announcements/{id}/status` | `{ status: "draft" \| "published" }` | `200` Announcement | `401`, `403`, `404`, `422` |
| `DELETE /api/admin/announcements/{id}` | none | `204`; rows and files deleted | `401`, `403`, `404` |

Create, update, status change and delete are written to the audit log in the same transaction. Files are written before the transaction and removed if it fails; old files are deleted only after the commit.

Upload rules (types, sizes, content checks, XLSX and image handling) are in `API_CONTRACT_SHOWCASE.md` section 4 and `DECISIONS.md`. Allowed attachment types: `.xlsx`, `.png`, `.jpg`, `.jpeg`, `.webp`.

## 5. Files

| Route | Access | Success |
|---|---|---|
| `GET /api/files/announcements/<id>.pdf[?download=1]` | public; drafts admin only | the PDF |
| `GET /api/files/announcements/attachments/<attachmentId>[?download=1]` | public; drafts admin only | the file |

- A draft's files are `404` to everyone except admins.
- Viewing is open to everyone; `?download=1` needs a signed-in user (`401` without one). Because the token travels in a header, a plain `<a href>` link cannot download: the frontend fetches the URL with `Authorization: Bearer <token>` and saves the blob (D8).
- `Content-Type` comes from the type detected at upload, with `nosniff`. PDFs and images are `inline` (`attachment` with `?download=1`); Excel is always `attachment`.
- `Content-Disposition` carries an ASCII `filename=` fallback and a UTF-8 `filename*=` for Bangla names.
- Range, HEAD and If-Modified-Since are supported (PDF viewers load page by page).

## 6. Assistant

`POST /api/ask` (**[D4] public; the bearer token is used if sent, but not required**) with `{ question, service_hint? }` → `200` the RAG's JSON unchanged: `{ answer, language, service, sources, confidence, grounded, abstained }`. Errors: `415` (not JSON), `422`, `429 RATE_LIMITED` (guests 10/min per IP, users 30/min), `503 SERVICE_UNAVAILABLE` with `Retry-After`. Messages are not saved here; the frontend saves the conversation with `PUT /api/conversations/{id}`. Full rules are in `API_CONTRACT_SHOWCASE.md` section 5, except where D4 changes them.

## 7. Admin: users, stats, audit log (require admin)

| Route | Success |
|---|---|
| `GET /api/admin/stats` | `200 { totalUsers, activeUsers, suspendedUsers, adminUsers, newUsers7d, totalConversations, totalQuestions, questions24h, publishedAnnouncements, draftAnnouncements, activeSessions }` |
| `GET /api/admin/users?status=&role=&q=&page=&pageSize=` | `200` list of AdminUser |
| `GET /api/admin/users/{id}` | `200` AdminUser, or `404` |
| `PATCH /api/admin/users/{id}/status` | body `{ status: "active" \| "suspended" }` → `200` AdminUser. `403` if the target is an admin, `404`, `422`. Suspending deletes the user's sessions in the same transaction; the action is audit-logged. |
| `GET /api/admin/audit-logs?entityType=&entityId=&actorId=&action=&page=&pageSize=` | `200` list of AuditLog, newest first |

AdminUser: `{ id, name, email, lang, role, status, lastLoginAt, createdAt, updatedAt }` (no password hash).
AuditLog: `{ id, actorId, actorEmail, action, entityType, entityId, details, ipAddress, createdAt }`. `details` never contains file contents, questions or answers.
