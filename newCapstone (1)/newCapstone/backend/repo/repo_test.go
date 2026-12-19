package repo

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"os"
	"strings"
	"testing"
	"time"

	"github.com/jmoiron/sqlx"

	"amar_sheba/infra/db"
	"amar_sheba/migrations"
)

// openTestDB connects to TEST_DATABASE_URL, which must be a THROWAWAY
// database: the tests delete every user. It is never read from .env.
func openTestDB(t *testing.T) *sqlx.DB {
	t.Helper()
	url := os.Getenv("TEST_DATABASE_URL")
	if url == "" {
		t.Skip("TEST_DATABASE_URL not set (it must be a throwaway database)")
	}
	ctx := context.Background()
	conn, err := db.Connect(ctx, url)
	if err != nil {
		t.Fatalf("connect: %v", err)
	}
	if _, err := db.MigrateUp(ctx, conn, migrations.FS); err != nil {
		t.Fatalf("migrate: %v", err)
	}
	if _, err := conn.ExecContext(ctx, `DELETE FROM users`); err != nil {
		t.Fatal(err)
	}
	return conn
}

func TestRateLimitRepo(t *testing.T) {
	conn := openTestDB(t)
	ctx := context.Background()
	rl := NewRateLimitRepo(conn)
	key := "test:" + time.Now().Format(time.RFC3339Nano)
	t.Cleanup(func() { _ = rl.Reset(ctx, key) })

	if n, _, err := rl.Count(ctx, key, time.Hour); err != nil || n != 0 {
		t.Fatalf("Count before = %d, %v", n, err)
	}
	for want := 1; want <= 3; want++ {
		n, reset, err := rl.Hit(ctx, key, time.Hour)
		if err != nil || n != want || reset <= 0 || reset > time.Hour {
			t.Fatalf("Hit %d = %d, %v, %v", want, n, reset, err)
		}
	}
	if n, _, err := rl.Count(ctx, key, time.Hour); err != nil || n != 3 {
		t.Fatalf("Count after = %d, %v", n, err)
	}
	if err := rl.Reset(ctx, key); err != nil {
		t.Fatal(err)
	}
	if n, _, _ := rl.Count(ctx, key, time.Hour); n != 0 {
		t.Errorf("Count after Reset = %d", n)
	}
	if _, err := rl.DeleteExpired(ctx); err != nil {
		t.Errorf("DeleteExpired: %v", err)
	}
}

func TestUserAndSessionRepos(t *testing.T) {
	conn := openTestDB(t)
	ctx := context.Background()
	users, sessions := NewUserRepo(conn), NewSessionRepo(conn)

	u, err := users.Create(ctx, NewUser{Name: "Rahim", Email: "rahim@example.com", PasswordHash: "x", Lang: "bn", Role: RoleUser})
	if err != nil {
		t.Fatalf("create: %v", err)
	}
	if u.ID == "" || u.Role != RoleUser || u.Status != StatusActive {
		t.Errorf("user = %+v", u)
	}
	if _, err := users.Create(ctx, NewUser{Name: "R", Email: "RAHIM@example.com", PasswordHash: "x", Lang: "bn", Role: RoleUser}); !errors.Is(err, ErrEmailTaken) {
		t.Errorf("duplicate email err = %v", err)
	}
	if got, err := users.GetByEmail(ctx, "Rahim@Example.com"); err != nil || got.ID != u.ID {
		t.Errorf("GetByEmail = %v, %v", got, err)
	}
	en := "en"
	if got, err := users.UpdateProfile(ctx, u.ID, ProfileUpdate{Lang: &en}); err != nil || got.Lang != "en" || got.Name != "Rahim" {
		t.Errorf("UpdateProfile = %+v, %v", got, err)
	}

	hash := make([]byte, 32)
	hash[0] = 7
	if err := sessions.Create(ctx, NewSession{UserID: u.ID, TokenHash: hash, MaxAge: time.Hour, IP: "127.0.0.1", UserAgent: "test"}); err != nil {
		t.Fatalf("session create: %v", err)
	}
	s, su, err := sessions.FindActive(ctx, hash, 30*time.Minute)
	if err != nil || su.ID != u.ID || s.ID == "" {
		t.Fatalf("FindActive = %+v %+v %v", s, su, err)
	}
	if err := sessions.Touch(ctx, s.ID); err != nil {
		t.Fatal(err)
	}
	// An idle timeout of 0 seconds means "already idle".
	if _, _, err := sessions.FindActive(ctx, hash, 0); !errors.Is(err, ErrNotFound) {
		t.Errorf("idle session found: %v", err)
	}

	if err := users.Delete(ctx, u.ID); err != nil {
		t.Fatal(err)
	}
	if _, _, err := sessions.FindActive(ctx, hash, time.Hour); !errors.Is(err, ErrNotFound) {
		t.Errorf("session survived user deletion: %v", err)
	}
	if err := users.Delete(ctx, u.ID); !errors.Is(err, ErrNotFound) {
		t.Errorf("second delete err = %v", err)
	}
}

