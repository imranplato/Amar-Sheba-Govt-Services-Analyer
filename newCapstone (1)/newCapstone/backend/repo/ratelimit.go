package repo

import (
	"context"
	"database/sql"
	"errors"
	"time"

	"github.com/jmoiron/sqlx"
)

// RateLimitRepo keeps fixed-window counters in PostgreSQL, so limits hold
// across restarts. A window starts at a multiple of its length since the
// Unix epoch (e.g. every full quarter hour for 15 minutes).
type RateLimitRepo interface {
	// Hit adds one to key's current window and returns the new count and
	// the time until the window ends. Atomic, so concurrent hits never
	// lose a count.
	Hit(ctx context.Context, key string, window time.Duration) (count int, resetIn time.Duration, err error)
	// Count returns the current window's count without changing it (0 if none).
	Count(ctx context.Context, key string, window time.Duration) (count int, resetIn time.Duration, err error)
	// Reset deletes every window of key.
	Reset(ctx context.Context, key string) error
	// DeleteExpired removes finished windows and returns how many.
	DeleteExpired(ctx context.Context) (int64, error)
}

type rateLimitRepo struct{ db *sqlx.DB }

// NewRateLimitRepo returns a RateLimitRepo on db.
func NewRateLimitRepo(db *sqlx.DB) RateLimitRepo { return &rateLimitRepo{db: db} }

// currentWindow is the start of the current window for $2 seconds.
const currentWindow = `to_timestamp((floor(extract(epoch FROM now()) / $2::int) * $2::int)::float8)`

const resetIn = `extract(epoch FROM (window_start + make_interval(secs => window_seconds) - now()))::float8`

func windowSeconds(w time.Duration) int {
	if s := int(w / time.Second); s > 0 {
		return s
	}
	return 1
}

func (r *rateLimitRepo) Hit(ctx context.Context, key string, window time.Duration) (int, time.Duration, error) {
	var row struct {
		Count   int     `db:"count"`
		ResetIn float64 `db:"reset_in"`
	}
	err := r.db.GetContext(ctx, &row, `
		INSERT INTO rate_limits AS rl (key, window_start, window_seconds, count)
		VALUES ($1, `+currentWindow+`, $2::int, 1)
		ON CONFLICT (key, window_start) DO UPDATE SET count = rl.count + 1
		RETURNING count, `+resetIn+` AS reset_in`,
		key, windowSeconds(window))
	if err != nil {
		return 0, 0, err
	}
	return row.Count, seconds(row.ResetIn), nil
}

func (r *rateLimitRepo) Count(ctx context.Context, key string, window time.Duration) (int, time.Duration, error) {
	var row struct {
		Count   int     `db:"count"`
		ResetIn float64 `db:"reset_in"`
	}
	err := r.db.GetContext(ctx, &row, `
		SELECT count, `+resetIn+` AS reset_in
		FROM rate_limits
		WHERE key = $1 AND window_start = `+currentWindow,
		key, windowSeconds(window))
	if errors.Is(err, sql.ErrNoRows) {
		return 0, 0, nil
	}
	if err != nil {
		return 0, 0, err
	}
	return row.Count, seconds(row.ResetIn), nil
}

func (r *rateLimitRepo) Reset(ctx context.Context, key string) error {
	_, err := r.db.ExecContext(ctx, `DELETE FROM rate_limits WHERE key = $1`, key)
	return err
}

func (r *rateLimitRepo) DeleteExpired(ctx context.Context) (int64, error) {
	res, err := r.db.ExecContext(ctx, `
		DELETE FROM rate_limits
		WHERE window_start + make_interval(secs => window_seconds) <= now()`)
	if err != nil {
		return 0, err
	}
	return res.RowsAffected()
}

func seconds(f float64) time.Duration {
	if f < 0 {
		return 0
	}
	return time.Duration(f * float64(time.Second))
}
