package middlewares_test

import (
	"fmt"
	"net/http"
	"testing"

	"amar_sheba/internal/testkit"
	"amar_sheba/repo"
	"amar_sheba/rest/middlewares"
	"amar_sheba/util"
)

// TestRouteGuards calls EVERY protected route as a guest and as a normal
// user and checks the declared access is enforced: RequireUser and
// RequireAdmin routes give guests 401 UNAUTHENTICATED, RequireAdmin
// routes give normal users 403 FORBIDDEN, and RequireUser routes let a
// normal user through. Each route gets a fresh user, because some routes
// (delete account) end the session.
func TestRouteGuards(t *testing.T) {
	fdb, app := testkit.NewApp(t)
	checked := 0
	for i, rt := range testkit.TestServer(nil).Routes() {
		if rt.Access == middlewares.AccessPublic {
			continue
		}
		checked++
		method, path := testkit.ConcretePath(rt.Pattern)

		guest := testkit.NewBrowser(t, app.H)
		g := guest.Do(method, path, map[string]any{})
		if g.Code != http.StatusUnauthorized || g.ErrorCode(t) != util.CodeUnauthenticated {
			t.Errorf("%s as guest: %d %s, want 401 UNAUTHENTICATED", rt.Pattern, g.Code, g.Raw)
		}

		normal := testkit.NewBrowser(t, app.H)
		testkit.SignIn(t, fdb, normal, fmt.Sprintf("guard-%d@example.com", i), repo.RoleUser)
		u := normal.Do(method, path, map[string]any{})
		switch rt.Access {
		case middlewares.AccessAdmin:
			if u.Code != http.StatusForbidden || u.ErrorCode(t) != util.CodeForbidden {
				t.Errorf("%s as normal user: %d %s, want 403 FORBIDDEN", rt.Pattern, u.Code, u.Raw)
			}
		case middlewares.AccessUser:
			if u.Code == http.StatusUnauthorized || u.Code == http.StatusForbidden {
				t.Errorf("%s as normal user: %d %s, want access", rt.Pattern, u.Code, u.Raw)
			}
		}
	}
	if checked == 0 {
		t.Fatal("no protected routes found")
	}
}

// TestEveryRouteDeclaresAccess enumerates the routes and fails if one has
// no (or an invalid) access declaration, or appears twice
// (API_CONTRACT_SHOWCASE.md section 6).
func TestEveryRouteDeclaresAccess(t *testing.T) {
	s := testkit.TestServer(nil)
	seen := map[string]bool{}
	for _, rt := range s.Routes() {
		if rt.Access != middlewares.AccessPublic && rt.Access != middlewares.AccessUser && rt.Access != middlewares.AccessAdmin {
			t.Errorf("%s has no access declaration", rt.Pattern)
		}
		if rt.Handler == nil {
			t.Errorf("%s has no handler", rt.Pattern)
		}
		if seen[rt.Pattern] {
			t.Errorf("%s is registered twice", rt.Pattern)
		}
		seen[rt.Pattern] = true
	}
}

// TestAuthRouteAccess pins the access level of each account route.
func TestAuthRouteAccess(t *testing.T) {
	want := map[string]middlewares.Access{
		"GET /health":           middlewares.AccessPublic,
		"POST /auth/register":   middlewares.AccessPublic,
		"POST /auth/login":      middlewares.AccessPublic,
		"POST /auth/logout":     middlewares.AccessPublic,
		"GET /auth/session":     middlewares.AccessPublic,
		"GET /auth/me":          middlewares.AccessPublic,
		"PATCH /auth/profile":   middlewares.AccessUser,
		"DELETE /auth/account":  middlewares.AccessUser,
		"GET /admin/users/{id}": middlewares.AccessAdmin,
		"POST /ask":             middlewares.AccessPublic,

		"GET /conversations":         middlewares.AccessUser,
		"GET /conversations/{id}":    middlewares.AccessUser,
		"PUT /conversations/{id}":    middlewares.AccessUser,
		"PATCH /conversations/{id}":  middlewares.AccessUser,
		"DELETE /conversations/{id}": middlewares.AccessUser,

		"GET /announcements":                     middlewares.AccessPublic,
		"GET /announcements/{id}":                middlewares.AccessPublic,
		"GET /files/announcements/{file}":        middlewares.AccessPublic,
		"GET /admin/announcements":               middlewares.AccessAdmin,
		"POST /admin/announcements":              middlewares.AccessAdmin,
		"PUT /admin/announcements/{id}":          middlewares.AccessAdmin,
		"PATCH /admin/announcements/{id}/status": middlewares.AccessAdmin,
		"DELETE /admin/announcements/{id}":       middlewares.AccessAdmin,
	}
	got := map[string]middlewares.Access{}
	for _, rt := range testkit.TestServer(nil).Routes() {
		got[rt.Pattern] = rt.Access
	}
	for p, a := range want {
		if got[p] != a {
			t.Errorf("%s access = %d, want %d", p, got[p], a)
		}
	}
}

func TestGuardPanicsWithoutDeclaration(t *testing.T) {
	defer func() {
		if recover() == nil {
			t.Fatal("guard accepted a route with no access declaration")
		}
	}()
	middlewares.Guard(0, nil)
}
