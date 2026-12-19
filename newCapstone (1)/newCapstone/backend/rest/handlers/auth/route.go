package auth

import (
	"net/http"

	"amar_sheba/rest/middlewares"
)

// RegisterRoutes registers every auth route. POST /auth/register is
// rate limited per IP; login is throttled inside the handler (failures
// only).
func RegisterRoutes(m *middlewares.Manager, h *Handler) {
	registerLimit := func(next http.Handler) http.Handler {
		return h.limits.PerIP(RegisterPerIP, h.cnf.TrustProxy, next)
	}
	m.Handle(middlewares.Route{Pattern: "POST /auth/register", Access: middlewares.AccessPublic, Handler: h.Register, Wrap: registerLimit})
	m.Handle(middlewares.Route{Pattern: "POST /auth/login", Access: middlewares.AccessPublic, Handler: h.Login})
	m.Handle(middlewares.Route{Pattern: "POST /auth/logout", Access: middlewares.AccessPublic, Handler: h.Logout})
	m.Handle(middlewares.Route{Pattern: "GET /auth/session", Access: middlewares.AccessPublic, Handler: h.Session})
	m.Handle(middlewares.Route{Pattern: "GET /auth/me", Access: middlewares.AccessPublic, Handler: h.Session}) // alias
}
