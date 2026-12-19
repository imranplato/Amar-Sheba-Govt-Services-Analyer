package chat_test

import (
	"bytes"
	"encoding/json"
	"io"
	"log/slog"
	"net/http"
	"net/http/httptest"
	"strings"
	"sync"
	"testing"
	"time"

	"amar_sheba/internal/testkit"
	"amar_sheba/rest"
	"amar_sheba/util"
)

const ragAnswer = `{"answer":"**NID fee:** 230 taka [E1]","language":"banglish","service":"nid_registration","sources":[{"marker":"[E1]","source_title":"NID","source_url":"https://nidw.gov.bd","published_date":null,"authority_level":4}],"confidence":0.82,"grounded":true,"abstained":false}`

// fakeRAGServer answers like the RAG and records the questions it got.
type fakeRAGServer struct {
	*httptest.Server
	mu        sync.Mutex
	questions []string
	bodies    []string
}

func newFakeRAG(t *testing.T, respond http.HandlerFunc) *fakeRAGServer {
	t.Helper()
	f := &fakeRAGServer{}
	f.Server = httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		raw, _ := io.ReadAll(r.Body)
		var body struct{ Question string }
		_ = json.Unmarshal(raw, &body)
		f.mu.Lock()
		f.questions = append(f.questions, body.Question)
		f.bodies = append(f.bodies, string(raw))
		f.mu.Unlock()
		if respond != nil {
			respond(w, r)
			return
		}
		_, _ = io.WriteString(w, ragAnswer)
	}))
	t.Cleanup(f.Close)
	return f
}

func (f *fakeRAGServer) last() (string, string) {
	f.mu.Lock()
	defer f.mu.Unlock()
	if len(f.questions) == 0 {
		return "", ""
	}
	return f.questions[len(f.questions)-1], f.bodies[len(f.bodies)-1]
}

func newAskApp(t *testing.T, respond http.HandlerFunc, timeout time.Duration) (*testkit.FakeDB, *testkit.Browser, *fakeRAGServer) {
	t.Helper()
	rag := newFakeRAG(t, respond)
	cnf := testkit.TestConfig()
	cnf.RAGURL = rag.URL
	cnf.RAGTimeout = timeout
	cnf.RAGMaxConcurrent = 2
	cnf.AskRatePerMinute = 30
	cnf.AskGuestRatePerMinute = 10
	cnf.AskMaxQuestionChars = 500
	fdb := testkit.NewFakeDB()
	return fdb, testkit.NewBrowser(t, rest.NewServer(cnf, testkit.FakePinger{}, fdb.Repos()).Handler()), rag
}

// ask posts like the frontend: JSON, with the bearer token when signed in.
func ask(b *testkit.Browser, body any) testkit.Response {
	return b.Do("POST", "/ask", body)
}

func TestGuestAskStoresNothing(t *testing.T) {
	fdb, b, rag := newAskApp(t, nil, 5*time.Second)
	res := ask(b, map[string]any{"question": "NID card fee koto", "service_hint": "nid"})
	if res.Code != http.StatusOK {
		t.Fatalf("status %d, body %s", res.Code, res.Raw)
	}
	if res.Raw != ragAnswer {
		t.Errorf("answer was changed:\n%s", res.Raw)
	}
	if ct := res.Header.Get("Content-Type"); !strings.HasPrefix(ct, "application/json") {
		t.Errorf("Content-Type %q", ct)
	}
	q, body := rag.last()
	if q != "NID card fee koto" || strings.Contains(body, "service_hint") {
		t.Errorf("RAG got %s", body)
	}
	if len(res.Cookies) != 0 || strings.Contains(res.Raw, `"token"`) {
		t.Error("a guest question created a session")
	}
	if users, sessions := fdb.Counts(); users != 0 || sessions != 0 {
		t.Errorf("guest question stored data: %d users, %d sessions", users, sessions)
	}
}

