package announcements

import (
	"net/http"

	"amar_sheba/util"
)

// Update handles PUT /api/admin/announcements/{id} (multipart): data has
// only the fields to change, plus optional removePdf and
// removeAttachmentIds; a pdf part replaces the current PDF (and wins over
// removePdf); attachments are added (at most 5 in total, counted after the
// removals).
//
//	200 Announcement | 404 | 413 | 415 | 422
//
// Old files are deleted only after the commit, so a failed update never
// loses a file.
func (h *Handler) Update(w http.ResponseWriter, r *http.Request) {
	id := r.PathValue("id")
	if !util.IsUUID(id) {
		notFound(w)
		return
	}
	f, ok := h.readForm(w, r)
	if !ok {
		return
	}
	patch, fields := parseData(f.data, false)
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
	patch.NewPDF, patch.AddAttachments = up.pdf, up.attachments
	a, removed, err := h.repo.Update(r.Context(), id, *patch, h.actor(r))
	if err != nil {
		h.removeFiles(up.names) // nothing references them
		h.sendSaveError(w, "update announcement", err)
		return
	}
	h.removeFiles(removed)
	util.SendData(w, http.StatusOK, h.toAdmin(a))
}
