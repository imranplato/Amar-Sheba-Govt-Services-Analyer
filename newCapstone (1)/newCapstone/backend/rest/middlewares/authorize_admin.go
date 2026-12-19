package middlewares

import (
	"net/http"

	"amar_sheba/repo"
	"amar_sheba/util"
)

// RequireAdmin (authorize_admin) answers 401 UNAUTHENTICATED for guests
// and 403 FORBIDDEN for signed-in users who are not admins. The role comes
// from the users row loaded by LoadSession, never from the request.
func RequireAdmin(next http.Handler) http.Handler {
	return RequireUser(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if CurrentUser(r).Role != repo.RoleAdmin {
			util.SendError(w, http.StatusForbidden, util.CodeForbidden, "Admins only")
			return
		}
		next.ServeHTTP(w, r)
	}))
}
