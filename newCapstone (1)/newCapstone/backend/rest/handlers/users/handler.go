// Package users implements the signed-in user's own account: changing the
// profile and deleting the account (API_CONTRACT.md section 2). Signing in
// and out is the auth resource.
package users

import (
	"amar_sheba/config"
	"amar_sheba/repo"
)

// Handler serves the users routes (see route.go).
type Handler struct {
	cnf   *config.Config
	users repo.UserRepo
}

// NewHandler builds the account handlers.
func NewHandler(cnf *config.Config, users repo.UserRepo) *Handler {
	return &Handler{cnf: cnf, users: users}
}
