-- Accounts. The app stores email lower-cased; the unique index on
-- lower(email) also stops a mixed-case duplicate from slipping in.
CREATE TABLE users (
    id            uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
    name          text        NOT NULL CHECK (char_length(name) BETWEEN 1 AND 100),
    email         text        NOT NULL CHECK (char_length(email) BETWEEN 3 AND 254),
    password_hash text        NOT NULL,
    lang          text        NOT NULL DEFAULT 'bn' CHECK (lang IN ('bn', 'en')),
    role          text        NOT NULL DEFAULT 'user' CHECK (role IN ('user', 'admin')),
    status        text        NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'suspended')),
    last_login_at timestamptz,
    created_at    timestamptz NOT NULL DEFAULT now(),
    updated_at    timestamptz NOT NULL DEFAULT now()
);

CREATE UNIQUE INDEX users_email_lower_key ON users (lower(email));
