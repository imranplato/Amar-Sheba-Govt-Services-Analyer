package middlewares

import (
	"net/http"

	"amar_sheba/util"
)

const (
	corsMethods = "GET, POST, PUT, PATCH, DELETE"
	corsHeaders = "Content-Type, Authorization"
	corsMaxAge  = "600"
)

// CORS allows exactly the origins in ALLOWED_ORIGINS. Never "*". No
// credentials mode: auth travels in the Authorization header, not cookies.
// In development the Vite proxy makes requests same-origin, so this matters
// only when the frontend is served from another origin.
//
//   - Allowed origin: the response names it in Access-Control-Allow-Origin.
//   - Other origins: no CORS headers, so the browser blocks the response.
//   - Preflight (OPTIONS + Access-Control-Request-Method): 204 for an
//     allowed origin, 403 otherwise. It never reaches the handlers.
func CORS(allowed []string) func(http.Handler) http.Handler {
	set := make(map[string]bool, len(allowed))
	for _, o := range allowed {
		set[o] = true
	}
	return func(next http.Handler) http.Handler {
		return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
			h := w.Header()
			h.Add("Vary", "Origin")
			origin := r.Header.Get("Origin")
			ok := origin != "" && set[origin]

			if r.Method == http.MethodOptions && r.Header.Get("Access-Control-Request-Method") != "" {
				h.Add("Vary", "Access-Control-Request-Method")
				h.Add("Vary", "Access-Control-Request-Headers")
				if !ok {
					util.SendError(w, http.StatusForbidden, util.CodeForbidden, "Origin not allowed")
					return
				}
				h.Set("Access-Control-Allow-Origin", origin)
				h.Set("Access-Control-Allow-Methods", corsMethods)
				h.Set("Access-Control-Allow-Headers", corsHeaders)
				h.Set("Access-Control-Max-Age", corsMaxAge)
				w.WriteHeader(http.StatusNoContent)
				return
			}

			if ok {
				h.Set("Access-Control-Allow-Origin", origin)
				h.Set("Access-Control-Expose-Headers", "Retry-After, X-Request-ID")
			}
			next.ServeHTTP(w, r)
		})
	}
}
