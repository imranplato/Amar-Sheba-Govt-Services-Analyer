// Package rag is the HTTP client for the external RAG service. The backend
// does not contain the RAG: it forwards the question to POST {RAG_URL}/ask
// and passes the JSON answer back unchanged (API_CONTRACT_SHOWCASE.md
// section 5).
package rag

import (
	"bytes"
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"net/http"
	"strings"
	"time"
)

const (
	// maxAnswerBytes caps what we read from the RAG (a long answer with
	// sources is a few KB).
	maxAnswerBytes = 1 << 20
	// slotWait is how long a request waits for a free slot before the
	// answer is "busy". Short, because the frontend has its own fallback.
	slotWait = 2 * time.Second
)

// Errors returned by Ask. Every one becomes 503 for the client.
var (
	ErrBusy        = errors.New("rag: all slots busy")
	ErrTimeout     = errors.New("rag: timed out")
	ErrUnavailable = errors.New("rag: unreachable")
	ErrBadStatus   = errors.New("rag: error status")
	ErrBadAnswer   = errors.New("rag: unusable answer")
)

// Answer is the RAG's JSON exactly as received, plus the few fields read
// for logging. Raw is what the client gets.
type Answer struct {
	Raw       json.RawMessage
	Language  string
	Service   string
	Abstained bool
}

// Client talks to one RAG service with a concurrency cap.
type Client struct {
	baseURL string
	timeout time.Duration
	http    *http.Client
	slots   chan struct{}
}

// New returns a client for baseURL (RAG_URL) with the given timeout
// (RAG_TIMEOUT_SECONDS) and at most maxConcurrent requests at once
// (RAG_MAX_CONCURRENT).
func New(baseURL string, timeout time.Duration, maxConcurrent int) *Client {
	if maxConcurrent < 1 {
		maxConcurrent = 1
	}
	return &Client{
		baseURL: strings.TrimRight(baseURL, "/"),
		timeout: timeout,
		// No Client.Timeout: the per-request context carries the deadline.
		http:  &http.Client{Transport: &http.Transport{MaxIdleConnsPerHost: maxConcurrent, IdleConnTimeout: 90 * time.Second}},
		slots: make(chan struct{}, maxConcurrent),
	}
}

type askRequest struct {
	Question string `json:"question"`
}

// Ask sends the question and returns the answer. The service hint is not
// forwarded: the RAG's /ask takes only "question" for now.
func (c *Client) Ask(ctx context.Context, question string) (*Answer, error) {
	wait, cancelWait := context.WithTimeout(ctx, slotWait)
	defer cancelWait()
	select {
	case c.slots <- struct{}{}:
		defer func() { <-c.slots }()
	case <-wait.Done():
		if ctx.Err() != nil {
			return nil, ErrUnavailable // the caller went away
		}
		return nil, ErrBusy
	}

	ctx, cancel := context.WithTimeout(ctx, c.timeout)
	defer cancel()

	body, _ := json.Marshal(askRequest{Question: question})
	req, err := http.NewRequestWithContext(ctx, http.MethodPost, c.baseURL+"/ask", bytes.NewReader(body))
	if err != nil {
		return nil, fmt.Errorf("%w: %v", ErrUnavailable, err)
	}
	req.Header.Set("Content-Type", "application/json")
	req.Header.Set("Accept", "application/json")

	res, err := c.http.Do(req)
	if err != nil {
		if errors.Is(ctx.Err(), context.DeadlineExceeded) {
			return nil, ErrTimeout
		}
		return nil, fmt.Errorf("%w: %v", ErrUnavailable, err)
	}
	defer res.Body.Close()

	raw, err := io.ReadAll(io.LimitReader(res.Body, maxAnswerBytes+1))
	if err != nil {
		if errors.Is(ctx.Err(), context.DeadlineExceeded) {
			return nil, ErrTimeout
		}
		return nil, fmt.Errorf("%w: read: %v", ErrUnavailable, err)
	}
	if res.StatusCode != http.StatusOK {
		return nil, fmt.Errorf("%w: %d", ErrBadStatus, res.StatusCode)
	}
	if len(raw) > maxAnswerBytes {
		return nil, fmt.Errorf("%w: larger than %d bytes", ErrBadAnswer, maxAnswerBytes)
	}
	return parse(raw)
}

// parse checks the answer is usable before it is passed on unchanged: a
// JSON object with a string "answer" that is not blank unless the RAG
// abstained. Other fields are not checked; the frontend maps them.
func parse(raw []byte) (*Answer, error) {
	raw = bytes.TrimSpace(raw)
	if len(raw) == 0 {
		return nil, fmt.Errorf("%w: empty body", ErrBadAnswer)
	}
	var head struct {
		Answer    *string `json:"answer"`
		Language  any     `json:"language"`
		Service   any     `json:"service"`
		Abstained any     `json:"abstained"`
	}
	if raw[0] != '{' || json.Unmarshal(raw, &head) != nil {
		return nil, fmt.Errorf("%w: not a JSON object", ErrBadAnswer)
	}
	if head.Answer == nil {
		return nil, fmt.Errorf("%w: no answer field", ErrBadAnswer)
	}
	abstained, _ := head.Abstained.(bool)
	if strings.TrimSpace(*head.Answer) == "" && !abstained {
		return nil, fmt.Errorf("%w: blank answer", ErrBadAnswer)
	}
	lang, _ := head.Language.(string)
	svc, _ := head.Service.(string)
	return &Answer{Raw: json.RawMessage(raw), Language: lang, Service: svc, Abstained: abstained}, nil
}
