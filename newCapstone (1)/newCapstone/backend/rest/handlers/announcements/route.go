package announcements

import (
	"amar_sheba/repo"
	"amar_sheba/rest/middlewares"
)

// RegisterRoutes registers the public announcement routes and the admin
// routes under /api/admin/announcements. Create and update take multipart
// uploads: one PDF and up to 5 attachments plus the data part and
// multipart overhead, and each part has its own limit too.
func RegisterRoutes(m *middlewares.Manager, h *Handler) {
	uploadLimit := (1+repo.MaxAttachments)*h.cnf.MaxFileBytes + 256<<10

	m.Handle(middlewares.Route{Pattern: "GET /announcements", Access: middlewares.AccessPublic, Handler: h.List})
	m.Handle(middlewares.Route{Pattern: "GET /announcements/{id}", Access: middlewares.AccessPublic, Handler: h.Get})

	m.Handle(middlewares.Route{Pattern: "GET /admin/announcements", Access: middlewares.AccessAdmin, Handler: h.AdminList})
	m.Handle(middlewares.Route{Pattern: "POST /admin/announcements", Access: middlewares.AccessAdmin, Handler: h.Create, MaxBody: uploadLimit})
	m.Handle(middlewares.Route{Pattern: "PUT /admin/announcements/{id}", Access: middlewares.AccessAdmin, Handler: h.Update, MaxBody: uploadLimit})
	m.Handle(middlewares.Route{Pattern: "PATCH /admin/announcements/{id}/status", Access: middlewares.AccessAdmin, Handler: h.SetStatus})
	m.Handle(middlewares.Route{Pattern: "DELETE /admin/announcements/{id}", Access: middlewares.AccessAdmin, Handler: h.Delete})
}
