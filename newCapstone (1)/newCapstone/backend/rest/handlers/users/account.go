package users

import (
	"errors"
	"net/http"

	"amar_sheba/repo"
	"amar_sheba/rest/middlewares"
	"amar_sheba/util"
)

// DeleteAccount handles DELETE /api/auth/account (user).
//
//	204 (the session row is gone, so the token stops working) | 401 | 403 (the caller is an admin)
//
// The user's sessions, conversations and messages go with the row (ON
// DELETE CASCADE). Admin accounts cannot delete themselves here. Asking for
// the password again is planned for after the showcase.
func (h *Handler) DeleteAccount(w http.ResponseWriter, r *http.Request) {
	current := middlewares.CurrentUser(r)
	if current.Role == repo.RoleAdmin {
		util.SendError(w, http.StatusForbidden, util.CodeForbidden, "Admin accounts cannot be deleted here")
		return
	}
	if err := h.users.Delete(r.Context(), current.ID); err != nil && !errors.Is(err, repo.ErrNotFound) {
		util.SendServerError(w, "delete account", err)
		return
	}
	util.SendNoContent(w)
}
