package admin_test

import (
	"net/http"
	"strings"
	"testing"

	"amar_sheba/internal/testkit"
)

func TestAdminGetUser(t *testing.T) {
	fdb, b := testkit.NewApp(t)
	other := testkit.NewBrowser(t, b.H)
	target := testkit.Register(t, other, "rahim@example.com").JSON(t)
	testkit.MakeAdmin(t, fdb, b)

	res := b.Get("/admin/users/" + target["id"].(string))
	if res.Code != http.StatusOK {
		t.Fatalf("status %d, body %s", res.Code, res.Raw)
	}
	u := res.JSON(t)
	if u["email"] != "rahim@example.com" || u["status"] != "active" {
		t.Errorf("user = %v", u)
	}
	if _, leaked := u["passwordHash"]; leaked || strings.Contains(res.Raw, "argon2") {
		t.Error("password hash in admin response")
	}

	for _, id := range []string{"00000000-0000-4000-8000-000000000999", "not-a-uuid", "1%27%20OR%201=1"} {
		if res := b.Get("/admin/users/" + id); res.Code != http.StatusNotFound {
			t.Errorf("id %q: status %d", id, res.Code)
		}
	}
}
