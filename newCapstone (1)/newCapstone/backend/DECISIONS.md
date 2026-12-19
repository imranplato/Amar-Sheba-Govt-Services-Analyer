# Decisions

Decisions that change or fill in the API contract. Each one must be passed on to the frontend owner.

## D1. WebP uploads are stored and served as PNG (16 Nov 2026)

**Context.** The showcase rules say images must be re-encoded to strip metadata (EXIF, location). Go's `golang.org/x/image/webp` can decode WebP but cannot encode it.

**Decision.** A `.webp` attachment is:

1. validated by content (`RIFF....WEBP`) and by extension,
2. checked for pixel dimensions with `image.DecodeConfig` before decoding (maximum 6000 by 6000),
3. decoded, then **re-encoded as PNG**,
4. stored and served as `image/png`.

In the response the attachment's `name` ends in `.png` (for example `chart.webp` becomes `chart.png`), `mime` is `image/png` and `kind` is `image`. The re-encoded PNG must still fit the 5 MB per-file limit; if it doesn't, the upload is refused with `413`.

**Frontend impact.** The upload picker keeps accepting `.webp`, but the announcement shows a `.png` file afterwards. Nothing in the frontend should rely on the stored name or type matching what was uploaded.

## D2. Allowed attachment types (16 Nov 2026)

Only `.xlsx`, `.png`, `.jpg`, `.jpeg`, `.webp`. Everything else is refused with `415 UNSUPPORTED_MEDIA`, including `.xls`, `.gif`, `.svg`, `.csv`, `.xlsm` and `.xlsb`. The PDF is a separate part (`pdf`), not an attachment.

## D3. Conflicts between `API_CONTRACT.md` and `API_CONTRACT_SHOWCASE.md`

The showcase file wins in every case below. `API_CONTRACT.md` marks each one with **[showcase]**.

| Topic | `API_CONTRACT.md` (old backend) | Showcase (used) |
|---|---|---|
| Password minimum | 8 characters | 10, plus a common-password check |
| CSRF error code | `CSRF_FAILED` | `CSRF` (both now moot: CSRF was removed with cookies, D8) |
| Conversation id pattern | `^c_[a-z0-9]{4,40}$` | `^c_[A-Za-z0-9_-]{1,64}$` |
| Conversations per user | list capped at 100, no create limit | 200; the 201st gives `422 LIMIT_REACHED`; the list returns all |
| Messages per conversation and message size | 500 messages, 64 KB each | 200 messages, 20,000 characters each, 5 MB per user |
| Session timeouts | idle 168 h, absolute 720 h | idle 30 min, absolute 7 days |
| File URLs | `/api/files/announcements/{fileId}` for every file | `/api/files/announcements/<id>.pdf` and `/api/files/announcements/attachments/<attachmentId>` |
| `updatedBy` | in every announcement response | admin responses only |
| Saved items (`POST /api/announcements/resolve`) | implemented | left out of the showcase |
| Maximum `pageSize` | 50 for announcements, 100 for admin users, 200 for audit logs | 50 everywhere (proposal) |

**Open question for the frontend owner:** if the frontend still calls `POST /api/announcements/resolve` anywhere outside saved items, say so, and the endpoint can be kept as read-only.

## D4. The assistant is open to guests, without CSRF (18 Nov 2026)

**This overrides `API_CONTRACT_SHOWCASE.md` sections 2 and 5**, which say `POST /api/ask` is login-only (decided 11 Nov) and needs the CSRF header. Decided by the project owner in the Phase E instructions.

> **Updated 3 Dec 2026 (D8):** CSRF no longer exists anywhere, so the CSRF parts below are history. What still holds: `/api/ask` is public, uses the bearer token if one is sent, has the limits below, and stores nothing.

**Decision.**

- `POST /api/ask` is public. A session is used if present, but not required. Guests get answers too.
- It does not need `X-CSRF-Token`. It was the only route declared `noCSRF` in the route table (superseded by D8, which removed CSRF and the `noCSRF` flag).
- Limits: guests 10 per minute per IP (`ASK_GUEST_RATE_PER_MINUTE`), signed-in users 30 per minute per user (`ASK_RATE_PER_MINUTE`). Counted in PostgreSQL; IPs are stored only as hashes.
- Nothing is stored by this endpoint, for anyone: it has no access to the conversations or messages tables. Signed-in users keep saving with `PUT /api/conversations/{id}`. Guests' chats are never stored on the server.

**Why it is still safe without CSRF.** The endpoint changes nothing on the server, so a forged request can at most spend the victim's rate-limit budget. It also requires `Content-Type: application/json`, which a cross-site HTML form cannot send; a script on another site would need a CORS preflight, which `ALLOWED_ORIGINS` refuses.