func TestSignedInAsk(t *testing.T) {
	_, b, _ := newAskApp(t, nil, 5*time.Second)
	testkit.Register(t, b, "rahim@example.com")
	if res := ask(b, map[string]any{"question": "passport fee"}); res.Code != http.StatusOK {
		t.Fatalf("status %d, body %s", res.Code, res.Raw)
	}
}

func TestAskNeedsJSONContentType(t *testing.T) {
	_, b, rag := newAskApp(t, nil, 5*time.Second)
	// A cross-site HTML form can only send form or text/plain bodies.
	req := httptest.NewRequest("POST", "/ask", strings.NewReader(`{"question":"hi"}`))
	req.Header.Set("Content-Type", "text/plain")
	rec := httptest.NewRecorder()
	b.H.ServeHTTP(rec, req)
	if rec.Code != http.StatusUnsupportedMediaType {
		t.Fatalf("status %d", rec.Code)
	}
	if q, _ := rag.last(); q != "" {
		t.Error("a text/plain request reached the RAG")
	}
}

func TestAskValidation(t *testing.T) {
	_, b, rag := newAskApp(t, nil, 5*time.Second)
	cases := map[string]struct {
		body  map[string]any
		field string
		code  string
	}{
		"blank":         {map[string]any{"question": "   \n\t "}, "question", util.FieldRequired},
		"missing":       {map[string]any{}, "question", util.FieldRequired},
		"only controls": {map[string]any{"question": "\x00\x01\x02"}, "question", util.FieldRequired},
		"too long":      {map[string]any{"question": strings.Repeat("ক", 501)}, "question", util.FieldTooLong},
		"unknown hint":  {map[string]any{"question": "fee", "service_hint": "visa"}, "service_hint", util.FieldInvalid},
		"empty hint":    {map[string]any{"question": "fee", "service_hint": ""}, "service_hint", util.FieldInvalid},
	}
	for name, tc := range cases {
		t.Run(name, func(t *testing.T) {
			res := ask(b, tc.body)
			if res.Code != http.StatusUnprocessableEntity || res.Field(t, tc.field) != tc.code {
				t.Fatalf("status %d, body %s", res.Code, res.Raw)
			}
		})
	}
	if q, _ := rag.last(); q != "" {
		t.Errorf("an invalid question reached the RAG: %q", q)
	}
	if res := ask(b, map[string]any{"question": strings.Repeat("ক", 500)}); res.Code != http.StatusOK {
		t.Errorf("500 Bangla characters refused: %d", res.Code)
	}
}

func TestAskCleansQuestion(t *testing.T) {
	_, b, rag := newAskApp(t, nil, 5*time.Second)
	dirty := "  NID\x00 card\n\nfee" + string(rune(0x202E)) + "   koto  "
	if res := ask(b, map[string]any{"question": dirty}); res.Code != http.StatusOK {
		t.Fatalf("status %d", res.Code)
	}
	if q, _ := rag.last(); q != "NID card fee koto" {
		t.Errorf("RAG got %q", q)
	}
}

func TestAskGuestRateLimitPerIP(t *testing.T) {
	_, b, _ := newAskApp(t, nil, 5*time.Second)
	for i := 0; i < 10; i++ {
		if res := ask(b, map[string]any{"question": "fee"}); res.Code != http.StatusOK {
			t.Fatalf("request %d: %d", i+1, res.Code)
		}
	}
	res := ask(b, map[string]any{"question": "fee"})
	if res.Code != http.StatusTooManyRequests || res.Header.Get("Retry-After") == "" {
		t.Fatalf("11th guest request: %d, Retry-After %q", res.Code, res.Header.Get("Retry-After"))
	}
	// Another guest from the same IP shares the limit.
	if res := ask(testkit.NewBrowser(t, b.H), map[string]any{"question": "fee"}); res.Code != http.StatusTooManyRequests {
		t.Errorf("same IP, new browser: %d", res.Code)
	}
	// A signed-in user on the same IP has their own, larger budget.
	user := testkit.NewBrowser(t, b.H)
	testkit.Register(t, user, "rahim@example.com")
	if res := ask(user, map[string]any{"question": "fee"}); res.Code != http.StatusOK {
		t.Errorf("signed-in user blocked by the guest limit: %d", res.Code)
	}
}

