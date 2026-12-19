package repo

import (
	"context"
	"database/sql"
	"errors"
	"time"

	"github.com/jmoiron/sqlx"
)

// Session is a row of sessions (without the token hash).
type Session struct {
	ID         string    `db:"session_id"`
	LastSeenAt time.Time `db:"session_last_seen_at"`
	ExpiresAt  time.Time `db:"session_expires_at"`
}

// NewSession is what Create needs. MaxAge is the absolute timeout.
type NewSession struct {
	UserID    string
	TokenHash []byte
	MaxAge    time.Duration
	IP        string // "" when unknown
	UserAgent string
}

// SessionRepo reads and writes the sessions table. Every lookup is by the
// SHA-256 hash of the cookie token; the token itself is never stored.
type SessionRepo interface {
	Create(ctx context.Context, s NewSession) error
	// FindActive returns the session and its user when the token hash
	// exists, the absolute timeout has not passed and the session was used
	// within `idle`. ErrNotFound otherwise.
	FindActive(ctx context.Context, tokenHash []byte, idle time.Duration) (*Session, *User, error)
	// Touch moves last_seen_at to now (at most once a minute per session,
	// so busy pages do not write on every request).
	Touch(ctx context.Context, id string) error
	// DeleteByTokenHash revokes one session (logout). No error if none.
	DeleteByTokenHash(ctx context.Context, tokenHash []byte) error
	// DeleteStale removes the user's expired or idle sessions.
	DeleteStale(ctx context.Context, userID string, idle time.Duration) error
}

const maxUserAgent = 512

type sessionRepo struct{ db *sqlx.DB }

// NewSessionRepo returns a SessionRepo on db.
func NewSessionRepo(db *sqlx.DB) SessionRepo { return &sessionRepo{db: db} }

func (r *sessionRepo) Create(ctx context.Context, s NewSession) error {
	_, err := r.db.ExecContext(ctx, `
		INSERT INTO sessions (user_id, token_hash, expires_at, ip_address, user_agent)
		VALUES ($1::uuid, $2, now() + make_interval(secs => $3), NULLIF($4::text, '')::inet, NULLIF($5::text, ''))`,
		s.UserID, s.TokenHash, s.MaxAge.Seconds(), s.IP, truncateRunes(s.UserAgent, maxUserAgent))
	return err
}

func (r *sessionRepo) FindActive(ctx context.Context, tokenHash []byte, idle time.Duration) (*Session, *User, error) {
	var row struct {
		Session
		User
	}
	err := r.db.GetContext(ctx, &row, `
		SELECT s.id::text AS session_id, s.last_seen_at AS session_last_seen_at, s.expires_at AS session_expires_at,
		       u.id::text AS id, u.name, u.email, u.password_hash, u.lang, u.role, u.status,
		       u.last_login_at, u.created_at, u.updated_at
		FROM sessions s
		JOIN users u ON u.id = s.user_id
		WHERE s.token_hash = $1
		  AND s.expires_at > now()
		  AND s.last_seen_at > now() - make_interval(secs => $2)`,
		tokenHash, idle.Seconds())
	if errors.Is(err, sql.ErrNoRows) {
		return nil, nil, ErrNotFound
	}
	if err != nil {
		return nil, nil, err
	}
	return &row.Session, &row.User, nil
}

func (r *sessionRepo) Touch(ctx context.Context, id string) error {
	_, err := r.db.ExecContext(ctx, `
		UPDATE sessions SET last_seen_at = now()
		WHERE id = $1::uuid AND last_seen_at < now() - interval '1 minute'`, id)
	return err
}

func (r *sessionRepo) DeleteByTokenHash(ctx context.Context, tokenHash []byte) error {
	_, err := r.db.ExecContext(ctx, `DELETE FROM sessions WHERE token_hash = $1`, tokenHash)
	return err
}

func (r *sessionRepo) DeleteStale(ctx context.Context, userID string, idle time.Duration) error {
	_, err := r.db.ExecContext(ctx, `
		DELETE FROM sessions
		WHERE user_id = $1::uuid
		  AND (expires_at <= now() OR last_seen_at <= now() - make_interval(secs => $2))`,
		userID, idle.Seconds())
	return err
}

func truncateRunes(s string, max int) string {
	r := []rune(s)
	if len(r) <= max {
		return s
	}
	return string(r[:max])
}
