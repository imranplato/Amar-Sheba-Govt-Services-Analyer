package announcements

import (
	"net/http"

	"amar_sheba/util"
)

// Create handles POST /api/admin/announcements (multipart: data, optional
// pdf, up to 5 attachments).
//
//	201 Announcement | 413 | 415 | 422
//
// Every file is checked before any is written. The files are written
// before the transaction and removed again if it fails. The audit entry is
// in the same transaction.
func (h *Handler) Create(w http.ResponseWriter, r *http.Request) {
	f, ok := h.readForm(w, r)
	if !ok {
		return
	}
	patch, fields := parseData(f.data, true)
	if fields.Any() {
		util.SendValidationError(w, "Invalid announcement", fields)
		return
	}
	up, ok := h.checkFiles(w, f)
	if !ok {
		return
	}
	if !h.storeFiles(w, up) {
		return
	}
	a, err := h.repo.Create(r.Context(), toInput(patch), up.pdf, up.attachments, h.actor(r))
	if err != nil {
		h.removeFiles(up.names)
		h.sendSaveError(w, "create announcement", err)
		return
	}
	util.SendData(w, http.StatusCreated, h.toAdmin(a))
}
