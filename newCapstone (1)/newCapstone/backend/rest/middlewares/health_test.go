package middlewares_test

import (
	"encoding/json"
	"errors"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"

	"amar_sheba/internal/testkit"
	"amar_sheba/rest"
)

// healthResponse is the body of GET /health (rest.Server.health).
type healthResponse struct {
	Status  string `json:"status"`
	Service string `json:"service"`
	DB      string `json:"db"`
}

func getHealth(t *testing.T, s *rest.Server) (*httptest.ResponseRecorder, healthResponse) {
	t.Helper()
	rec := httptest.NewRecorder()
	s.Handler().ServeHTTP(rec, httptest.NewRequest("GET", "/health", nil))
	var body healthResponse
	if err := json.NewDecoder(strings.NewReader(rec.Body.String())).Decode(&body); err != nil {
		t.Fatalf("decode: %v", err)
	}
	return rec, body
}

func TestHealthOK(t *testing.T) {
	rec, body := getHealth(t, testkit.TestServer(nil))
	if rec.Code != http.StatusOK {
		t.Fatalf("status = %d", rec.Code)
	}
	if ct := rec.Header().Get("Content-Type"); ct != "application/json; charset=utf-8" {
		t.Errorf("Content-Type = %q", ct)
	}
	if body != (healthResponse{Status: "ok", Service: "AMAR_SHEBA", DB: "ok"}) {
		t.Errorf("body = %+v", body)
	}
}

func TestHealthDatabaseDown(t *testing.T) {
	rec, body := getHealth(t, testkit.TestServer(errors.New("dial tcp 127.0.0.1:5432: connection refused")))
	if rec.Code != http.StatusServiceUnavailable {
		t.Fatalf("status = %d, want 503", rec.Code)
	}
	if body.Status != "unavailable" || body.DB != "down" {
		t.Errorf("body = %+v", body)
	}
	if strings.Contains(rec.Body.String(), "5432") {
		t.Errorf("response leaks the database error: %s", rec.Body.String())
	}
}

func TestHealthRejectsOtherMethods(t *testing.T) {
	req := httptest.NewRequest("POST", "/health", nil)
	rec := httptest.NewRecorder()
	testkit.TestServer(nil).Handler().ServeHTTP(rec, req)
	if rec.Code != http.StatusMethodNotAllowed {
		t.Fatalf("status = %d, want 405", rec.Code)
	}
}
