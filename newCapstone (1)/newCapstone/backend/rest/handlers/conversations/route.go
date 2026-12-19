package conversations

import "amar_sheba/rest/middlewares"

// RegisterRoutes registers the chat-history routes. Every one needs a
// signed-in user, and every query filters by that user's id.
func RegisterRoutes(m *middlewares.Manager, h *Handler) {
	m.Handle(middlewares.Route{Pattern: "GET /conversations", Access: middlewares.AccessUser, Handler: h.List})
	m.Handle(middlewares.Route{Pattern: "GET /conversations/{id}", Access: middlewares.AccessUser, Handler: h.Get})
	m.Handle(middlewares.Route{Pattern: "PUT /conversations/{id}", Access: middlewares.AccessUser, Handler: h.Save})
	m.Handle(middlewares.Route{Pattern: "PATCH /conversations/{id}", Access: middlewares.AccessUser, Handler: h.Rename})
	m.Handle(middlewares.Route{Pattern: "DELETE /conversations/{id}", Access: middlewares.AccessUser, Handler: h.Delete})
}
