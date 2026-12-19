package middlewares_test

import (
	"strings"
	"testing"

	"amar_sheba/internal/testkit"
)

func TestRateLimitKeysAreHashed(t *testing.T) {
	fdb, b := testkit.NewApp(t)
	b.Post("/auth/login", map[string]any{"email": "secret-person@example.com", "password": "wrong-password-1"})
	for _, k := range fdb.RateKeys() {
		if strings.Contains(k, "secret-person") || strings.Contains(k, "192.0.2") {
			t.Errorf("rate-limit key stores the raw value: %s", k)
		}
	}
	if len(fdb.RateKeys()) == 0 {
		t.Fatal("failed login was not counted")
	}
}