// TestConversationRepoOwnership runs the two-user check against real SQL:
// every query must filter by user id, so B never sees or changes A's rows.
func TestConversationRepoOwnership(t *testing.T) {
	conn := openTestDB(t)
	ctx := context.Background()
	users, convs := NewUserRepo(conn), NewConversationRepo(conn)
	a, err := users.Create(ctx, NewUser{Name: "A", Email: "a@example.com", PasswordHash: "x", Lang: "bn", Role: RoleUser})
	if err != nil {
		t.Fatal(err)
	}
	b, err := users.Create(ctx, NewUser{Name: "B", Email: "b@example.com", PasswordHash: "x", Lang: "bn", Role: RoleUser})
	if err != nil {
		t.Fatal(err)
	}
	lim := ConversationLimits{MaxConversations: 2, MaxMessageBytes: 200}
	msgs := []json.RawMessage{json.RawMessage(`{"from":"user","text":"NID fee?"}`), json.RawMessage(`{"from":"bot","text":"Tk 230","sources":[]}`)}
	past := time.Now().Add(-time.Hour).UTC().Truncate(time.Millisecond)

	saved, err := convs.Save(ctx, a.ID, SaveConversation{ClientID: "c_x", Title: "A", Memo: json.RawMessage(`{"k":1}`), CreatedAt: &past, Messages: msgs}, lim)
	if err != nil {
		t.Fatalf("A save: %v", err)
	}
	if !saved.CreatedAt.Equal(past) || len(saved.Messages) != 2 || string(saved.Memo) != `{"k": 1}` {
		t.Errorf("A save = %+v", saved)
	}

	// B: not found everywhere.
	if _, err := convs.Get(ctx, b.ID, "c_x"); !errors.Is(err, ErrNotFound) {
		t.Errorf("B Get = %v", err)
	}
	if _, err := convs.Rename(ctx, b.ID, "c_x", "hacked"); !errors.Is(err, ErrNotFound) {
		t.Errorf("B Rename = %v", err)
	}
	if err := convs.Delete(ctx, b.ID, "c_x"); !errors.Is(err, ErrNotFound) {
		t.Errorf("B Delete = %v", err)
	}
	if l, err := convs.List(ctx, b.ID); err != nil || len(l) != 0 {
		t.Errorf("B List = %v, %v", l, err)
	}
	// B saving the same client id makes B's own row; A's stays.
	if _, err := convs.Save(ctx, b.ID, SaveConversation{ClientID: "c_x", Title: "B", Memo: json.RawMessage(`{}`), Messages: msgs[:1]}, lim); err != nil {
		t.Fatalf("B save: %v", err)
	}
	got, err := convs.Get(ctx, a.ID, "c_x")
	if err != nil || got.Title != "A" || len(got.Messages) != 2 || string(got.Messages[1]) != `{"from": "bot", "text": "Tk 230", "sources": []}` {
		t.Fatalf("A after B's save = %+v, %v", got, err)
	}

	// Upsert keeps createdAt, moves updatedAt, replaces messages.
	again, err := convs.Save(ctx, a.ID, SaveConversation{ClientID: "c_x", Title: "A2", Memo: json.RawMessage(`{}`), Messages: msgs[:1]}, lim)
	if err != nil || !again.CreatedAt.Equal(past) || again.Title != "A2" || len(again.Messages) != 1 || !again.UpdatedAt.After(saved.UpdatedAt) {
		t.Fatalf("A re-save = %+v, %v", again, err)
	}
	renamed, err := convs.Rename(ctx, a.ID, "c_x", "A3")
	if err != nil || renamed.Title != "A3" || !renamed.UpdatedAt.Equal(again.UpdatedAt) {
		t.Errorf("rename = %+v, %v", renamed, err)
	}

	// Limits: count and bytes, per user.
	if _, err := convs.Save(ctx, a.ID, SaveConversation{ClientID: "c_y", Title: "Y", Memo: json.RawMessage(`{}`), Messages: msgs[:1]}, lim); err != nil {
		t.Fatal(err)
	}
	if _, err := convs.Save(ctx, a.ID, SaveConversation{ClientID: "c_z", Title: "Z", Memo: json.RawMessage(`{}`), Messages: msgs[:1]}, lim); !errors.Is(err, ErrLimitReached) {
		t.Errorf("third conversation = %v, want ErrLimitReached", err)
	}
	bigMsg := []json.RawMessage{json.RawMessage(`{"from":"user","text":"` + strings.Repeat("a", 150) + `"}`)}
	if _, err := convs.Save(ctx, a.ID, SaveConversation{ClientID: "c_y", Title: "Y", Memo: json.RawMessage(`{}`), Messages: bigMsg}, lim); !errors.Is(err, ErrQuotaExceeded) {
		t.Errorf("over quota = %v, want ErrQuotaExceeded", err)
	}

	// A's delete removes only A's row; B's c_x survives.
	if err := convs.Delete(ctx, a.ID, "c_x"); err != nil {
		t.Fatal(err)
	}
	if bc, err := convs.Get(ctx, b.ID, "c_x"); err != nil || bc.Title != "B" {
		t.Errorf("B's c_x after A's delete = %+v, %v", bc, err)
	}
	if l, _ := convs.List(ctx, a.ID); len(l) != 1 || l[0].ClientID != "c_y" {
		t.Errorf("A list = %+v", l)
	}
}

