// Package testkit is the shared test support for the HTTP tests: in-memory
// fakes of every repository (FakeDB), a client that keeps and sends the
// bearer token like the frontend (Browser), and helpers to start the
// full server and sign people in. It is imported only by _test.go files;
// it lives outside rest/ so the resource test packages can share it.
package testkit

import (
	"context"
	"encoding/json"
	"net/http"
	"strings"
	"testing"

	"amar_sheba/repo"
	"amar_sheba/rest"
	"amar_sheba/util"
)

const GoodPassword = "correct-horse-battery"

func NewApp(t *testing.T) (*FakeDB, *Browser) {
	t.Helper()
	fdb := NewFakeDB()
	cnf := TestConfig()
	cnf.UploadDir = t.TempDir()
	s := rest.NewServer(cnf, FakePinger{}, fdb.Repos())
	return fdb, NewBrowser(t, s.Handler())
}

func Register(t *testing.T, b *Browser, email string) Response {
	t.Helper()
	return b.Post("/auth/register", map[string]any{"name": "Rahim Uddin", "email": email, "password": GoodPassword})
}

// ConcretePath turns "GET /admin/users/{id}" into a request path.
func ConcretePath(pattern string) (method, path string) {
	method, path, _ = strings.Cut(pattern, " ")
	for strings.Contains(path, "{") {
		i, j := strings.Index(path, "{"), strings.Index(path, "}")
		path = path[:i] + "00000000-0000-4000-8000-000000000999" + path[j+1:]
	}
	return method, path
}

// SignIn creates an account directly in the fake database and logs b in.
func SignIn(t *testing.T, fdb *FakeDB, b *Browser, email, role string) map[string]any {
	t.Helper()
	hash, _ := util.HashPassword(GoodPassword)
	if _, err := (fakeUsers{fdb}).Create(context.Background(), repo.NewUser{
		Name: "Test", Email: email, PasswordHash: hash, Lang: "bn", Role: role,
	}); err != nil {
		t.Fatal(err)
	}
	res := b.Post("/auth/login", map[string]any{"email": email, "password": GoodPassword})
	if res.Code != http.StatusOK {
		t.Fatalf("login %s: %d %s", email, res.Code, res.Raw)
	}
	return res.JSON(t)
}

func MakeAdmin(t *testing.T, fdb *FakeDB, b *Browser) map[string]any {
	t.Helper()
	return SignIn(t, fdb, b, "admin@example.com", repo.RoleAdmin)
}

type FakePinger struct{ Err error }

func (f FakePinger) PingContext(context.Context) error { return f.Err }

func TestServer(dbErr error) *rest.Server {
	return rest.NewServer(TestConfig(), FakePinger{Err: dbErr}, NewFakeDB().Repos())
}

func WantStatus(t *testing.T, what string, res Response, code int, errCode string) {
	t.Helper()
	if res.Code != code || (errCode != "" && res.ErrorCode(t) != errCode) {
		t.Fatalf("%s: %d %s, want %d %s", what, res.Code, res.Raw, code, errCode)
	}
}

func MustJSON(v any) string {
	b, _ := json.Marshal(v)
	return string(b)
}
