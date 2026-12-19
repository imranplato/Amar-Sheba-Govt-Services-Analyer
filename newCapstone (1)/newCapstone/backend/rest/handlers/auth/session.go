package auth

import (
	"net/http"

	"amar_sheba/rest/middlewares"
	"amar_sheba/util"
)

// Session handles GET /api/auth/session and its alias GET /api/auth/me
// (public): 200 User, or 200 null for a guest. Never 401: the frontend
// calls it on every page load to check whether its stored token still works.
func (h *Handler) Session(w http.ResponseWriter, r *http.Request) {
	if u := middlewares.CurrentUser(r); u != nil {
		util.SendData(w, http.StatusOK, util.ToPublicUser(u))
		return
	}
	util.SendData(w, http.StatusOK, nil)
}

// Logout handles POST /api/auth/logout (public): always 204. The session
// row is deleted, so the token (or a copy of it) stops working at once,
// even though it has not expired yet.
func (h *Handler) Logout(w http.ResponseWriter, r *http.Request) {
	if id := middlewares.CurrentIdentity(r); id != nil {
		if err := h.sessions.DeleteByTokenHash(r.Context(), id.TokenHash); err != nil {
			util.SendServerError(w, "logout", err)
			return
		}
	}
	util.SendNoContent(w)
}
