package rag

import (
	"context"
	"encoding/json"
	"errors"
	"io"
	"net/http"
	"net/http/httptest"
	"strings"
	"sync"
	"testing"
	"time"
)

const goodAnswer = `{"answer":"**Fee:** 230 taka [E1]","language":"banglish","service":"nid_registration",` +
	`"sources":[{"marker":"[E1]","source_title":"NID","source_url":"https://nidw.gov.bd","published_date":null,"authority_level":4}],` +
	`"confidence":0.82,"grounded":true,"abstained":false}`

func fakeRAG(t *testing.T, h http.HandlerFunc) *httptest.Server {
	t.Helper()
	s := httptest.NewServer(h)
	t.Cleanup(s.Close)
	return s
}

func TestAskPassesAnswerThroughUnchanged(t *testing.T) {
	var got askRequest
	s := fakeRAG(t, func(w http.ResponseWriter, r *http.Request) {
		if r.Method != "POST" || r.URL.Path != "/ask" || r.Header.Get("Content-Type") != "application/json" {
			t.Errorf("request %s %s %s", r.Method, r.URL.Path, r.Header.Get("Content-Type"))
		}
		body, _ := io.ReadAll(r.Body)
		_ = json.Unmarshal(body, &got)
		if strings.Contains(string(body), "service_hint") {
			t.Error("service_hint must not be forwarded")
		}
		_, _ = io.WriteString(w, goodAnswer)
	})
	a, err := New(s.URL+"/", time.Second, 2).Ask(context.Background(), "NID card fee koto")
	if err != nil {
		t.Fatal(err)
	}
	if string(a.Raw) != goodAnswer {
		t.Errorf("answer changed:\n%s", a.Raw)
	}
	if got.Question != "NID card fee koto" || a.Language != "banglish" || a.Service != "nid_registration" || a.Abstained {
		t.Errorf("question %q, answer %+v", got.Question, a)
	}
}

func TestAskAbstainedWithBlankAnswerIsFine(t *testing.T) {
	s := fakeRAG(t, func(w http.ResponseWriter, r *http.Request) {
		_, _ = io.WriteString(w, `{"answer":"","abstained":true,"sources":[]}`)
	})
	a, err := New(s.URL, time.Second, 2).Ask(context.Background(), "q")
	if err != nil || !a.Abstained {
		t.Fatalf("%+v, %v", a, err)
	}
}

func TestAskFailures(t *testing.T) {
	cases := map[string]struct {
		handler http.HandlerFunc
		want    error
	}{
		"500":            {func(w http.ResponseWriter, _ *http.Request) { http.Error(w, "boom", 500) }, ErrBadStatus},
		"503":            {func(w http.ResponseWriter, _ *http.Request) { w.WriteHeader(503) }, ErrBadStatus},
		"empty body":     {func(w http.ResponseWriter, _ *http.Request) {}, ErrBadAnswer},
		"bad json":       {func(w http.ResponseWriter, _ *http.Request) { _, _ = io.WriteString(w, `{"answer": "x"`) }, ErrBadAnswer},
		"array":          {func(w http.ResponseWriter, _ *http.Request) { _, _ = io.WriteString(w, `["answer"]`) }, ErrBadAnswer},
		"no answer":      {func(w http.ResponseWriter, _ *http.Request) { _, _ = io.WriteString(w, `{"sources":[]}`) }, ErrBadAnswer},
		"blank answer":   {func(w http.ResponseWriter, _ *http.Request) { _, _ = io.WriteString(w, `{"answer":"  "}`) }, ErrBadAnswer},
		"answer not str": {func(w http.ResponseWriter, _ *http.Request) { _, _ = io.WriteString(w, `{"answer":42}`) }, ErrBadAnswer},
		"too large": {func(w http.ResponseWriter, _ *http.Request) {
			_, _ = io.WriteString(w, `{"answer":"`+strings.Repeat("x", maxAnswerBytes)+`"}`)
		}, ErrBadAnswer},
		"hang": {func(w http.ResponseWriter, r *http.Request) { hang(r) }, ErrTimeout},
	}
	for name, tc := range cases {
		t.Run(name, func(t *testing.T) {
			s := fakeRAG(t, tc.handler)
			_, err := New(s.URL, 200*time.Millisecond, 2).Ask(context.Background(), "q")
			if !errors.Is(err, tc.want) {
				t.Fatalf("err = %v, want %v", err, tc.want)
			}
		})
	}
}

func TestAskUnreachable(t *testing.T) {
	s := httptest.NewServer(http.NotFoundHandler())
	url := s.URL
	s.Close()
	if _, err := New(url, time.Second, 1).Ask(context.Background(), "q"); !errors.Is(err, ErrUnavailable) {
		t.Fatalf("err = %v", err)
	}
}

func TestConcurrencyCap(t *testing.T) {
	release := make(chan struct{})
	var mu sync.Mutex
	inFlight, peak := 0, 0
	s := fakeRAG(t, func(w http.ResponseWriter, r *http.Request) {
		mu.Lock()
		inFlight++
		if inFlight > peak {
			peak = inFlight
		}
		mu.Unlock()
		<-release
		mu.Lock()
		inFlight--
		mu.Unlock()
		_, _ = io.WriteString(w, goodAnswer)
	})
	c := New(s.URL, 10*time.Second, 2)

	var wg sync.WaitGroup
	results := make(chan error, 2)
	for i := 0; i < 2; i++ {
		wg.Add(1)
		go func() { defer wg.Done(); _, err := c.Ask(context.Background(), "q"); results <- err }()
	}
	// Wait until both slots are taken, then a third request must be busy.
	deadline := time.Now().Add(2 * time.Second)
	for {
		mu.Lock()
		n := inFlight
		mu.Unlock()
		if n == 2 || time.Now().After(deadline) {
			break
		}
		time.Sleep(5 * time.Millisecond)
	}
	start := time.Now()
	if _, err := c.Ask(context.Background(), "q"); !errors.Is(err, ErrBusy) {
		t.Errorf("third request: %v, want ErrBusy", err)
	}
	if waited := time.Since(start); waited < slotWait-100*time.Millisecond {
		t.Errorf("busy answer came after %v, expected to wait about %v for a slot", waited, slotWait)
	}
	close(release)
	wg.Wait()
	close(results)
	for err := range results {
		if err != nil {
			t.Errorf("first requests: %v", err)
		}
	}
	if peak > 2 {
		t.Errorf("peak concurrency %d > 2", peak)
	}
}

// hang blocks like a stuck RAG, but gives up after 2 s so the test
// server can shut down (httptest.Server.Close waits for handlers).
func hang(r *http.Request) {
	select {
	case <-r.Context().Done():
	case <-time.After(2 * time.Second):
	}
}
