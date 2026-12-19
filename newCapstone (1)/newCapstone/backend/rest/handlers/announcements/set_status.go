package announcements

import (
	"errors"
	"net/http"

	"amar_sheba/repo"
	"amar_sheba/util"
)

type statusRequest struct {
	Status string `json:"status"`
}

// SetStatus handles PATCH /api/admin/announcements/{id}/status with
// { "status": "draft" | "published" }: 200 | 404 | 422.
func (h *Handler) SetStatus(w http.ResponseWriter, r *http.Request) {
	id := r.PathValue("id")
	var req statusRequest
	if !util.DecodeJSON(w, r, &req) {
		return
	}
	if !util.IsUUID(id) {
		notFound(w)
		return
	}
	if req.Status != repo.AnnouncementDraft && req.Status != repo.AnnouncementPublished {
		util.SendValidationError(w, "Invalid status", util.Fields{"status": util.FieldInvalid})
		return
	}
	a, err := h.repo.SetStatus(r.Context(), id, req.Status, h.actor(r))
	if errors.Is(err, repo.ErrNotFound) {
		notFound(w)
		return
	}
	if err != nil {
		util.SendServerError(w, "set announcement status", err)
		return
	}
	util.SendData(w, http.StatusOK, h.toAdmin(a))
}
