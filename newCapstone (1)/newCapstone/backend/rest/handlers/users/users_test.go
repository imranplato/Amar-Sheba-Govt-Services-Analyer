package users_test

import (
	"context"
	"net/http"
	"testing"

	"amar_sheba/internal/testkit"
	"amar_sheba/repo"
	"amar_sheba/util"
)

func TestUpdateProfile(t *testing.T) {
	_, b := testkit.NewApp(t)
	testkit.Register(t, b, "rahim@example.com")

	res := b.Patch("/auth/profile", map[string]any{"name": "  Rahim   U.  ", "lang": "en", "role": "admin", "email": "x@example.com"})
	if res.Code != http.StatusOK {
		t.Fatalf("status %d, body %s", res.Code, res.Raw)
	}
	u := res.JSON(t)
	if u["name"] != "Rahim U." || u["lang"] != "en" || u["role"] != "user" || u["email"] != "rahim@example.com" {
		t.Errorf("user = %v (role and email must not change)", u)
	}

	if res := b.Patch("/auth/profile", map[string]any{"lang": "fr"}); res.Code != http.StatusUnprocessableEntity || res.Field(t, "lang") != util.FieldInvalid {
		t.Errorf("bad lang: %d %s", res.Code, res.Raw)
	}
	if res := b.Patch("/auth/profile", map[string]any{}); res.Code != http.StatusOK || res.JSON(t)["lang"] != "en" {
		t.Errorf("empty patch: %d %s", res.Code, res.Raw)
	}
}

func TestUpdateProfileNeedsLogin(t *testing.T) {
	_, b := testkit.NewApp(t)
	res := b.Patch("/auth/profile", map[string]any{"name": "X"})
	if res.Code != http.StatusUnauthorized || res.ErrorCode(t) != util.CodeUnauthenticated {
		t.Fatalf("status %d, body %s", res.Code, res.Raw)
	}
}

func TestDeleteAccount(t *testing.T) {
	fdb, b := testkit.NewApp(t)
	testkit.Register(t, b, "rahim@example.com")

	res := b.Del("/auth/account")
	if res.Code != http.StatusNoContent {
		t.Fatalf("status %d, body %s", res.Code, res.Raw)
	}
	if _, err := fdb.Repos().Users.GetByEmail(context.Background(), "rahim@example.com"); err != repo.ErrNotFound {
		t.Error("user still exists")
	}
	if b.Get("/auth/session").Raw != "null\n" {
		t.Error("still signed in")
	}
	login := testkit.NewBrowser(t, b.H).Post("/auth/login", map[string]any{"email": "rahim@example.com", "password": testkit.GoodPassword})
	if login.ErrorCode(t) != util.CodeInvalidCredentials {
		t.Errorf("deleted account can log in: %s", login.Raw)
	}
}

func TestDeleteAccountNeedsToken(t *testing.T) {
	_, b := testkit.NewApp(t)
	if res := b.Del("/auth/account"); res.Code != http.StatusUnauthorized {
		t.Errorf("guest: %d", res.Code)
	}
	testkit.Register(t, b, "rahim@example.com")
	b.Token = "" // signed up, but the request carries no Authorization header
	if res := b.Del("/auth/account"); res.Code != http.StatusUnauthorized || res.ErrorCode(t) != util.CodeUnauthenticated {
		t.Errorf("no token: %d %s", res.Code, res.Raw)
	}
}

func TestAdminCannotDeleteOwnAccount(t *testing.T) {
	fdb, b := testkit.NewApp(t)
	hash, _ := util.HashPassword(testkit.GoodPassword)
	if _, err := fdb.Repos().Users.Create(context.Background(), repo.NewUser{Name: "Admin", Email: "admin@example.com", PasswordHash: hash, Lang: "bn", Role: repo.RoleAdmin}); err != nil {
		t.Fatal(err)
	}
	login := b.Post("/auth/login", map[string]any{"email": "admin@example.com", "password": testkit.GoodPassword})
	if login.JSON(t)["role"] != "admin" {
		t.Fatalf("login: %s", login.Raw)
	}
	if res := b.Del("/auth/account"); res.Code != http.StatusForbidden || res.ErrorCode(t) != util.CodeForbidden {
		t.Fatalf("status %d, body %s", res.Code, res.Raw)
	}
}