**Frontend impact.** This reverses "chat is login-only" in the old backend's `docs/FRONTEND_CHANGES.md`: guests may use the chat again, the CSRF header on `/api/ask` is allowed but not needed, and `401` is no longer returned by this endpoint. The fallback on `429`, `503` and network errors is unchanged.

## D5. Chat history details (18 Nov 2026)

- **Same id, different users.** Client ids are unique per user (as the showcase says), not globally. So `PUT /api/conversations/{id}` never answers `404` because another user has that id: it creates the caller's own conversation and the other user's one is not touched. `GET`, `PATCH` and `DELETE` on an id the caller doesn't own give `404 NOT_FOUND`, the same as a missing one.
- **Limits (showcase proposals, used as is).** 200 conversations per user (`422 LIMIT_REACHED` on the 201st new one; updating an existing one at the cap still works), 200 messages per conversation (`fields.messages = "too_many"`), 20,000 characters per message, measured over the whole message object as JSON (`too_long`), 5 MB of message JSON per user (`422 LIMIT_REACHED`), memo at most 16 KB (`too_long`).
- **Request size.** The 1 MB JSON body limit still applies to `PUT`, so one save is at most about 1 MB (`413` above that).
- **`createdAt`.** Optional. An unreadable value is `422` with `fields.createdAt = "invalid"` (the old backend silently used now); a future time is clamped to now.
- **Stored as JSON, not as bytes.** Messages and memo are kept as PostgreSQL `jsonb`, so they come back with the same content but possibly different key order and spacing.

## D6. Announcements and PDF details (18 Nov 2026)

- **What counts as a PDF.** All three must hold, or the answer is `415 UNSUPPORTED_MEDIA` with `fields.pdf = "not_pdf"`: the file name ends in `.pdf`, the part's `Content-Type` is `application/pdf`, and the content starts with `%PDF-`. A renamed `.exe` fails the content check. Over 5 MB (`MAX_FILE_BYTES`) is `413 PAYLOAD_TOO_LARGE` with `fields.pdf = "too_large"`.
- **Attachments.** Added in Phase H; see D7.
- **Filters.** Bad `page`/`pageSize` values fall back to the defaults (page 1, size 10; at most 50), as the contract says. An unknown `service`, `type` or (admin) `status` is `422 VALIDATION` instead of being ignored. `q` is trimmed and cut to 100 characters.
- **No caching.** Lists, details and the PDF are all sent with `Cache-Control: no-store`, so an unpublished or deleted notice disappears at once. Range and HEAD still work for PDF viewers.
- **Framing.** The PDF endpoint sends `X-Frame-Options: SAMEORIGIN` and `Content-Security-Policy: frame-ancestors 'self'`. That works with the Vite proxy (one origin). A frontend served from a different origin could not embed the PDF.
- **Display names.** The stored PDF name drops folder parts, control, bidi and invisible characters, replaces `<>:"|?*` with `_`, and is cut to 120 characters, always ending in `.pdf`.
- **Not built:** `POST /api/announcements/resolve` (saved items, D3) and `GET /api/admin/audit-logs` (admin phase). Audit entries are already written.

## D7. Attachment details (18 Nov 2026)

- **Types and checks.** Allowed: `.xlsx`, `.png`, `.jpg`, `.jpeg`, `.webp` (D2). The type is detected from the content (PNG, JPEG, `RIFF....WEBP`, `PK 03 04`) and the extension must match it. The browser's `Content-Type` is ignored. A mismatch, or any other type, is `415 UNSUPPORTED_MEDIA` with `fields.attachments = "type"`. A file that has the right signature but is damaged is `415` with `"invalid"`.
- **XLSX.** Opened as a zip in memory, never extracted. Needs `[Content_Types].xml` and `xl/workbook.xml`. Refused with `"type"` if it has `vbaProject.bin` or a macro-enabled content type. Refused with `"invalid"` above 1,000 entries, 50 MB uncompressed in total, or a compression ratio over 100 for an entry over 1 MB, or if an entry is encrypted. Every entry is read through, so a zip that lies about its sizes cannot slip past. Stored unchanged.
- **Images.** The pixel size is checked before decoding: more than 6000 pixels wide or high is `413` with `"too_large"`. Then the image is decoded and written again (PNG as PNG, JPEG as JPEG at quality 90, WebP as PNG per D1). This drops EXIF, location, text chunks and anything hidden after the image. At most two images are decoded at once. **Known limitation:** the EXIF orientation is dropped too, so a phone photo taken sideways may show sideways.
- **Names.** The stored name uses the detected type's extension: `photo.JPEG` becomes `photo.jpg`, `chart.webp` becomes `chart.png`.
- **Limits.** 5 MB per file (`MAX_FILE_BYTES`; after re-encoding for images) gives `413` with `"too_large"`. A sixth attachment is `422 VALIDATION` with `"too_many"`. On update the count is taken after `removeAttachmentIds`, inside the transaction. A refused update changes nothing. Request limit for uploads: 6 × `MAX_FILE_BYTES` + 256 KB.
- **Serving.** `GET /api/files/announcements/attachments/<id>`. Excel is always `attachment`. Images are `inline` (`attachment` with `?download=1`, which needs a session), with `default-src 'none'` and, like the PDF, framing allowed for this site only. A draft's files are `404` except for admins.
- **The switch.** `ATTACHMENTS_ENABLED=false` turns attachments off completely: uploads get `422 ATTACHMENTS_DISABLED` (`"disabled"`), existing attachments are left out of every response (`attachments: []`) and their URLs answer `404`. Nothing is deleted, so switching back on shows them again. `removeAttachmentIds` still works. The PDF is not affected.
- **Dependency.** `golang.org/x/image` v0.23.0, for decoding WebP (D1).

