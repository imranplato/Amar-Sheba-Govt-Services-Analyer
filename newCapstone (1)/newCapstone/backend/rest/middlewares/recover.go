package middlewares

import (
	"fmt"
	"log/slog"
	"net/http"
	"runtime/debug"

	"amar_sheba/util"
)

// Recover turns a panic in a handler into a logged 500 SERVER_ERROR, so
// one bad request never takes the server down or shows a stack trace to
// the client. http.ErrAbortHandler is passed on (it is how a handler
// deliberately aborts a response).
func Recover(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		defer func() {
			v := recover()
			if v == nil {
				return
			}
			if v == http.ErrAbortHandler {
				panic(v)
			}
			slog.Error("panic in handler",
				"method", r.Method, "path", r.URL.Path,
				"value", fmt.Sprint(v), "stack", string(debug.Stack()))
			util.SendError(w, http.StatusInternalServerError, util.CodeServerError, "Something went wrong")
		}()
		next.ServeHTTP(w, r)
	})
}
