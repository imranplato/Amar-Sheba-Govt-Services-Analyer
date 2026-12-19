-- Server-side sessions. Only a SHA-256 hash of the cookie token is stored,
-- so a database leak does not hand out working sessions.
CREATE TABLE sessions (
    id           uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id      uuid        NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    token_hash   bytea       NOT NULL UNIQUE CHECK (octet_length(token_hash) = 32),
    created_at   timestamptz NOT NULL DEFAULT now(),
    last_seen_at timestamptz NOT NULL DEFAULT now(), -- the idle timeout counts from here
    expires_at   timestamptz NOT NULL,               -- the absolute timeout
    ip_address   inet,
    user_agent   text        CHECK (char_length(user_agent) <= 512)
);

CREATE INDEX sessions_user_id_idx    ON sessions (user_id);
CREATE INDEX sessions_expires_at_idx ON sessions (expires_at);
