package auth_test

import (
	"context"
	"net/http"
	"sort"
	"strings"
	"testing"

	"amar_sheba/internal/testkit"
	"amar_sheba/repo"
	"amar_sheba/rest/handlers/auth"
	"amar_sheba/util"
)

func TestRegisterReturnsUserAndLogsIn(t *testing.T) {
	_, b := testkit.NewApp(t)
	res := testkit.Register(t, b, "Rahim@Example.com")
	if res.Code != http.StatusCreated {
		t.Fatalf("status = %d, body %s", res.Code, res.Raw)
	}

	u := res.JSON(t)
	keys := make([]string, 0, len(u))
	for k := range u {
		keys = append(keys, k)
	}
	sort.Strings(keys)
	if got := strings.Join(keys, ","); got != "createdAt,email,id,lang,name,role,token" {
		t.Errorf("user keys = %s (no hash, no status allowed)", got)
	}
	if u["email"] != "rahim@example.com" || u["role"] != "user" || u["lang"] != "bn" {
		t.Errorf("user = %v", u)
	}

	cnf := testkit.TestConfig()
	claims, err := util.ParseJWT(u["token"].(string), []byte(cnf.JWTSecret), cnf.JWTIssuer)
	if err != nil || claims.Subject != u["id"] {
		t.Fatalf("token: claims %+v, err %v", claims, err)
	}
	if len(res.Cookies) != 0 {
		t.Error("the session must travel in the token, not a cookie")
	}
	if got := b.Get("/auth/session").JSON(t); got["email"] != "rahim@example.com" {
		t.Errorf("session after register = %v", got)
	}
}

func TestRegisterIgnoresRoleFromClient(t *testing.T) {
	_, b := testkit.NewApp(t)
	res := b.Post("/auth/register", map[string]any{
		"name": "Mallory", "email": "m@example.com", "password": testkit.GoodPassword, "role": "admin",
	})
	if res.Code != http.StatusCreated || res.JSON(t)["role"] != "user" {
		t.Fatalf("status %d, body %s", res.Code, res.Raw)
	}
}

func TestRegisterValidation(t *testing.T) {
	cases := []struct {
		name, field, code string
		body              map[string]any
	}{
		{"password 9 chars", "password", util.FieldTooShort, map[string]any{"name": "A", "email": "a@example.com", "password": "abcdefgh9"}},
		{"common password", "password", util.FieldTooCommon, map[string]any{"name": "A", "email": "a@example.com", "password": "Password123"}},
		{"repeated char", "password", util.FieldTooCommon, map[string]any{"name": "A", "email": "a@example.com", "password": "zzzzzzzzzzzz"}},
		{"bad email", "email", util.FieldInvalid, map[string]any{"name": "A", "email": "not-an-email", "password": testkit.GoodPassword}},
		{"display-name email", "email", util.FieldInvalid, map[string]any{"name": "A", "email": "A <a@example.com>", "password": testkit.GoodPassword}},
		{"blank name", "name", util.FieldRequired, map[string]any{"name": "   ", "email": "a@example.com", "password": testkit.GoodPassword}},
		{"bidi in name", "name", util.FieldInvalid, map[string]any{"name": "abc" + string(rune(0x202E)) + "def", "email": "a@example.com", "password": testkit.GoodPassword}},
		{"bad lang", "lang", util.FieldInvalid, map[string]any{"name": "A", "email": "a@example.com", "password": testkit.GoodPassword, "lang": "fr"}},
	}
	for _, tc := range cases {
		t.Run(tc.name, func(t *testing.T) {
			_, b := testkit.NewApp(t)
			res := b.Post("/auth/register", tc.body)
			if res.Code != http.StatusUnprocessableEntity || res.ErrorCode(t) != util.CodeValidation {
				t.Fatalf("status %d, body %s", res.Code, res.Raw)
			}
			if got := res.Field(t, tc.field); got != tc.code {
				t.Errorf("fields.%s = %q, want %q", tc.field, got, tc.code)
			}
			if b.Token != "" || strings.Contains(res.Raw, "token") {
				t.Error("a failed registration must not log in")
			}
		})
	}
}

