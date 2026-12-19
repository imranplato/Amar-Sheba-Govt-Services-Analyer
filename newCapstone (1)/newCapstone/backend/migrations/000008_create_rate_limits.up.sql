-- Fixed-window rate-limit counters (login throttling, registration, and
-- later /api/ask). key is "<rule>:<hash of the value>", so no email or IP
-- is stored in clear text. Old windows are deleted by the server every
-- few minutes.
CREATE TABLE rate_limits (
    key            text        NOT NULL CHECK (char_length(key) BETWEEN 1 AND 200),
    window_start   timestamptz NOT NULL,
    window_seconds integer     NOT NULL CHECK (window_seconds > 0),
    count          integer     NOT NULL DEFAULT 1 CHECK (count >= 0),
    PRIMARY KEY (key, window_start)
);

CREATE INDEX rate_limits_window_start_idx ON rate_limits (window_start);
