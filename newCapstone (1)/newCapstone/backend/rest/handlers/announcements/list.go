package announcements

import (
	"net/http"

	"amar_sheba/util"
)

// List handles GET /api/announcements?service=&type=&q=&page=&pageSize=
// (public): published only, newest date first.
//
//	200 { items, total, page, pageSize, hasMore } | 422 (unknown service or type)
func (h *Handler) List(w http.ResponseWriter, r *http.Request) {
	f, page, fields := parseFilter(r, false)
	if fields.Any() {
		util.SendValidationError(w, "Invalid filter", fields)
		return
	}
	items, total, err := h.repo.List(r.Context(), f)
	if err != nil {
		util.SendServerError(w, "list announcements", err)
		return
	}
	out := make([]Announcement, len(items))
	for i := range items {
		out[i] = h.toPublic(&items[i])
	}
	util.SendData(w, http.StatusOK, util.NewList(out, total, page))
}
