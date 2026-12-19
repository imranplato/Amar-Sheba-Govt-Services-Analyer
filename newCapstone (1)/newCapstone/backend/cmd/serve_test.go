package cmd

import (
	"bufio"
	"bytes"
	"context"
	"strings"
	"testing"

	"amar_sheba/repo"
	"amar_sheba/util"
)

// memUsers is the part of repo.UserRepo createadmin uses.
type memUsers struct {
	repo.UserRepo // other methods are not called
	created       []repo.NewUser
}

func (m *memUsers) Create(_ context.Context, u repo.NewUser) (*repo.User, error) {
	for _, c := range m.created {
		if c.Email == u.Email {
			return nil, repo.ErrEmailTaken
		}
	}
	m.created = append(m.created, u)
	return &repo.User{ID: "id-1", Email: u.Email, Role: u.Role}, nil
}

func runWith(t *testing.T, users *memUsers, lines string, secrets ...string) (string, error) {
	t.Helper()
	var out bytes.Buffer
	i := 0
	p := &prompter{
		in:  bufio.NewReader(strings.NewReader(lines)),
		out: &out,
		readSecret: func(prompt string) (string, error) {
			out.WriteString(prompt)
			s := secrets[i]
			i++
			return s, nil
		},
	}
	err := runCreateAdmin(context.Background(), users, p)
	return out.String(), err
}

func TestCreateAdmin(t *testing.T) {
	users := &memUsers{}
	out, err := runWith(t, users, "  Site   Admin \nADMIN@Example.com\n", "correct-horse-battery", "correct-horse-battery")
	if err != nil {
		t.Fatalf("err = %v\n%s", err, out)
	}
	if len(users.created) != 1 {
		t.Fatalf("created %d users", len(users.created))
	}
	u := users.created[0]
	if u.Role != repo.RoleAdmin || u.Name != "Site Admin" || u.Email != "admin@example.com" {
		t.Errorf("created %+v", u)
	}
	if !util.VerifyPassword("correct-horse-battery", u.PasswordHash) {
		t.Error("password not hashed correctly")
	}
	if strings.Contains(out, "correct-horse-battery") {
		t.Error("the password was echoed")
	}
}

func TestCreateAdminRejects(t *testing.T) {
	cases := map[string]struct {
		lines   string
		secrets []string
		wantErr string
	}{
		"short password":  {"Admin\na@example.com\n", []string{"short", "short"}, "too_short"},
		"common password": {"Admin\na@example.com\n", []string{"1234567890", "1234567890"}, "too_common"},
		"mismatch":        {"Admin\na@example.com\n", []string{"correct-horse-battery", "correct-horse-batterx"}, "do not match"},
		"bad email":       {"Admin\nnot-an-email\n", nil, "email"},
		"blank name":      {"   \n", nil, "name"},
	}
	for name, tc := range cases {
		t.Run(name, func(t *testing.T) {
			users := &memUsers{}
			_, err := runWith(t, users, tc.lines, tc.secrets...)
			if err == nil || !strings.Contains(err.Error(), tc.wantErr) {
				t.Fatalf("err = %v, want %q", err, tc.wantErr)
			}
			if len(users.created) != 0 {
				t.Error("an account was created anyway")
			}
		})
	}
}

func TestCreateAdminExistingEmail(t *testing.T) {
	users := &memUsers{created: []repo.NewUser{{Email: "a@example.com"}}}
	_, err := runWith(t, users, "Admin\na@example.com\n", "correct-horse-battery", "correct-horse-battery")
	if err == nil || !strings.Contains(err.Error(), "already exists") {
		t.Fatalf("err = %v", err)
	}
}
