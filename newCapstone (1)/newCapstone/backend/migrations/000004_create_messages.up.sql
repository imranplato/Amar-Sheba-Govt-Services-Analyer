-- Messages are stored exactly as the frontend sent them (JSON objects).
-- user_id is repeated here so the per-user 5 MB quota is one cheap SUM.
CREATE TABLE messages (
    id              uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id uuid        NOT NULL REFERENCES conversations (id) ON DELETE CASCADE,
    user_id         uuid        NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    position        integer     NOT NULL CHECK (position >= 0),
    body            jsonb       NOT NULL CHECK (jsonb_typeof(body) = 'object'),
    size_bytes      integer     NOT NULL CHECK (size_bytes > 0),
    created_at      timestamptz NOT NULL DEFAULT now(),
    UNIQUE (conversation_id, position)
);

CREATE INDEX messages_user_id_idx ON messages (user_id);
