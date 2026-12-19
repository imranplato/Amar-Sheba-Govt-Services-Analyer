package admin

import "amar_sheba/rest/middlewares"

// RegisterRoutes registers the admin-only user routes. Stats, the user
// list, user status and the audit-log list are not built yet (admin
// phase); the admin announcement routes belong to the announcements
// resource.
func RegisterRoutes(m *middlewares.Manager, h *Handler) {
	m.Handle(middlewares.Route{Pattern: "GET /admin/users/{id}", Access: middlewares.AccessAdmin, Handler: h.GetUserByID})
}