func TestRegisterDuplicateEmail(t *testing.T) {
	_, b := testkit.NewApp(t)
	testkit.Register(t, b, "rahim@example.com")
	res := testkit.Register(t, testkit.NewBrowser(t, b.H), "RAHIM@example.com")
	if res.Code != http.StatusConflict || res.ErrorCode(t) != util.CodeEmailTaken {
		t.Fatalf("status %d, body %s", res.Code, res.Raw)
	}
}

func TestRegisterRejectsNonJSON(t *testing.T) {
	_, b := testkit.NewApp(t)
	req := b.Do("POST", "/auth/register", nil) // no body, no Content-Type
	if req.Code != http.StatusUnsupportedMediaType {
		t.Fatalf("status %d", req.Code)
	}
}

func TestLoginReturnsUser(t *testing.T) {
	fdb, b := testkit.NewApp(t)
	testkit.Register(t, b, "rahim@example.com")

	b2 := testkit.NewBrowser(t, b.H)
	res := b2.Post("/auth/login", map[string]any{"email": " RAHIM@example.com ", "password": testkit.GoodPassword})
	if res.Code != http.StatusOK {
		t.Fatalf("status %d, body %s", res.Code, res.Raw)
	}
	if res.JSON(t)["email"] != "rahim@example.com" {
		t.Errorf("body %s", res.Raw)
	}
	if tok, _ := res.JSON(t)["token"].(string); tok == "" || b2.Token != tok {
		t.Fatal("no token in the login reply")
	}
	u, _ := fdb.Repos().Users.GetByEmail(context.Background(), "rahim@example.com")
	if u.LastLoginAt == nil {
		t.Error("last_login_at not recorded")
	}
}

func TestLoginWrongPasswordAndUnknownEmailLookTheSame(t *testing.T) {
	_, b := testkit.NewApp(t)
	testkit.Register(t, b, "rahim@example.com")

	wrong := testkit.NewBrowser(t, b.H).Post("/auth/login", map[string]any{"email": "rahim@example.com", "password": "wrong-password-1"})
	unknown := testkit.NewBrowser(t, b.H).Post("/auth/login", map[string]any{"email": "nobody@example.com", "password": "wrong-password-1"})

	for name, res := range map[string]testkit.Response{"wrong password": wrong, "unknown email": unknown} {
		if res.Code != http.StatusUnauthorized || res.ErrorCode(t) != util.CodeInvalidCredentials {
			t.Errorf("%s: status %d, body %s", name, res.Code, res.Raw)
		}
		if strings.Contains(res.Raw, "token") {
			t.Errorf("%s: issued a token", name)
		}
	}
	if wrong.Raw != unknown.Raw {
		t.Errorf("bodies differ:\n%s\n%s", wrong.Raw, unknown.Raw)
	}
}

func TestLoginIssuesNewTokenAndRevokesOld(t *testing.T) {
	fdb, b := testkit.NewApp(t)
	testkit.Register(t, b, "rahim@example.com")
	before := b.SessionToken()

	b.Post("/auth/login", map[string]any{"email": "rahim@example.com", "password": testkit.GoodPassword})
	after := b.SessionToken()
	if after == "" || after == before {
		t.Fatal("login must issue a new session token")
	}
	u, _ := fdb.Repos().Users.GetByEmail(context.Background(), "rahim@example.com")
	if n := fdb.SessionCount(u.ID); n != 1 {
		t.Errorf("sessions = %d, want 1 (old one revoked)", n)
	}
}

func TestLoginThrottlesRepeatedFailures(t *testing.T) {
	_, b := testkit.NewApp(t)
	testkit.Register(t, b, "rahim@example.com")
	attacker := testkit.NewBrowser(t, b.H)
	for i := 0; i < 5; i++ {
		attacker.Post("/auth/login", map[string]any{"email": "rahim@example.com", "password": "wrong-password-1"})
	}
	res := attacker.Post("/auth/login", map[string]any{"email": "rahim@example.com", "password": testkit.GoodPassword})
	if res.Code != http.StatusTooManyRequests || res.ErrorCode(t) != util.CodeRateLimited {
		t.Fatalf("status %d, body %s", res.Code, res.Raw)
	}
	if res.Header.Get("Retry-After") == "" {
		t.Error("no Retry-After")
	}
}

