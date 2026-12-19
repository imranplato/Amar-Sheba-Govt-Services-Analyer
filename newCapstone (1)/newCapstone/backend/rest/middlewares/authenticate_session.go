package middlewares

import (
	"errors"
	"log/slog"
	"net/http"
	"strings"
	"time"

	"amar_sheba/repo"
	"amar_sheba/util"
)

// Sessions loads the signed-in user on every request.
type Sessions struct {
	Repo   repo.SessionRepo
	Idle   time.Duration
	Secret []byte // JWT signing secret
	Issuer string
}

// maxTokenLen bounds the Authorization header we bother to parse.
const maxTokenLen = 2048

// bearerToken returns the token from "Authorization: Bearer <token>", or "".
func bearerToken(r *http.Request) string {
	const prefix = "Bearer "
	h := r.Header.Get("Authorization")
	if len(h) > len(prefix) && strings.EqualFold(h[:len(prefix)], prefix) {
		return strings.TrimSpace(h[len(prefix):])
	}
	return ""
}

// LoadSession reads the bearer JWT. It must have a valid signature, issuer,
// audience and expiry, AND its hash must match a live session row: the row
// is what lets logout, idle timeout and suspension revoke a token before it
// expires. A valid token puts the user in the request context; anything
// else leaves the caller a guest. A suspended user's session is deleted.
// The role always comes from the database row, never the token.
func (s *Sessions) LoadSession(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		raw := bearerToken(r)
		if raw == "" || len(raw) > maxTokenLen {
			next.ServeHTTP(w, r)
			return
		}
		claims, err := util.ParseJWT(raw, s.Secret, s.Issuer)
		if err != nil {
			next.ServeHTTP(w, r)
			return
		}

		hash := util.HashToken(raw)
		sess, user, err := s.Repo.FindActive(r.Context(), hash, s.Idle)
		switch {
		case errors.Is(err, repo.ErrNotFound):
			next.ServeHTTP(w, r)
			return
		case err != nil:
			util.SendServerError(w, "load session", err)
			return
		}
		// Defence in depth: the token must name the user its session belongs to.
		if claims.Subject != user.ID {
			next.ServeHTTP(w, r)
			return
		}

		if user.Status != repo.StatusActive {
			if err := s.Repo.DeleteByTokenHash(r.Context(), hash); err != nil {
				slog.Error("delete suspended user's session", "error", err)
			}
			next.ServeHTTP(w, r)
			return
		}

		if err := s.Repo.Touch(r.Context(), sess.ID); err != nil {
			slog.Warn("touch session", "error", err) // not fatal: the request can go on
		}
		next.ServeHTTP(w, WithIdentity(r, &Identity{User: user, SessionID: sess.ID, TokenHash: hash}))
	})
}

// RequireUser answers 401 UNAUTHENTICATED for guests.
func RequireUser(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if CurrentUser(r) == nil {
			util.SendError(w, http.StatusUnauthorized, util.CodeUnauthenticated, "Please log in")
			return
		}
		next.ServeHTTP(w, r)
	})
}
