package conversations_test

import (
	"fmt"
	"net/http"
	"strings"
	"testing"
	"time"

	"amar_sheba/internal/testkit"
	"amar_sheba/repo"
	"amar_sheba/util"
)

func chatBody(title string, texts ...string) map[string]any {
	msgs := []any{}
	for i, t := range texts {
		from := "user"
		if i%2 == 1 {
			from = "bot"
		}
		msgs = append(msgs, map[string]any{"from": from, "text": t, "sources": []any{}})
	}
	return map[string]any{"title": title, "memo": map[string]any{"step": 1}, "messages": msgs}
}

// TestConversationsAreIsolatedBetweenUsers is the Phase F check: user B
// cannot read, change or delete user A's chat. Every attempt is a 404
// (never 403, so B cannot even learn that the id exists), and A's chat is
// unchanged afterwards.
func TestConversationsAreIsolatedBetweenUsers(t *testing.T) {
	fdb, a := testkit.NewApp(t)
	b := testkit.NewBrowser(t, a.H)
	testkit.SignIn(t, fdb, a, "a@example.com", repo.RoleUser)
	testkit.SignIn(t, fdb, b, "b@example.com", repo.RoleUser)

	const path = "/conversations/c_secret1"
	testkit.WantStatus(t, "A saves", a.Put(path, chatBody("A's NID question", "NID fee koto?", "Tk 230")), http.StatusOK, "")
	original := a.Get(path).Raw

	// B cannot read it, alone or in the list.
	testkit.WantStatus(t, "B reads A's chat", b.Get(path), http.StatusNotFound, util.CodeNotFound)
	if got := b.Get("/conversations").List(t); len(got) != 0 {
		t.Fatalf("B's list = %v, want empty", got)
	}
	// B cannot rename or delete it.
	testkit.WantStatus(t, "B renames A's chat", b.Patch(path, map[string]any{"title": "hacked"}), http.StatusNotFound, util.CodeNotFound)
	testkit.WantStatus(t, "B deletes A's chat", b.Del(path), http.StatusNotFound, util.CodeNotFound)

	// B saving the same client id creates B's own chat; A's is untouched.
	res := b.Put(path, chatBody("B's chat", "passport?"))
	testkit.WantStatus(t, "B saves same id", res, http.StatusOK, "")
	if res.JSON(t)["title"] != "B's chat" {
		t.Errorf("B's chat = %s", res.Raw)
	}
	if got := a.Get(path).Raw; got != original {
		t.Fatalf("A's chat changed:\n got %s\nwant %s", got, original)
	}

	// B deleting "c_secret1" now deletes only B's copy.
	testkit.WantStatus(t, "B deletes own", b.Del(path), http.StatusNoContent, "")
	testkit.WantStatus(t, "B reads after delete", b.Get(path), http.StatusNotFound, util.CodeNotFound)
	if got := a.Get(path); got.Code != http.StatusOK || got.Raw != original {
		t.Fatalf("A's chat after B's delete: %d %s", got.Code, got.Raw)
	}
	if got := a.Get("/conversations").List(t); len(got) != 1 || got[0]["id"] != "c_secret1" {
		t.Fatalf("A's list = %v", got)
	}

	// And the reverse: A deleting removes A's, B still gets 404.
	testkit.WantStatus(t, "A deletes", a.Del(path), http.StatusNoContent, "")
	testkit.WantStatus(t, "A deletes again", a.Del(path), http.StatusNotFound, util.CodeNotFound)
}

