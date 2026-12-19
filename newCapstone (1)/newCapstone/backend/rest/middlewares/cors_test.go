package middlewares_test

import (
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"

	"amar_sheba/internal/testkit"
)

func corsRequest(h http.Handler, method, origin string, preflight bool) *httptest.ResponseRecorder {
	req := httptest.NewRequest(method, "/auth/session", nil)
	if origin != "" {
		req.Header.Set("Origin", origin)
	}
	if preflight {
		req.Header.Set("Access-Control-Request-Method", "POST")
		req.Header.Set("Access-Control-Request-Headers", "content-type, authorization")
	}
	rec := httptest.NewRecorder()
	h.ServeHTTP(rec, req)
	return rec
}

func TestCORS(t *testing.T) {
	h := testkit.TestServer(nil).Handler()

	ok := corsRequest(h, "GET", "http://localhost:5173", false)
	if ok.Header().Get("Access-Control-Allow-Origin") != "http://localhost:5173" ||
		ok.Header().Get("Access-Control-Allow-Credentials") != "" {
		t.Errorf("allowed origin headers: %v", ok.Header())
	}
	if !strings.Contains(strings.Join(ok.Header().Values("Vary"), ","), "Origin") {
		t.Error("missing Vary: Origin")
	}

	evil := corsRequest(h, "GET", "https://evil.example", false)
	if v := evil.Header().Get("Access-Control-Allow-Origin"); v != "" {
		t.Errorf("disallowed origin got ACAO %q", v)
	}

	pre := corsRequest(h, "OPTIONS", "http://localhost:5173", true)
	if pre.Code != http.StatusNoContent ||
		!strings.Contains(pre.Header().Get("Access-Control-Allow-Headers"), "Authorization") ||
		!strings.Contains(pre.Header().Get("Access-Control-Allow-Methods"), "DELETE") {
		t.Errorf("preflight: %d %v", pre.Code, pre.Header())
	}
	if bad := corsRequest(h, "OPTIONS", "https://evil.example", true); bad.Code != http.StatusForbidden {
		t.Errorf("preflight from bad origin: %d", bad.Code)
	}
	// Never "*" with credentials.
	for _, rec := range []*httptest.ResponseRecorder{ok, evil, pre} {
		if rec.Header().Get("Access-Control-Allow-Origin") == "*" {
			t.Error("wildcard origin")
		}
	}
}
