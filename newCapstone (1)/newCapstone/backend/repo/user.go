package repo

import (
	"context"
	"database/sql"
	"errors"
	"time"

	"github.com/jmoiron/sqlx"
)

// Roles and statuses (CHECK constraints in migration 000001).
const (
	RoleUser        = "user"
	RoleAdmin       = "admin"
	StatusActive    = "active"
	StatusSuspended = "suspended"
)

// User is a row of users. It is never sent to a client as-is: handlers
// copy the public fields into a response struct.
type User struct {
	ID           string     `db:"id"`
	Name         string     `db:"name"`
	Email        string     `db:"email"`
	PasswordHash string     `db:"password_hash"`
	Lang         string     `db:"lang"`
	Role         string     `db:"role"`
	Status       string     `db:"status"`
	LastLoginAt  *time.Time `db:"last_login_at"`
	CreatedAt    time.Time  `db:"created_at"`
	UpdatedAt    time.Time  `db:"updated_at"`
}

// NewUser is what Create needs. Role is set by the server only (register
// always passes RoleUser; createadmin passes RoleAdmin).
type NewUser struct {
	Name         string
	Email        string
	PasswordHash string
	Lang         string
	Role         string
}

// ProfileUpdate changes only the fields that are not nil.
type ProfileUpdate struct {
	Name *string
	Lang *string
}

// UserRepo reads and writes the users table.
type UserRepo interface {
	// Create inserts a user. ErrEmailTaken if the email exists.
	Create(ctx context.Context, u NewUser) (*User, error)
	// GetByID returns ErrNotFound for an unknown id.
	GetByID(ctx context.Context, id string) (*User, error)
	// GetByEmail matches case-insensitively. ErrNotFound if none.
	GetByEmail(ctx context.Context, email string) (*User, error)
	// UpdateProfile changes name and/or lang. ErrNotFound if the user is gone.
	UpdateProfile(ctx context.Context, id string, p ProfileUpdate) (*User, error)
	// RecordLogin sets last_login_at to now.
	RecordLogin(ctx context.Context, id string) error
	// Delete removes the user; sessions, conversations and messages go
	// with it (ON DELETE CASCADE). ErrNotFound if already gone.
	Delete(ctx context.Context, id string) error
}

// id::text keeps the scan independent of how the driver returns uuid.
const userColumns = `id::text AS id, name, email, password_hash, lang, role, status,
	last_login_at, created_at, updated_at`

type userRepo struct{ db *sqlx.DB }

// NewUserRepo returns a UserRepo on db.
func NewUserRepo(db *sqlx.DB) UserRepo { return &userRepo{db: db} }

func (r *userRepo) Create(ctx context.Context, u NewUser) (*User, error) {
	var out User
	err := r.db.GetContext(ctx, &out, `
		INSERT INTO users (name, email, password_hash, lang, role)
		VALUES ($1, $2, $3, $4, $5)
		RETURNING `+userColumns,
		u.Name, u.Email, u.PasswordHash, u.Lang, u.Role)
	if isUniqueViolation(err, "users_email_lower_key") {
		return nil, ErrEmailTaken
	}
	if err != nil {
		return nil, err
	}
	return &out, nil
}

func (r *userRepo) GetByID(ctx context.Context, id string) (*User, error) {
	return r.getOne(ctx, `SELECT `+userColumns+` FROM users WHERE id = $1::uuid`, id)
}

func (r *userRepo) GetByEmail(ctx context.Context, email string) (*User, error) {
	return r.getOne(ctx, `SELECT `+userColumns+` FROM users WHERE lower(email) = lower($1)`, email)
}

func (r *userRepo) UpdateProfile(ctx context.Context, id string, p ProfileUpdate) (*User, error) {
	return r.getOne(ctx, `
		UPDATE users
		SET name = COALESCE($2, name), lang = COALESCE($3, lang), updated_at = now()
		WHERE id = $1::uuid
		RETURNING `+userColumns, id, p.Name, p.Lang)
}

func (r *userRepo) RecordLogin(ctx context.Context, id string) error {
	_, err := r.db.ExecContext(ctx, `UPDATE users SET last_login_at = now() WHERE id = $1::uuid`, id)
	return err
}

func (r *userRepo) Delete(ctx context.Context, id string) error {
	res, err := r.db.ExecContext(ctx, `DELETE FROM users WHERE id = $1::uuid`, id)
	if err != nil {
		return err
	}
	if n, err := res.RowsAffected(); err == nil && n == 0 {
		return ErrNotFound
	}
	return err
}

func (r *userRepo) getOne(ctx context.Context, query string, args ...any) (*User, error) {
	var u User
	err := r.db.GetContext(ctx, &u, query, args...)
	if errors.Is(err, sql.ErrNoRows) {
		return nil, ErrNotFound
	}
	if err != nil {
		return nil, err
	}
	return &u, nil
}
