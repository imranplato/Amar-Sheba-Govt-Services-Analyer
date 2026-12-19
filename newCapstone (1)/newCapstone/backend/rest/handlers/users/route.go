package users

import "amar_sheba/rest/middlewares"

// RegisterRoutes registers the signed-in user's account routes.
func RegisterRoutes(m *middlewares.Manager, h *Handler) {
	m.Handle(middlewares.Route{Pattern: "PATCH /auth/profile", Access: middlewares.AccessUser, Handler: h.UpdateProfile})
	m.Handle(middlewares.Route{Pattern: "DELETE /auth/account", Access: middlewares.AccessUser, Handler: h.DeleteAccount})
}
