-- Announcements with bilingual text ([bn, en] pairs in the API).
CREATE TABLE announcements (
    id           uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
    title_bn     text        NOT NULL CHECK (char_length(title_bn) <= 200),
    title_en     text        NOT NULL CHECK (char_length(title_en) <= 200),
    summary_bn   text        NOT NULL CHECK (char_length(summary_bn) <= 1000),
    summary_en   text        NOT NULL CHECK (char_length(summary_en) <= 1000),
    issuer_bn    text        NOT NULL CHECK (char_length(issuer_bn) <= 200),
    issuer_en    text        NOT NULL CHECK (char_length(issuer_en) <= 200),
    -- The frontend's service ids. Change both lists together.
    services     text[]      NOT NULL CHECK (
                     cardinality(services) >= 1
                     AND services <@ ARRAY['nid', 'passport', 'driving', 'landtax', 'gd', 'ereturn', 'edu']::text[]),
    type         text        NOT NULL CHECK (type IN ('notice', 'gazette', 'circular', 'deadline', 'press')),
    date         date        NOT NULL,
    source_url   text        NOT NULL DEFAULT '' CHECK (
                     source_url = '' OR (source_url ~* '^https?://' AND char_length(source_url) <= 2048)),
    is_sample    boolean     NOT NULL DEFAULT false,
    status       text        NOT NULL DEFAULT 'draft' CHECK (status IN ('draft', 'published')),
    published_at timestamptz,
    created_by   uuid        REFERENCES users (id) ON DELETE SET NULL,
    updated_by   uuid        REFERENCES users (id) ON DELETE SET NULL,
    created_at   timestamptz NOT NULL DEFAULT now(),
    updated_at   timestamptz NOT NULL DEFAULT now()
);

-- Public list: published only, newest date first.
CREATE INDEX announcements_status_date_idx ON announcements (status, date DESC);
-- Admin list: newest updated_at first.
CREATE INDEX announcements_updated_idx ON announcements (updated_at DESC);
-- The ?service= filter.
CREATE INDEX announcements_services_idx ON announcements USING gin (services);
