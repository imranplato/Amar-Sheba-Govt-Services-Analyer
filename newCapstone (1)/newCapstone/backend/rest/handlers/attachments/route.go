package attachments

import "amar_sheba/rest/middlewares"

// RegisterRoutes registers the file routes. Both are public; a draft's
// files are 404 except for admins, and ?download=1 needs a session.
func RegisterRoutes(m *middlewares.Manager, h *Handler) {
	m.Handle(middlewares.Route{Pattern: "GET /files/announcements/{file}", Access: middlewares.AccessPublic, Handler: h.ServePDF})
	m.Handle(middlewares.Route{Pattern: "GET /files/announcements/attachments/{id}", Access: middlewares.AccessPublic, Handler: h.ServeAttachment})
}
