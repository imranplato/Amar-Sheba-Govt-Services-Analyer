package chat

import (
	"net/http"
	"time"

	"amar_sheba/config"
	"amar_sheba/rest/middlewares"
)

// RegisterRoutes registers POST /ask: public (guests allowed),
// nothing stored (DECISIONS.md D4). It is rate limited per signed-in
// user (ASK_RATE_PER_MINUTE) or, for guests, per IP
// (ASK_GUEST_RATE_PER_MINUTE).
func RegisterRoutes(m *middlewares.Manager, h *Handler, limiter *middlewares.Limiter, cnf *config.Config) {
	userRule := middlewares.Rule{Name: "ask-user", Limit: cnf.AskRatePerMinute, Window: time.Minute}
	guestRule := middlewares.Rule{Name: "ask-guest-ip", Limit: cnf.AskGuestRatePerMinute, Window: time.Minute}
	askLimit := func(next http.Handler) http.Handler {
		return limiter.PerUserOrIP(userRule, guestRule, cnf.TrustProxy, next)
	}
	m.Handle(middlewares.Route{Pattern: "POST /ask", Access: middlewares.AccessPublic, Handler: h.Ask, Wrap: askLimit})
}
