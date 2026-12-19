package middlewares_test

import (
	"testing"

	"amar_sheba/internal/testkit"
)

func TestSecurityHeadersOnEveryResponse(t *testing.T) {
	_, b := testkit.NewApp(t)
	for _, res := range []testkit.Response{b.Get("/auth/session"), b.Get("/health"), b.Do("POST", "/auth/login", nil)} {
		for k, want := range map[string]string{
			"X-Content-Type-Options": "nosniff",
			"X-Frame-Options":        "DENY",
			"Cache-Control":          "no-store",
		} {
			if got := res.Header.Get(k); got != want {
				t.Errorf("%s = %q, want %q", k, got, want)
			}
		}
		if res.Header.Get("Content-Security-Policy") == "" || res.Header.Get("Referrer-Policy") == "" {
			t.Error("CSP or Referrer-Policy missing")
		}
	}
}
