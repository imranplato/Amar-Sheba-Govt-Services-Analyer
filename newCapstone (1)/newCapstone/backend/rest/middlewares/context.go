package middlewares

import (
	"context"
	"net/http"

	"amar_sheba/repo"
)

// Identity is the signed-in caller, as loaded from the session cookie.
type Identity struct {
	User      *repo.User
	SessionID string
	TokenHash []byte
}

type ctxKey struct{}

// CurrentIdentity returns the caller's identity, or nil for a guest.
func CurrentIdentity(r *http.Request) *Identity {
	id, _ := r.Context().Value(ctxKey{}).(*Identity)
	return id
}

// CurrentUser returns the signed-in user, or nil for a guest.
func CurrentUser(r *http.Request) *repo.User {
	if id := CurrentIdentity(r); id != nil {
		return id.User
	}
	return nil
}

// WithIdentity returns a request carrying id (used by tests and LoadSession).
func WithIdentity(r *http.Request, id *Identity) *http.Request {
	return r.WithContext(context.WithValue(r.Context(), ctxKey{}, id))
}

// IsAdmin reports whether the caller is a signed-in admin.
func IsAdmin(r *http.Request) bool {
	u := CurrentUser(r)
	return u != nil && u.Role == repo.RoleAdmin
}
