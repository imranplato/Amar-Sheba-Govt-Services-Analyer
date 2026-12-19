// Package auth implements signing in and out: register, login, logout and
// the session endpoints (API_CONTRACT.md section 2). Profile changes and
// account deletion are the users resource.
package auth

import (
	"net/http"
	"time"

	"amar_sheba/config"
	"amar_sheba/repo"
	"amar_sheba/rest/middlewares"
	"amar_sheba/util"
)

// Login throttling (API_CONTRACT_SHOWCASE.md section 2): FAILED logins are
// counted per account and per IP, in PostgreSQL.
var (
	LoginPerAccount = middlewares.Rule{Name: "login-account", Limit: 5, Window: 15 * time.Minute}
	LoginPerIP      = middlewares.Rule{Name: "login-ip", Limit: 20, Window: 15 * time.Minute}
	// RegisterPerIP counts every registration attempt (applied in routes).
	RegisterPerIP = middlewares.Rule{Name: "register-ip", Limit: 10, Window: time.Hour}
)

// Handler serves the auth routes (see route.go).
type Handler struct {
	cnf      *config.Config
	users    repo.UserRepo
	sessions repo.SessionRepo
	limits   *middlewares.Limiter
}

// NewHandler builds the account handlers.
func NewHandler(cnf *config.Config, users repo.UserRepo, sessions repo.SessionRepo, limits *middlewares.Limiter) *Handler {
	return &Handler{cnf: cnf, users: users, sessions: sessions, limits: limits}
}

// authResponse is the login/register reply: the user plus their new JWT.
type authResponse struct {
	util.PublicUser
	Token string `json:"token"`
}

// startSession issues a NEW signed JWT (never reuses the caller's, which
// stops session fixation), revokes the old session, and stores the new
// token's hash so logout and suspension can revoke it before it expires.
func (h *Handler) startSession(r *http.Request, u *repo.User) (string, error) {
	if old := middlewares.CurrentIdentity(r); old != nil {
		if err := h.sessions.DeleteByTokenHash(r.Context(), old.TokenHash); err != nil {
			return "", err
		}
	}
	token, err := util.NewJWT([]byte(h.cnf.JWTSecret), h.cnf.JWTIssuer, u.ID, h.cnf.SessionMaxAge)
	if err != nil {
		return "", err
	}
	err = h.sessions.Create(r.Context(), repo.NewSession{
		UserID:    u.ID,
		TokenHash: util.HashToken(token),
		MaxAge:    h.cnf.SessionMaxAge,
		IP:        util.ClientIP(r, h.cnf.TrustProxy),
		UserAgent: r.UserAgent(),
	})
	return token, err
}
