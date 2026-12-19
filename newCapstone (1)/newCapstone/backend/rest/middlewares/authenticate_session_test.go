package middlewares_test

import (
	"context"
	"encoding/base64"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"

	"amar_sheba/internal/testkit"
	"amar_sheba/repo"
	"amar_sheba/util"

	"github.com/golang-jwt/jwt/v5"
)

func TestIdleTimeoutEndsSession(t *testing.T) {
	fdb, b := testkit.NewApp(t)
	testkit.Register(t, b, "rahim@example.com")
	fdb.Advance(29 * time.Minute)
	if b.Get("/auth/session").Raw == "null\n" {
		t.Fatal("session ended before the idle timeout")
	}
	fdb.Advance(31 * time.Minute) // 31 min since the last use
	if b.Get("/auth/session").Raw != "null\n" {
		t.Fatal("session survived the idle timeout")
	}
}

func TestBadBearerTokensAreGuests(t *testing.T) {
	fdb, b := testkit.NewApp(t)
	testkit.Register(t, b, "rahim@example.com")
	good := b.Token
	cnf := testkit.TestConfig()
	u, _ := fdb.Repos().Users.GetByEmail(context.Background(), "rahim@example.com")

	// Validly signed for the real user, but no session row behind it.
	noSession, _ := util.NewJWT([]byte(cnf.JWTSecret), cnf.JWTIssuer, u.ID, time.Hour)
	forged, _ := util.NewJWT([]byte("attacker-secret-0123456789abcdef0123"), cnf.JWTIssuer, u.ID, time.Hour)

	cases := map[string]string{
		"junk":            "Bearer not-a-token",
		"wrong secret":    "Bearer " + forged,
		"no session row":  "Bearer " + noSession,
		"basic scheme":    "Basic " + good,
		"missing scheme":  good,
		"empty bearer":    "Bearer ",
		"oversized token": "Bearer " + strings.Repeat("a", 4096),
	}
	for name, header := range cases {
		t.Run(name, func(t *testing.T) {
			req := httptest.NewRequest("GET", "/auth/session", nil)
			req.Header.Set("Authorization", header)
			rec := httptest.NewRecorder()
			b.H.ServeHTTP(rec, req)
			if rec.Code != http.StatusOK || rec.Body.String() != "null\n" {
				t.Fatalf("status %d, body %q", rec.Code, rec.Body.String())
			}
		})
	}

	// The real token works, and the scheme is case-insensitive.
	req := httptest.NewRequest("GET", "/auth/session", nil)
	req.Header.Set("Authorization", "bearer "+good)
	rec := httptest.NewRecorder()
	b.H.ServeHTTP(rec, req)
	if !strings.Contains(rec.Body.String(), "rahim@example.com") {
		t.Fatalf("valid token rejected: %q", rec.Body.String())
	}
}

func TestSessionCookieIsIgnored(t *testing.T) {
	_, b := testkit.NewApp(t)
	testkit.Register(t, b, "rahim@example.com")
	tok := b.Token
	b.Token = ""
	b.Cookies["session"] = &http.Cookie{Name: "session", Value: tok} // the old cookie name
	if res := b.Get("/auth/session"); res.Raw != "null\n" {
		t.Fatalf("a cookie must not sign anyone in any more: %q", res.Raw)
	}
}

