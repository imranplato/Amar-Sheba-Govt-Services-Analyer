package repo

import (
	"errors"

	"github.com/jackc/pgx/v5/pgconn"
)

// Errors the handlers check with errors.Is.
var (
	ErrNotFound   = errors.New("not found")
	ErrEmailTaken = errors.New("email already registered")
)

// isUniqueViolation reports a PostgreSQL unique_violation (23505) on the
// named constraint or index ("" matches any).
func isUniqueViolation(err error, constraint string) bool {
	var pg *pgconn.PgError
	return errors.As(err, &pg) && pg.Code == "23505" && (constraint == "" || pg.ConstraintName == constraint)
}
