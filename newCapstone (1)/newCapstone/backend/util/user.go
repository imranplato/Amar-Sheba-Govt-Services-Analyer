package util

import (
	"time"

	"amar_sheba/repo"
)

// PublicUser is the contract's User object (API_CONTRACT.md section 2),
// shared by the auth and users resources. Built field by field, so the
// password hash and status can never leak into a response.
type PublicUser struct {
	ID        string    `json:"id"`
	Name      string    `json:"name"`
	Email     string    `json:"email"`
	Lang      string    `json:"lang"`
	Role      string    `json:"role"`
	CreatedAt time.Time `json:"createdAt"`
}

// ToPublicUser copies the public fields of u.
func ToPublicUser(u *repo.User) PublicUser {
	return PublicUser{ID: u.ID, Name: u.Name, Email: u.Email, Lang: u.Lang, Role: u.Role, CreatedAt: u.CreatedAt}
}
