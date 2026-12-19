// Package admin implements the admin-only user endpoints
// (API_CONTRACT.md section 7). Every route here is registered as
// RequireAdmin, so the handlers can assume an admin caller.
package admin

import (
	"time"

	"amar_sheba/repo"
)

// Handler serves /api/admin/users*.
type Handler struct {
	users repo.UserRepo
}

// NewHandler builds the admin handlers.
func NewHandler(users repo.UserRepo) *Handler {
	return &Handler{users: users}
}

// AdminUser is the contract's AdminUser: the public fields plus status
// and timestamps. Never the password hash.
type AdminUser struct {
	ID          string     `json:"id"`
	Name        string     `json:"name"`
	Email       string     `json:"email"`
	Lang        string     `json:"lang"`
	Role        string     `json:"role"`
	Status      string     `json:"status"`
	LastLoginAt *time.Time `json:"lastLoginAt"`
	CreatedAt   time.Time  `json:"createdAt"`
	UpdatedAt   time.Time  `json:"updatedAt"`
}

func toAdminUser(u *repo.User) AdminUser {
	return AdminUser{
		ID: u.ID, Name: u.Name, Email: u.Email, Lang: u.Lang, Role: u.Role,
		Status: u.Status, LastLoginAt: u.LastLoginAt, CreatedAt: u.CreatedAt, UpdatedAt: u.UpdatedAt,
	}
}
