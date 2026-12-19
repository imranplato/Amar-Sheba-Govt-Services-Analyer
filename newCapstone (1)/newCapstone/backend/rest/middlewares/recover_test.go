package middlewares_test

import (
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"

	"amar_sheba/rest/middlewares"
	"amar_sheba/util"
)

func TestRecoverTurnsPanicInto500(t *testing.T) {
	h := middlewares.Recover(http.HandlerFunc(func(http.ResponseWriter, *http.Request) {
		panic("boom: secret internal detail")
	}))
	rec := httptest.NewRecorder()
	h.ServeHTTP(rec, httptest.NewRequest("GET", "/x", nil))
	if rec.Code != http.StatusInternalServerError || strings.Contains(rec.Body.String(), "secret internal") {
		t.Fatalf("status %d, body %s", rec.Code, rec.Body.String())
	}
	if !strings.Contains(rec.Body.String(), util.CodeServerError) {
		t.Errorf("body %s", rec.Body.String())
	}
}