func TestLoginSuspendedAccount(t *testing.T) {
	fdb, b := testkit.NewApp(t)
	testkit.Register(t, b, "rahim@example.com")
	fdb.SetStatus("rahim@example.com", repo.StatusSuspended)

	right := testkit.NewBrowser(t, b.H).Post("/auth/login", map[string]any{"email": "rahim@example.com", "password": testkit.GoodPassword})
	if right.Code != http.StatusForbidden || right.ErrorCode(t) != util.CodeAccountSuspended {
		t.Errorf("right password: status %d, body %s", right.Code, right.Raw)
	}
	wrong := testkit.NewBrowser(t, b.H).Post("/auth/login", map[string]any{"email": "rahim@example.com", "password": "wrong-password-1"})
	if wrong.ErrorCode(t) != util.CodeInvalidCredentials {
		t.Errorf("wrong password must not reveal suspension: %s", wrong.Raw)
	}
	// The existing session stops working too.
	if b.Get("/auth/session").Raw != "null\n" {
		t.Error("suspended user still signed in")
	}
}

func TestLoginRequiresFields(t *testing.T) {
	_, b := testkit.NewApp(t)
	res := b.Post("/auth/login", map[string]any{"email": "", "password": ""})
	if res.Code != http.StatusUnprocessableEntity || res.Field(t, "email") != util.FieldRequired {
		t.Fatalf("status %d, body %s", res.Code, res.Raw)
	}
}

func TestSessionForGuestIsNullAndSetsNoCookies(t *testing.T) {
	_, b := testkit.NewApp(t)
	res := b.Get("/auth/session")
	if res.Code != http.StatusOK || res.Raw != "null\n" {
		t.Fatalf("status %d, body %q", res.Code, res.Raw)
	}
	if len(res.Cookies) != 0 {
		t.Fatalf("cookies set: %v", res.Cookies)
	}
	if me := b.Get("/auth/me"); me.Raw != "null\n" {
		t.Errorf("/auth/me = %q", me.Raw)
	}
}

func TestLogoutRevokesSession(t *testing.T) {
	_, b := testkit.NewApp(t)
	testkit.Register(t, b, "rahim@example.com")
	stolen := b.Token

	res := b.Post("/auth/logout", nil)
	if res.Code != http.StatusNoContent {
		t.Fatalf("status %d", res.Code)
	}
	// The JWT is still validly signed and unexpired, but its session row is
	// gone, so it must no longer sign anyone in.
	if b.Get("/auth/session").Raw != "null\n" {
		t.Error("still signed in after logout")
	}

	// A copy of the old token must not work either.
	thief := testkit.NewBrowser(t, b.H)
	thief.Token = stolen
	if thief.Get("/auth/session").Raw != "null\n" {
		t.Error("old session token still works")
	}
	// Logging out again is fine.
	if res := b.Post("/auth/logout", nil); res.Code != http.StatusNoContent {
		t.Errorf("second logout: %d", res.Code)
	}
}

func TestRegisterIsRateLimitedPerIP(t *testing.T) {
	_, b := testkit.NewApp(t)
	for i := 0; i < auth.RegisterPerIP.Limit; i++ {
		b.Post("/auth/register", map[string]any{"name": "", "email": "x", "password": "x"}) // invalid, but counted
	}
	res := b.Post("/auth/register", map[string]any{"name": "A", "email": "ok@example.com", "password": testkit.GoodPassword})
	if res.Code != http.StatusTooManyRequests || res.Header.Get("Retry-After") == "" {
		t.Fatalf("status %d, Retry-After %q", res.Code, res.Header.Get("Retry-After"))
	}
}

func TestLoginThrottleWindowExpires(t *testing.T) {
	fdb, b := testkit.NewApp(t)
	testkit.Register(t, b, "rahim@example.com")
	for i := 0; i < auth.LoginPerAccount.Limit; i++ {
		b.Post("/auth/login", map[string]any{"email": "rahim@example.com", "password": "wrong-password-1"})
	}
	if res := b.Post("/auth/login", map[string]any{"email": "rahim@example.com", "password": testkit.GoodPassword}); res.Code != http.StatusTooManyRequests {
		t.Fatalf("not throttled: %d", res.Code)
	}
	fdb.Advance(auth.LoginPerAccount.Window)
	if res := b.Post("/auth/login", map[string]any{"email": "rahim@example.com", "password": testkit.GoodPassword}); res.Code != http.StatusOK {
		t.Fatalf("still throttled after the window: %d %s", res.Code, res.Raw)
	}
}
