package conversations

import (
	"net/http"

	"amar_sheba/rest/middlewares"
	"amar_sheba/util"
)

type renameRequest struct {
	Title string `json:"title"`
}

// Rename handles PATCH /api/conversations/{id} with { "title" }.
// updatedAt is not changed, so the chat keeps its place in the list.
//
//	200 Conversation | 404 | 422 VALIDATION (blank title)
func (h *Handler) Rename(w http.ResponseWriter, r *http.Request) {
	id := r.PathValue("id")
	var req renameRequest
	if !util.DecodeJSON(w, r, &req) {
		return
	}
	if !idPattern.MatchString(id) {
		notFound(w)
		return
	}
	title, code := cleanTitle(req.Title)
	if code != "" {
		util.SendValidationError(w, "Invalid title", util.Fields{"title": code})
		return
	}
	c, err := h.conversations.Rename(r.Context(), middlewares.CurrentUser(r).ID, id, title)
	h.reply(w, "rename conversation", c, err)
}