func TestAskUserRateLimit(t *testing.T) {
	_, b, _ := newAskApp(t, nil, 5*time.Second)
	testkit.Register(t, b, "rahim@example.com")
	for i := 0; i < 30; i++ {
		if res := ask(b, map[string]any{"question": "fee"}); res.Code != http.StatusOK {
			t.Fatalf("request %d: %d", i+1, res.Code)
		}
	}
	if res := ask(b, map[string]any{"question": "fee"}); res.Code != http.StatusTooManyRequests {
		t.Fatalf("31st request: %d", res.Code)
	}
}

func TestAskRAGFailuresGive503(t *testing.T) {
	cases := map[string]http.HandlerFunc{
		"error":   func(w http.ResponseWriter, _ *http.Request) { http.Error(w, `{"detail":"boom"}`, 500) },
		"empty":   func(w http.ResponseWriter, _ *http.Request) {},
		"badjson": func(w http.ResponseWriter, _ *http.Request) { _, _ = io.WriteString(w, `{"answer": `) },
		"hang": func(w http.ResponseWriter, r *http.Request) {
			select {
			case <-r.Context().Done():
			case <-time.After(2 * time.Second):
			}
		},
	}
	for name, h := range cases {
		t.Run(name, func(t *testing.T) {
			_, b, _ := newAskApp(t, h, 300*time.Millisecond)
			res := ask(b, map[string]any{"question": "fee"})
			if res.Code != http.StatusServiceUnavailable || res.ErrorCode(t) != util.CodeServiceUnavailable {
				t.Fatalf("status %d, body %s", res.Code, res.Raw)
			}
			if res.Header.Get("Retry-After") == "" {
				t.Error("no Retry-After")
			}
			if strings.Contains(res.Raw, "boom") {
				t.Error("RAG error text leaked to the client")
			}
		})
	}
}

func TestAskRAGUnreachableGives503(t *testing.T) {
	cnf := testkit.TestConfig()
	cnf.RAGURL = "http://127.0.0.1:1" // nothing listens on port 1
	cnf.RAGTimeout, cnf.RAGMaxConcurrent = time.Second, 2
	cnf.AskRatePerMinute, cnf.AskGuestRatePerMinute, cnf.AskMaxQuestionChars = 30, 10, 500
	b := testkit.NewBrowser(t, rest.NewServer(cnf, testkit.FakePinger{}, testkit.NewFakeDB().Repos()).Handler())
	if res := ask(b, map[string]any{"question": "fee"}); res.Code != http.StatusServiceUnavailable {
		t.Fatalf("status %d", res.Code)
	}
}

func TestAskNeverLogsQuestionOrAnswer(t *testing.T) {
	var buf bytes.Buffer
	old := slog.Default()
	slog.SetDefault(util.NewLogger(&buf))
	t.Cleanup(func() { slog.SetDefault(old) })

	_, b, _ := newAskApp(t, nil, 5*time.Second)
	ask(b, map[string]any{"question": "amar gopon proshno NID"})
	_, bad, _ := newAskApp(t, func(w http.ResponseWriter, _ *http.Request) { w.WriteHeader(500) }, time.Second)
	ask(bad, map[string]any{"question": "amar gopon proshno NID"})

	log := buf.String()
	for _, s := range []string{"gopon proshno", "230 taka", "NID fee"} {
		if strings.Contains(log, s) {
			t.Errorf("log contains %q:\n%s", s, log)
		}
	}
	for _, want := range []string{"msg=ask ", "length=22", "language=banglish", "abstained=false", "guest=true", `msg="ask failed"`} {
		if !strings.Contains(log, want) {
			t.Errorf("log is missing %q:\n%s", want, log)
		}
	}
}
