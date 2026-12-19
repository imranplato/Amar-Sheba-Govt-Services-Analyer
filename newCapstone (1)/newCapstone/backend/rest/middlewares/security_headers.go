// Package middlewares wraps handlers with cross-cutting rules (security
// headers, CORS, sessions, access checks, rate limits, body limits,
// logging, recovery) and holds the route Manager every resource registers on.
package middlewares

import "net/http"

// SecurityHeaders sets the headers every response carries
// (API_CONTRACT_SHOWCASE.md section 6). Only the file endpoints override
// X-Frame-Options and frame-ancestors, for the inline preview:
// attachments.ServePDF, and attachments.ServeAttachment for images.
func SecurityHeaders(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		h := w.Header()
		h.Set("X-Content-Type-Options", "nosniff")
		h.Set("X-Frame-Options", "DENY")
		h.Set("Referrer-Policy", "no-referrer")
		h.Set("Content-Security-Policy", "default-src 'none'; frame-ancestors 'none'")
		// API answers are per-user and must never be cached.
		h.Set("Cache-Control", "no-store")
		next.ServeHTTP(w, r)
	})
}