func TestAnnouncementRepo(t *testing.T) {
	conn := openTestDB(t)
	ctx := context.Background()
	if _, err := conn.ExecContext(ctx, `DELETE FROM announcements; DELETE FROM audit_logs`); err != nil {
		t.Fatal(err)
	}
	admin, err := NewUserRepo(conn).Create(ctx, NewUser{Name: "Admin", Email: "admin@example.com", PasswordHash: "x", Lang: "en", Role: RoleAdmin})
	if err != nil {
		t.Fatal(err)
	}
	ann := NewAnnouncementRepo(conn)
	by := Actor{UserID: admin.ID, Email: admin.Email, IP: "192.0.2.7"}
	in := func(title, status string, services ...string) AnnouncementInput {
		return AnnouncementInput{TitleBn: "শিরোনাম", TitleEn: title, SummaryBn: "সারাংশ", SummaryEn: "Summary 100%",
			IssuerBn: "দপ্তর", IssuerEn: "Office", Services: services, Type: "notice", Date: "2026-11-10", Status: status}
	}
	pdf := func(name string) *NewFile {
		return &NewFile{Kind: KindPDF, DisplayName: name, StorageName: name + "-storage", MimeType: "application/pdf", SizeBytes: 10}
	}

	pub, err := ann.Create(ctx, in("Passport fee", AnnouncementPublished, "passport", "nid"), pdf("a.pdf"), nil, by)
	if err != nil {
		t.Fatalf("create: %v", err)
	}
	if pub.PDF == nil || pub.PDF.DisplayName != "a.pdf" || len(pub.Services) != 2 || pub.Date != "2026-11-10" || pub.UpdatedBy == nil || *pub.UpdatedBy != admin.ID {
		t.Errorf("created = %+v", pub)
	}
	draft, err := ann.Create(ctx, in("Secret draft", AnnouncementDraft, "nid"), nil, nil, by)
	if err != nil {
		t.Fatal(err)
	}

	// Public list: drafts never appear, whatever the filter.
	for _, f := range []AnnouncementFilter{{}, {Q: "secret"}, {Service: "nid"}, {Status: AnnouncementDraft}} {
		f.PublishedOnly, f.Limit = true, 10
		items, total, err := ann.List(ctx, f)
		if err != nil {
			t.Fatal(err)
		}
		for _, a := range items {
			if a.Status != AnnouncementPublished {
				t.Errorf("public list %+v returned a draft", f)
			}
		}
		if total > 1 {
			t.Errorf("public list %+v total = %d", f, total)
		}
	}
	if _, total, _ := ann.List(ctx, AnnouncementFilter{Limit: 10}); total != 2 {
		t.Errorf("admin list total = %d", total)
	}
	if _, total, _ := ann.List(ctx, AnnouncementFilter{Status: AnnouncementDraft, Limit: 10}); total != 1 {
		t.Errorf("admin draft list total = %d", total)
	}
	// Search is case-insensitive, in both languages, and % is literal.
	for q, want := range map[string]int{"PASSPORT": 1, "শিরোনাম": 1, "100%": 1, "%": 1, "_": 0, "nothing": 0} {
		if _, total, _ := ann.List(ctx, AnnouncementFilter{PublishedOnly: true, Q: q, Limit: 10}); total != want {
			t.Errorf("q=%q total = %d, want %d", q, total, want)
		}
	}

	// Partial update and PDF replacement.
	title := "Passport fees"
	up, removed, err := ann.Update(ctx, pub.ID, AnnouncementPatch{TitleEn: &title, NewPDF: pdf("b.pdf")}, by)
	if err != nil {
		t.Fatalf("update: %v", err)
	}
	if up.TitleEn != title || up.SummaryEn != "Summary 100%" || up.PDF.DisplayName != "b.pdf" || len(removed) != 1 || removed[0] != "a.pdf-storage" {
		t.Errorf("update = %+v, removed %v", up, removed)
	}
	if !up.UpdatedAt.After(pub.UpdatedAt) || !up.CreatedAt.Equal(pub.CreatedAt) {
		t.Errorf("timestamps: created %v→%v updated %v→%v", pub.CreatedAt, up.CreatedAt, pub.UpdatedAt, up.UpdatedAt)
	}
	up, removed, _ = ann.Update(ctx, pub.ID, AnnouncementPatch{RemovePDF: true}, by)
	if up.PDF != nil || len(removed) != 1 || removed[0] != "b.pdf-storage" {
		t.Errorf("removePdf = %+v, %v", up.PDF, removed)
	}
	if _, _, err := ann.Update(ctx, "00000000-0000-4000-8000-000000000999", AnnouncementPatch{}, by); !errors.Is(err, ErrNotFound) {
		t.Errorf("update missing = %v", err)
	}

	// A failed transaction leaves nothing behind (duplicate storage name).
	if _, err := ann.Create(ctx, in("Dup", AnnouncementDraft, "nid"), pdf("dup.pdf"), nil, by); err != nil {
		t.Fatal(err)
	}
	if _, err := ann.Create(ctx, in("Dup again", AnnouncementDraft, "nid"), pdf("dup.pdf"), nil, by); err == nil {
		t.Fatal("duplicate storage name accepted")
	}
	if _, total, _ := ann.List(ctx, AnnouncementFilter{Q: "Dup again", Limit: 10}); total != 0 {
		t.Error("failed create left a row")
	}

	if a, err := ann.SetStatus(ctx, draft.ID, AnnouncementPublished, by); err != nil || a.Status != AnnouncementPublished {
		t.Errorf("set status = %+v, %v", a, err)
	}
	names, err := ann.Delete(ctx, draft.ID, by)
	if err != nil || len(names) != 0 {
		t.Errorf("delete = %v, %v", names, err)
	}
	if _, err := ann.Get(ctx, draft.ID); !errors.Is(err, ErrNotFound) {
		t.Errorf("get after delete = %v", err)
	}

	// The audit log has one entry per committed change, with the actor.
	var rows []struct {
		Action  string `db:"action"`
		Email   string `db:"actor_email"`
		IP      string `db:"ip"`
		Details string `db:"details"`
	}
	if err := conn.SelectContext(ctx, &rows, `
		SELECT action, actor_email, host(ip_address) AS ip, details::text AS details
		FROM audit_logs ORDER BY id`); err != nil {
		t.Fatal(err)
	}
	var actions []string
	for _, r := range rows {
		actions = append(actions, r.Action)
		if r.Email != "admin@example.com" || r.IP != "192.0.2.7" {
			t.Errorf("audit row = %+v", r)
		}
	}
	want := "announcement.create,announcement.create,announcement.update,announcement.update,announcement.create,announcement.status,announcement.delete"
	if got := strings.Join(actions, ","); got != want {
		t.Errorf("audit actions =\n %s\nwant\n %s", got, want)
	}
	if !strings.Contains(rows[2].Details, `"pdf": "replaced"`) || !strings.Contains(rows[2].Details, `"title"`) {
		t.Errorf("update details = %s", rows[2].Details)
	}
}