## D8. Bearer-token (JWT) auth replaces session cookies and CSRF (3 Dec 2026)

**This overrides `API_CONTRACT_SHOWCASE.md` section 2** (the `HttpOnly` session cookie and the `csrf_token` / `X-CSRF-Token` pair) and the cookie parts of D4. Decided by the project owner.

**Decision.**

- **Getting a token.** `POST /api/auth/login` (`200`) and `POST /api/auth/register` (`201`) return the User object with one extra field, `token`. No cookie is set by any endpoint.
- **Sending it.** Every request from a signed-in user carries `Authorization: Bearer <token>`. The scheme is case-insensitive. Tokens longer than 2048 characters are ignored.
- **The token.** An HS256 JWT signed with `JWT_SECRET` (required, at least 32 characters; startup fails otherwise). Claims: `sub` = user id, `iss` = `JWT_ISSUER` (default `amar-sheba`), `aud` = `amar-sheba-web`, `iat`, `nbf`, `exp`, and a random `jti`. Only HS256 is accepted (`alg: none` and other algorithms are refused), and `exp` is required. Clock leeway is 5 seconds. The frontend must treat the token as opaque: the role and other user details come from the response body or `GET /api/auth/session`, never from decoding the token.
- **Still server-side sessions.** A valid signature is not enough. The SHA-256 hash of the token must also match a live row in `sessions`, and the token's `sub` must match that row's user. This is what makes revocation work before `exp`:
  - **Logout** deletes the row, so the token stops working immediately.
  - **Idle timeout** (`SESSION_IDLE_TIMEOUT`, 30 min) and **absolute timeout** (`SESSION_MAX_AGE`, 7 days, also the JWT's `exp`) are unchanged.
  - **Suspension** and **account deletion** remove the user's sessions.
  - **Login** issues a new token every time and revokes the one the request carried, if any.
- **Bad tokens.** A missing, malformed, forged, expired or revoked token makes the caller a guest; it is never an error by itself. Routes that need a user then answer `401 UNAUTHENTICATED`, and `GET /api/auth/session` answers `200 null`.
- **CSRF removed.** The CSRF middleware, the `csrf_token` cookie, the `X-CSRF-Token` header, the `CSRF` error code and the per-route `noCSRF` flag are gone. CSRF relies on the browser attaching credentials automatically; it never attaches an `Authorization` header to a cross-site request, so a forged request arrives as a guest.
- **CORS.** Allowed request headers are `Content-Type, Authorization`. `Access-Control-Allow-Credentials` is no longer sent (no cookies). Origins are still exactly `ALLOWED_ORIGINS`.
- **Config.** New: `JWT_SECRET`, `JWT_ISSUER`. Removed: `COOKIE_SECURE`. Changing `JWT_SECRET` signs everyone out.

**Trade-off accepted.** An `HttpOnly` cookie could not be read by JavaScript; a bearer token held by the frontend can be, so an XSS bug would expose it. The defences are the strict Content Security Policy and output escaping on the frontend, the short idle timeout, and server-side revocation. The frontend should keep the token in memory or `sessionStorage` rather than `localStorage` where it can, and never put it in a URL.

**Frontend impact.**

1. Read `token` from the login and register responses and store it.
2. Add `Authorization: Bearer <token>` to every API request (one place, in the fetch wrapper). Stop reading `csrf_token` and stop sending `X-CSRF-Token`. `credentials: "include"` is no longer needed.
3. On page load, if a token is stored, call `GET /api/auth/session` with it. A `null` answer means the token is dead: discard it.
4. On a `401` from any route that needs a user, discard the token and show the user as signed out.
5. On logout, call `POST /api/auth/logout` with the token, then discard it, whatever the answer.
6. **Downloads.** `?download=1` needs a signed-in user, and a plain `<a href>` cannot send the header. Fetch the file with the header, then save the blob (for example with `URL.createObjectURL`). Viewing PDFs and images inline is public and works with plain links as before.
