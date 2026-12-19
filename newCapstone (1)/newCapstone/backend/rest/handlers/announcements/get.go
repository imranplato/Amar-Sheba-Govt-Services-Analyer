package announcements

import (
	"errors"
	"net/http"

	"amar_sheba/repo"
	"amar_sheba/rest/middlewares"
	"amar_sheba/util"
)

// Get handles GET /api/announcements/{id} (public): 200 | 404. A draft is
// 404 exactly like a missing id, except for admins.
func (h *Handler) Get(w http.ResponseWriter, r *http.Request) {
	id := r.PathValue("id")
	if !util.IsUUID(id) {
		notFound(w)
		return
	}
	a, err := h.repo.Get(r.Context(), id)
	if errors.Is(err, repo.ErrNotFound) || (err == nil && a.Status != repo.AnnouncementPublished && !middlewares.IsAdmin(r)) {
		notFound(w)
		return
	}
	if err != nil {
		util.SendServerError(w, "get announcement", err)
		return
	}
	util.SendData(w, http.StatusOK, h.toPublic(a))
}