func TestConversationSaveIsIdempotentUpsert(t *testing.T) {
	fdb, b := testkit.NewApp(t)
	testkit.SignIn(t, fdb, b, "a@example.com", repo.RoleUser)
	const path = "/conversations/c_m3x9k2p4q1"

	body := chatBody("NID card fee", "NID card fee koto", "Tk 230")
	body["createdAt"] = "2026-11-17T08:00:00Z"
	first := b.Put(path, body)
	testkit.WantStatus(t, "first save", first, http.StatusOK, "")
	c := first.JSON(t)
	if c["id"] != "c_m3x9k2p4q1" || c["title"] != "NID card fee" || c["createdAt"] != "2026-11-17T08:00:00Z" {
		t.Fatalf("first save = %s", first.Raw)
	}
	if _, leaked := c["userId"]; leaked {
		t.Errorf("response has internal fields: %s", first.Raw)
	}
	msgs := c["messages"].([]any)
	if len(msgs) != 2 || msgs[1].(map[string]any)["from"] != "bot" || msgs[1].(map[string]any)["text"] != "Tk 230" {
		t.Errorf("messages = %v", msgs)
	}
	if m, _ := c["memo"].(map[string]any); m["step"] != float64(1) {
		t.Errorf("memo = %v", c["memo"])
	}

	// The same request again changes nothing but updatedAt.
	fdb.Advance(time.Minute)
	again := b.Put(path, body)
	testkit.WantStatus(t, "same save again", again, http.StatusOK, "")
	if list := b.Get("/conversations").List(t); len(list) != 1 {
		t.Fatalf("after two identical saves, list has %d", len(list))
	}

	// A later save replaces title and messages, keeps the first createdAt.
	fdb.Advance(time.Minute)
	body2 := chatBody("NID fee", "NID card fee koto", "Tk 230", "online?")
	body2["createdAt"] = "2020-01-01T00:00:00Z"
	c2 := b.Put(path, body2).JSON(t)
	if c2["title"] != "NID fee" || len(c2["messages"].([]any)) != 3 || c2["createdAt"] != "2026-11-17T08:00:00Z" {
		t.Fatalf("second save = %v", c2)
	}
	if c2["updatedAt"] == c["updatedAt"] {
		t.Errorf("updatedAt not moved: %v", c2["updatedAt"])
	}

	// Rename keeps updatedAt.
	fdb.Advance(time.Minute)
	r := b.Patch(path, map[string]any{"title": "  NID   card  "})
	testkit.WantStatus(t, "rename", r, http.StatusOK, "")
	if rc := r.JSON(t); rc["title"] != "NID card" || rc["updatedAt"] != c2["updatedAt"] {
		t.Errorf("rename = %v", rc)
	}
	testkit.WantStatus(t, "blank rename", b.Patch(path, map[string]any{"title": "  "}), http.StatusUnprocessableEntity, util.CodeValidation)
	testkit.WantStatus(t, "rename unknown", b.Patch("/conversations/c_nope", map[string]any{"title": "x"}), http.StatusNotFound, util.CodeNotFound)
}

func TestConversationListNewestFirst(t *testing.T) {
	fdb, b := testkit.NewApp(t)
	testkit.SignIn(t, fdb, b, "a@example.com", repo.RoleUser)
	for _, id := range []string{"c_one", "c_two", "c_three"} {
		b.Put("/conversations/"+id, chatBody(id, "q"))
		fdb.Advance(time.Second)
	}
	b.Put("/conversations/c_one", chatBody("c_one", "q", "a")) // now newest
	var ids []string
	for _, c := range b.Get("/conversations").List(t) {
		ids = append(ids, c["id"].(string))
		if _, ok := c["messages"].([]any); !ok {
			t.Errorf("list item without messages: %v", c)
		}
	}
	if got := strings.Join(ids, ","); got != "c_one,c_three,c_two" {
		t.Errorf("order = %s", got)
	}
}

func TestConversationValidation(t *testing.T) {
	fdb, b := testkit.NewApp(t)
	testkit.SignIn(t, fdb, b, "a@example.com", repo.RoleUser)

	if got := b.Get("/conversations").Raw; strings.TrimSpace(got) != "[]" {
		t.Errorf("empty list = %q, want []", got)
	}

	// Blank title becomes "Untitled".
	res := b.Put("/conversations/c_blank", chatBody("   ", "hello"))
	testkit.WantStatus(t, "blank title", res, http.StatusOK, "")
	if res.JSON(t)["title"] != "Untitled" {
		t.Errorf("title = %v", res.JSON(t)["title"])
	}

	tooMany := make([]any, 201)
	for i := range tooMany {
		tooMany[i] = map[string]any{"from": "user", "text": "x"}
	}
	cases := []struct {
		name, id string
		body     map[string]any
		field    string
		code     string
	}{
		{"bad id", "c_bad.id", chatBody("t", "q"), "id", util.FieldInvalid},
		{"id without prefix", "abc", chatBody("t", "q"), "id", util.FieldInvalid},
		{"id too long", "c_" + strings.Repeat("a", 65), chatBody("t", "q"), "id", util.FieldInvalid},
		{"no messages", "c_ok", map[string]any{"title": "t", "messages": []any{}}, "messages", util.FieldRequired},
		{"only bot", "c_ok", map[string]any{"title": "t", "messages": []any{map[string]any{"from": "bot", "text": "hi"}}}, "messages", "no_user_message"},
		{"bad from", "c_ok", map[string]any{"title": "t", "messages": []any{map[string]any{"from": "admin", "text": "hi"}}}, "messages", util.FieldInvalid},
		{"message not object", "c_ok", map[string]any{"title": "t", "messages": []any{"hi"}}, "messages", util.FieldInvalid},
		{"201 messages", "c_ok", map[string]any{"title": "t", "messages": tooMany}, "messages", "too_many"},
		{"message too long", "c_ok", map[string]any{"title": "t", "messages": []any{map[string]any{"from": "user", "text": strings.Repeat("ক", 20001)}}}, "messages", util.FieldTooLong},
		{"memo not object", "c_ok", map[string]any{"title": "t", "memo": []any{}, "messages": []any{map[string]any{"from": "user"}}}, "memo", util.FieldInvalid},
		{"memo too big", "c_ok", map[string]any{"title": "t", "memo": map[string]any{"x": strings.Repeat("a", 16<<10)}, "messages": []any{map[string]any{"from": "user"}}}, "memo", util.FieldTooLong},
		{"title too long", "c_ok", chatBody(strings.Repeat("t", 201), "q"), "title", util.FieldTooLong},
		{"bad createdAt", "c_ok", map[string]any{"title": "t", "createdAt": "yesterday", "messages": []any{map[string]any{"from": "user"}}}, "createdAt", util.FieldInvalid},
	}
	for _, tc := range cases {
		res := b.Put("/conversations/"+tc.id, tc.body)
		if res.Code != http.StatusUnprocessableEntity || res.ErrorCode(t) != util.CodeValidation || res.Field(t, tc.field) != tc.code {
			t.Errorf("%s: %d %s, want 422 %s=%s", tc.name, res.Code, res.Raw, tc.field, tc.code)
		}
	}
	if n := len(b.Get("/conversations").List(t)); n != 1 {
		t.Errorf("invalid saves stored something: %d conversations", n)
	}

	// Malformed ids on the other routes are a plain 404.
	testkit.WantStatus(t, "GET bad id", b.Get("/conversations/c_bad.id"), http.StatusNotFound, util.CodeNotFound)
	testkit.WantStatus(t, "DELETE bad id", b.Del("/conversations/nope"), http.StatusNotFound, util.CodeNotFound)

	// Without the bearer token the caller is a guest.
	b.Token = ""
	testkit.WantStatus(t, "PUT without token", b.Put("/conversations/c_x", chatBody("t", "q")), http.StatusUnauthorized, util.CodeUnauthenticated)
}