func TestAttachmentLimitAndLookup(t *testing.T) {
	conn := openTestDB(t)
	ctx := context.Background()
	if _, err := conn.ExecContext(ctx, `DELETE FROM announcements; DELETE FROM audit_logs`); err != nil {
		t.Fatal(err)
	}
	admin, err := NewUserRepo(conn).Create(ctx, NewUser{Name: "Admin", Email: "admin@example.com", PasswordHash: "x", Lang: "en", Role: RoleAdmin})
	if err != nil {
		t.Fatal(err)
	}
	ann, atts := NewAnnouncementRepo(conn), NewAttachmentRepo(conn)
	by := Actor{UserID: admin.ID, Email: admin.Email}
	n := 0
	file := func(kind, mime string) NewFile {
		n++
		return NewFile{Kind: kind, DisplayName: fmt.Sprintf("f%d", n), StorageName: fmt.Sprintf("s%d", n), MimeType: mime, SizeBytes: 5}
	}
	img := func() NewFile { return file(KindImage, "image/png") }
	in := AnnouncementInput{TitleBn: "ক", TitleEn: "A", SummaryBn: "ক", SummaryEn: "s", IssuerBn: "ক", IssuerEn: "i",
		Services: []string{"nid"}, Type: "notice", Date: "2026-11-10", Status: AnnouncementDraft}

	if _, err := ann.Create(ctx, in, nil, []NewFile{img(), img(), img(), img(), img(), img()}, by); !errors.Is(err, ErrTooManyAttachments) {
		t.Fatalf("create with 6 = %v", err)
	}
	pdf := file(KindPDF, "application/pdf")
	a, err := ann.Create(ctx, in, &pdf, []NewFile{img(), img(), img(), file(KindExcel, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")}, by)
	if err != nil || len(a.Attachments) != 4 || a.PDF == nil {
		t.Fatalf("create = %+v, %v", a, err)
	}

	// 4 + 2 is refused and the whole update rolls back.
	newTitle := "Changed"
	if _, _, err := ann.Update(ctx, a.ID, AnnouncementPatch{TitleEn: &newTitle, AddAttachments: []NewFile{img(), img()}}, by); !errors.Is(err, ErrTooManyAttachments) {
		t.Fatalf("4 + 2 = %v", err)
	}
	if got, _ := ann.Get(ctx, a.ID); got.TitleEn != "A" || len(got.Attachments) != 4 {
		t.Errorf("after refused update = %+v", got)
	}
	// Removing one first makes room; removal returns its storage name.
	up, removed, err := ann.Update(ctx, a.ID, AnnouncementPatch{RemoveAttachmentIDs: []string{a.Attachments[0].ID}, AddAttachments: []NewFile{img(), img()}}, by)
	if err != nil || len(up.Attachments) != 5 || len(removed) != 1 || removed[0] != a.Attachments[0].StorageName {
		t.Fatalf("4 - 1 + 2 = %d attachments, removed %v, %v", len(up.Attachments), removed, err)
	}
	// removeAttachmentIds never touches the PDF or another announcement's files.
	other, _ := ann.Create(ctx, in, nil, []NewFile{img()}, by)
	up, removed, _ = ann.Update(ctx, a.ID, AnnouncementPatch{RemoveAttachmentIDs: []string{up.PDF.ID, other.Attachments[0].ID}}, by)
	if up.PDF == nil || len(removed) != 0 {
		t.Errorf("foreign removal: pdf %v removed %v", up.PDF, removed)
	}

	f, status, err := atts.Get(ctx, up.Attachments[0].ID)
	if err != nil || status != AnnouncementDraft || f.StorageName == "" {
		t.Errorf("attachment Get = %+v %q %v", f, status, err)
	}
	if _, _, err := atts.Get(ctx, up.PDF.ID); !errors.Is(err, ErrNotFound) {
		t.Errorf("PDF id through attachment Get = %v, want ErrNotFound", err)
	}
	names, err := ann.Delete(ctx, a.ID, by)
	if err != nil || len(names) != 6 {
		t.Errorf("delete returned %v, %v (want PDF + 5)", names, err)
	}
	if _, _, err := atts.Get(ctx, up.Attachments[0].ID); !errors.Is(err, ErrNotFound) {
		t.Errorf("attachment after delete = %v", err)
	}
}
