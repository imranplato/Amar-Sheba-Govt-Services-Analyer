package admin

import (
	"errors"
	"net/http"

	"amar_sheba/repo"
	"amar_sheba/util"
)

// GetUserByID handles GET /api/admin/users/{id} (admin).
//
//	200 AdminUser | 401 | 403 FORBIDDEN (not an admin) | 404 NOT_FOUND
func (h *Handler) GetUserByID(w http.ResponseWriter, r *http.Request) {
	id := r.PathValue("id")
	if !util.IsUUID(id) {
		util.SendError(w, http.StatusNotFound, util.CodeNotFound, "User not found")
		return
	}
	u, err := h.users.GetByID(r.Context(), id)
	if errors.Is(err, repo.ErrNotFound) {
		util.SendError(w, http.StatusNotFound, util.CodeNotFound, "User not found")
		return
	}
	if err != nil {
		util.SendServerError(w, "admin: get user", err)
		return
	}
	util.SendData(w, http.StatusOK, toAdminUser(u))
}
