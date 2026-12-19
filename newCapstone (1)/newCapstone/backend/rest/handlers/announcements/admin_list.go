package announcements

import (
	"net/http"

	"amar_sheba/util"
)

// AdminList handles GET /api/admin/announcements?status=&service=&q=&page=&pageSize=:
// drafts included, newest updatedAt first.
func (h *Handler) AdminList(w http.ResponseWriter, r *http.Request) {
	f, page, fields := parseFilter(r, true)
	if fields.Any() {
		util.SendValidationError(w, "Invalid filter", fields)
		return
	}
	items, total, err := h.repo.List(r.Context(), f)
	if err != nil {
		util.SendServerError(w, "admin list announcements", err)
		return
	}
	out := make([]AdminAnnouncement, len(items))
	for i := range items {
		out[i] = h.toAdmin(&items[i])
	}
	util.SendData(w, http.StatusOK, util.NewList(out, total, page))
}
