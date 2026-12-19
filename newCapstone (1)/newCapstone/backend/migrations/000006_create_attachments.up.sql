-- Files of an announcement: at most one PDF, plus Excel and image attachments.
-- storage_name is a random UUID file name in the private UPLOAD_DIR.
-- display_name is the sanitized original name and is never used as a path.
-- WebP uploads are stored as PNG (DECISIONS.md D1), so image/webp never appears.
CREATE TABLE attachments (
    id              uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
    announcement_id uuid        NOT NULL REFERENCES announcements (id) ON DELETE CASCADE,
    kind            text        NOT NULL CHECK (kind IN ('pdf', 'excel', 'image')),
    display_name    text        NOT NULL CHECK (char_length(display_name) BETWEEN 1 AND 255),
    storage_name    text        NOT NULL UNIQUE,
    mime_type       text        NOT NULL CHECK (mime_type IN (
                        'application/pdf',
                        'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                        'image/png',
                        'image/jpeg')),
    size_bytes      bigint      NOT NULL CHECK (size_bytes > 0),
    created_at      timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX attachments_announcement_idx ON attachments (announcement_id);
-- One PDF per announcement.
CREATE UNIQUE INDEX attachments_one_pdf_key ON attachments (announcement_id) WHERE kind = 'pdf';
