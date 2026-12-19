package conversations

import (
	"net/http"

	"amar_sheba/rest/middlewares"
)

// Get handles GET /api/conversations/{id}: 200 Conversation | 404.
func (h *Handler) Get(w http.ResponseWriter, r *http.Request) {
	id := r.PathValue("id")
	if !idPattern.MatchString(id) {
		notFound(w)
		return
	}
	c, err := h.conversations.Get(r.Context(), middlewares.CurrentUser(r).ID, id)
	h.reply(w, "get conversation", c, err)
}
