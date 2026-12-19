package conversations

import (
	"errors"
	"net/http"

	"amar_sheba/repo"
	"amar_sheba/rest/middlewares"
	"amar_sheba/util"
)

// Delete handles DELETE /api/conversations/{id}: 204 | 404. Its messages
// are deleted with it.
func (h *Handler) Delete(w http.ResponseWriter, r *http.Request) {
	id := r.PathValue("id")
	if !idPattern.MatchString(id) {
		notFound(w)
		return
	}
	err := h.conversations.Delete(r.Context(), middlewares.CurrentUser(r).ID, id)
	if errors.Is(err, repo.ErrNotFound) {
		notFound(w)
		return
	}
	if err != nil {
		util.SendServerError(w, "delete conversation", err)
		return
	}
	util.SendNoContent(w)
}
