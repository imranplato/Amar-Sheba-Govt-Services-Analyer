package middlewares_test

import (
	"bytes"
	"log/slog"
	"strings"
	"testing"

	"amar_sheba/internal/testkit"
	"amar_sheba/util"
)

// TestLogsNeverContainSecrets drives real requests through the full stack
// with the production logger and checks no password, token, cookie or
// query text reaches the log.
func TestLogsNeverContainSecrets(t *testing.T) {
	var buf bytes.Buffer
	old := slog.Default()
	slog.SetDefault(util.NewLogger(&buf))
	t.Cleanup(func() { slog.SetDefault(old) })

	_, b := testkit.NewApp(t)
	testkit.Register(t, b, "logcheck@example.com")
	b.Post("/auth/login", map[string]any{"email": "logcheck@example.com", "password": "wrong-password-xyz"})
	b.Get("/auth/session?question=amar+NID+fee+koto")
	b.Post("/auth/logout", nil)

	// Direct attempts to log secrets are redacted by key.
	slog.Info("oops", "password", testkit.GoodPassword, "session_token", "abc", "question", "NID fee koto")

	log := buf.String()
	secrets := []string{testkit.GoodPassword, "wrong-password-xyz", b.SessionToken(), "NID fee koto", "amar+NID"}
	for _, s := range secrets {
		if s != "" && strings.Contains(log, s) {
			t.Errorf("log contains %q:\n%s", s, log)
		}
	}
	if !strings.Contains(log, "msg=request") || !strings.Contains(log, "path=/auth/login") {
		t.Errorf("request lines missing:\n%s", log)
	}
	if !strings.Contains(log, "password="+util.Redacted) {
		t.Errorf("password attribute not redacted:\n%s", log)
	}
}

func TestRequestIDHeader(t *testing.T) {
	_, b := testkit.NewApp(t)
	a, c := b.Get("/health"), b.Get("/health")
	if a.Header.Get("X-Request-ID") == "" || a.Header.Get("X-Request-ID") == c.Header.Get("X-Request-ID") {
		t.Errorf("request ids %q %q", a.Header.Get("X-Request-ID"), c.Header.Get("X-Request-ID"))
	}
}
