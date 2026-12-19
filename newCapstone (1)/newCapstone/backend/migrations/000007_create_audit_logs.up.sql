-- Admin actions: who, what, when, target. Never file contents, questions
-- or answers. actor_email is copied so the entry survives the user's deletion.
CREATE TABLE audit_logs (
    id          bigint      GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    actor_id    uuid        REFERENCES users (id) ON DELETE SET NULL,
    actor_email text        NOT NULL DEFAULT '',
    action      text        NOT NULL CHECK (char_length(action) BETWEEN 1 AND 64),
    entity_type text        NOT NULL CHECK (char_length(entity_type) BETWEEN 1 AND 64),
    entity_id   text        NOT NULL DEFAULT '',
    details     jsonb       NOT NULL DEFAULT '{}'::jsonb CHECK (jsonb_typeof(details) = 'object'),
    ip_address  inet,
    created_at  timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX audit_logs_created_idx ON audit_logs (created_at DESC);
CREATE INDEX audit_logs_entity_idx  ON audit_logs (entity_type, entity_id);
CREATE INDEX audit_logs_actor_idx   ON audit_logs (actor_id);