func TestConversationCapIs200(t *testing.T) {
	fdb, b := testkit.NewApp(t)
	testkit.SignIn(t, fdb, b, "a@example.com", repo.RoleUser)
	for i := 1; i <= 200; i++ {
		if res := b.Put(fmt.Sprintf("/conversations/c_%d", i), chatBody("t", "q")); res.Code != http.StatusOK {
			t.Fatalf("save %d: %d %s", i, res.Code, res.Raw)
		}
	}
	testkit.WantStatus(t, "201st", b.Put("/conversations/c_201", chatBody("t", "q")), http.StatusUnprocessableEntity, util.CodeLimitReached)
	if n := len(b.Get("/conversations").List(t)); n != 200 {
		t.Fatalf("list has %d, want all 200 (nothing deleted silently)", n)
	}
	// Updating an existing one is still allowed at the cap.
	testkit.WantStatus(t, "update at cap", b.Put("/conversations/c_7", chatBody("t", "q", "a")), http.StatusOK, "")
	// Deleting one makes room.
	testkit.WantStatus(t, "delete", b.Del("/conversations/c_7"), http.StatusNoContent, "")
	testkit.WantStatus(t, "201st after delete", b.Put("/conversations/c_201", chatBody("t", "q")), http.StatusOK, "")

	// The cap is per user: another user can still save.
	other := testkit.NewBrowser(t, b.H)
	testkit.SignIn(t, fdb, other, "b@example.com", repo.RoleUser)
	testkit.WantStatus(t, "other user", other.Put("/conversations/c_1", chatBody("t", "q")), http.StatusOK, "")
}

func TestConversationQuotaIs5MBPerUser(t *testing.T) {
	fdb, b := testkit.NewApp(t)
	testkit.SignIn(t, fdb, b, "a@example.com", repo.RoleUser)
	big := func() map[string]any { // about 900 KB of messages
		msgs := make([]any, 45)
		for i := range msgs {
			msgs[i] = map[string]any{"from": "user", "text": strings.Repeat("a", 19900)}
		}
		return map[string]any{"title": "big", "messages": msgs}
	}
	for i := 1; i <= 5; i++ {
		testkit.WantStatus(t, fmt.Sprintf("big save %d", i), b.Put(fmt.Sprintf("/conversations/c_big%d", i), big()), http.StatusOK, "")
	}
	testkit.WantStatus(t, "over 5 MB", b.Put("/conversations/c_big6", big()), http.StatusUnprocessableEntity, util.CodeLimitReached)
	// Re-saving an existing chat counts its old size only once.
	testkit.WantStatus(t, "re-save at quota", b.Put("/conversations/c_big1", big()), http.StatusOK, "")
}