// TestJWTRejectedOnProtectedRoute sends bad tokens to a RequireUser route
// and expects 401. Each forged token also gets a real session row (plant),
// so the JWT checks are the only thing standing between it and access; the
// "control" case proves a planted row alone is enough for a good token.
func TestJWTRejectedOnProtectedRoute(t *testing.T) {
	const protected = "/conversations"
	cnf := testkit.TestConfig()
	secret := []byte(cnf.JWTSecret)

	sign := func(t *testing.T, m jwt.SigningMethod, key any, c jwt.RegisteredClaims) string {
		t.Helper()
		s, err := jwt.NewWithClaims(m, c).SignedString(key)
		if err != nil {
			t.Fatal(err)
		}
		return s
	}
	claims := func(userID string) jwt.RegisteredClaims {
		now := time.Now()
		return jwt.RegisteredClaims{
			Subject: userID, Issuer: cnf.JWTIssuer, Audience: jwt.ClaimStrings{"amar-sheba-web"},
			IssuedAt: jwt.NewNumericDate(now), ExpiresAt: jwt.NewNumericDate(now.Add(time.Hour)),
		}
	}
	// setup returns the token to send; it may plant rows or change the app.
	cases := []struct {
		name  string
		want  int
		setup func(t *testing.T, fdb *testkit.FakeDB, b *testkit.Browser, userID, adminID string) string
	}{
		{"control: good token with planted row", http.StatusOK, func(t *testing.T, fdb *testkit.FakeDB, _ *testkit.Browser, uid, _ string) string {
			return plant(t, fdb, uid, sign(t, jwt.SigningMethodHS256, secret, claims(uid)))
		}},
		{"expired", http.StatusUnauthorized, func(t *testing.T, fdb *testkit.FakeDB, _ *testkit.Browser, uid, _ string) string {
			c := claims(uid)
			c.IssuedAt = jwt.NewNumericDate(time.Now().Add(-2 * time.Hour))
			c.ExpiresAt = jwt.NewNumericDate(time.Now().Add(-time.Hour))
			return plant(t, fdb, uid, sign(t, jwt.SigningMethodHS256, secret, c))
		}},
		{"tampered: subject swapped to admin", http.StatusUnauthorized, func(t *testing.T, fdb *testkit.FakeDB, b *testkit.Browser, _, aid string) string {
			parts := strings.Split(b.Token, ".")
			payload, err := base64.RawURLEncoding.DecodeString(parts[1])
			if err != nil {
				t.Fatal(err)
			}
			var m map[string]any
			if err := json.Unmarshal(payload, &m); err != nil {
				t.Fatal(err)
			}
			m["sub"] = aid
			changed, _ := json.Marshal(m)
			parts[1] = base64.RawURLEncoding.EncodeToString(changed)
			return plant(t, fdb, aid, strings.Join(parts, "."))
		}},
		{"wrong secret", http.StatusUnauthorized, func(t *testing.T, fdb *testkit.FakeDB, _ *testkit.Browser, uid, _ string) string {
			return plant(t, fdb, uid, sign(t, jwt.SigningMethodHS256, []byte("attacker-secret-0123456789abcdef0123"), claims(uid)))
		}},
		{"alg none", http.StatusUnauthorized, func(t *testing.T, fdb *testkit.FakeDB, _ *testkit.Browser, uid, _ string) string {
			return plant(t, fdb, uid, sign(t, jwt.SigningMethodNone, jwt.UnsafeAllowNoneSignatureType, claims(uid)))
		}},
		{"wrong issuer", http.StatusUnauthorized, func(t *testing.T, fdb *testkit.FakeDB, _ *testkit.Browser, uid, _ string) string {
			tok, err := util.NewJWT(secret, "evil-issuer", uid, time.Hour)
			if err != nil {
				t.Fatal(err)
			}
			return plant(t, fdb, uid, tok)
		}},
		{"logged out", http.StatusUnauthorized, func(t *testing.T, _ *testkit.FakeDB, b *testkit.Browser, _, _ string) string {
			tok := b.Token
			if res := b.Post("/auth/logout", nil); res.Code != http.StatusNoContent {
				t.Fatalf("logout: %d", res.Code)
			}
			return tok
		}},
		{"suspended user", http.StatusUnauthorized, func(t *testing.T, fdb *testkit.FakeDB, b *testkit.Browser, _, _ string) string {
			fdb.SetStatus("rahim@example.com", repo.StatusSuspended)
			return b.Token
		}},
		{"idle past the timeout", http.StatusUnauthorized, func(t *testing.T, fdb *testkit.FakeDB, b *testkit.Browser, _, _ string) string {
			fdb.Advance(cnf.SessionIdleTimeout + time.Minute)
			return b.Token
		}},
	}
	for _, tc := range cases {
		t.Run(tc.name, func(t *testing.T) {
			fdb, b := testkit.NewApp(t)
			testkit.MakeAdmin(t, fdb, testkit.NewBrowser(t, b.H))
			testkit.Register(t, b, "rahim@example.com")
			u, _ := fdb.Repos().Users.GetByEmail(context.Background(), "rahim@example.com")
			admin, _ := fdb.Repos().Users.GetByEmail(context.Background(), "admin@example.com")

			attacker := testkit.NewBrowser(t, b.H)
			attacker.Token = tc.setup(t, fdb, b, u.ID, admin.ID)
			res := attacker.Get(protected)
			if res.Code != tc.want {
				t.Fatalf("GET %s: %d %s, want %d", protected, res.Code, res.Raw, tc.want)
			}
			if tc.want == http.StatusUnauthorized && res.ErrorCode(t) != util.CodeUnauthenticated {
				t.Fatalf("error code %q, want %s", res.ErrorCode(t), util.CodeUnauthenticated)
			}
		})
	}
}

// TestSuspendedUserSessionIsDeleted checks the first request with a
// suspended user's token removes the session row, so reactivating the
// account does not bring the old token back to life.
func TestSuspendedUserSessionIsDeleted(t *testing.T) {
	fdb, b := testkit.NewApp(t)
	testkit.Register(t, b, "rahim@example.com")
	u, _ := fdb.Repos().Users.GetByEmail(context.Background(), "rahim@example.com")
	fdb.SetStatus("rahim@example.com", repo.StatusSuspended)
	b.Get("/conversations")
	if n := fdb.SessionCount(u.ID); n != 0 {
		t.Fatalf("%d session rows left for a suspended user", n)
	}
	fdb.SetStatus("rahim@example.com", repo.StatusActive)
	if res := b.Get("/conversations"); res.Code != http.StatusUnauthorized {
		t.Fatalf("old token came back after reactivation: %d", res.Code)
	}
}

// plant stores a live session row for token, as login would.
func plant(t *testing.T, fdb *testkit.FakeDB, userID, token string) string {
	t.Helper()
	err := fdb.Repos().Sessions.Create(context.Background(), repo.NewSession{
		UserID: userID, TokenHash: util.HashToken(token), MaxAge: 24 * time.Hour,
	})
	if err != nil {
		t.Fatal(err)
	}
	return token
}
