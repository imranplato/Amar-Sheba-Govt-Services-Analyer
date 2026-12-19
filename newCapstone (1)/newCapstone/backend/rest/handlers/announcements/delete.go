package announcements

import (
	"errors"
	"net/http"

	"amar_sheba/repo"
	"amar_sheba/util"
)

// Delete handles DELETE /api/admin/announcements/{id}: 204 | 404. The
// rows go in one transaction (with the audit entry), the files after it.
func (h *Handler) Delete(w http.ResponseWriter, r *http.Request) {
	id := r.PathValue("id")
	if !util.IsUUID(id) {
		notFound(w)
		return
	}
	removed, err := h.repo.Delete(r.Context(), id, h.actor(r))
	if errors.Is(err, repo.ErrNotFound) {
		notFound(w)
		return
	}
	if err != nil {
		util.SendServerError(w, "delete announcement", err)
		return
	}
	h.removeFiles(removed)
	util.SendNoContent(w)
}
