package middlewares

import (
	"net/http"

	"amar_sheba/util"
)

// DefaultBodyLimit applies to every route that does not set its own
// (upload routes will set a larger one).
const DefaultBodyLimit = util.MaxJSONBytes

// BodyLimit caps the request body. A declared Content-Length over the
// limit is refused at once with 413; a body that grows past it while being
// read fails in the handler's decoder, which also answers 413.
func BodyLimit(max int64, next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.ContentLength > max {
			util.SendError(w, http.StatusRequestEntityTooLarge, util.CodePayloadTooLarge, "Request body is too large")
			return
		}
		r.Body = http.MaxBytesReader(w, r.Body, max)
		next.ServeHTTP(w, r)
	})
}
