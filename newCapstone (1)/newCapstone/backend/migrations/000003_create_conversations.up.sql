-- Chat history. client_id is the frontend's c_... id, unique per user;
-- the primary key is an internal UUID (API_CONTRACT_SHOWCASE.md section 3).
CREATE TABLE conversations (
    id         uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id    uuid        NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    client_id  text        NOT NULL CHECK (client_id ~ '^c_[A-Za-z0-9_-]{1,64}$'),
    title      text        NOT NULL CHECK (char_length(title) BETWEEN 1 AND 200),
    memo       jsonb       NOT NULL DEFAULT '{}'::jsonb CHECK (jsonb_typeof(memo) = 'object'),
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (user_id, client_id)
);

-- The history list: one user's conversations, newest first.
CREATE INDEX conversations_user_updated_idx ON conversations (user_id, updated_at DESC);
