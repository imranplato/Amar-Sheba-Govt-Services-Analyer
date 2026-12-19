package testkit

import (
	"bytes"
	"encoding/json"
	"fmt"
	"mime/multipart"
	"net/http"
	"net/http/httptest"
	"net/textproto"
	"strings"
	"testing"
	"time"

	"amar_sheba/config"
)

func TestConfig() *config.Config {
	return &config.Config{
		ServiceName:        "AMAR_SHEBA",
		SessionIdleTimeout: 30 * time.Minute,
		SessionMaxAge:      168 * time.Hour,
		JWTSecret:          "test-jwt-secret-0123456789abcdef0123456789",
		JWTIssuer:          "amar-sheba",
		RAGTimeout:         60 * time.Second,
		AllowedOrigins:     []string{"http://localhost:5173"},
		MaxFileBytes:       5 << 20,
	}
}

// Browser is a tiny client for the in-process server. Like the real
// frontend, it keeps the JWT from a login/register reply in Token and sends
// it as "Authorization: Bearer". Set Token to "" to act as a guest.
type Browser struct {
	t       *testing.T
	H       http.Handler
	Cookies map[string]*http.Cookie
	Token   string
}

func NewBrowser(t *testing.T, h http.Handler) *Browser {
	return &Browser{t: t, H: h, Cookies: map[string]*http.Cookie{}}
}

type Response struct {
	Code    int
	Header  http.Header
	Raw     string
	Cookies []*http.Cookie
}

// json decodes the body into a generic map (nil for "null").
func (r Response) JSON(t *testing.T) map[string]any {
	t.Helper()
	var m map[string]any
	if err := json.Unmarshal([]byte(r.Raw), &m); err != nil {
		t.Fatalf("decode %q: %v", r.Raw, err)
	}
	return m
}

func (r Response) ErrorCode(t *testing.T) string {
	t.Helper()
	e, _ := r.JSON(t)["error"].(map[string]any)
	code, _ := e["code"].(string)
	return code
}

func (r Response) Field(t *testing.T, name string) string {
	t.Helper()
	e, _ := r.JSON(t)["error"].(map[string]any)
	f, _ := e["fields"].(map[string]any)
	v, _ := f[name].(string)
	return v
}

func (r Response) Cookie(name string) *http.Cookie {
	for _, c := range r.Cookies {
		if c.Name == name {
			return c
		}
	}
	return nil
}

func (b *Browser) Do(method, path string, body any) Response {
	b.t.Helper()
	var buf bytes.Buffer
	if body != nil {
		if err := json.NewEncoder(&buf).Encode(body); err != nil {
			b.t.Fatal(err)
		}
	}
	req := httptest.NewRequest(method, path, &buf)
	if body != nil {
		req.Header.Set("Content-Type", "application/json")
	}
	return b.serve(req)
}

func (b *Browser) Get(path string) Response { return b.Do("GET", path, nil) }

func (b *Browser) Post(path string, body any) Response { return b.Do("POST", path, body) }

func (b *Browser) Patch(path string, body any) Response { return b.Do("PATCH", path, body) }

func (b *Browser) Del(path string) Response { return b.Do("DELETE", path, nil) }

// SessionToken is the JWT the Browser currently sends ("" for a guest).
func (b *Browser) SessionToken() string { return b.Token }

func (b *Browser) Put(path string, body any) Response { return b.Do("PUT", path, body) }

func (r Response) List(t *testing.T) []map[string]any {
	t.Helper()
	var out []map[string]any
	if err := json.Unmarshal([]byte(r.Raw), &out); err != nil {
		t.Fatalf("decode list %q: %v", r.Raw, err)
	}
	return out
}

// FilePart is one file in a multipart request.
type FilePart struct {
	Field, Name, ContentType string
	Data                     []byte
}

// multipart sends a multipart/form-data request with a "data" JSON part
// (skipped when data is nil) and the given files, like the admin form.
func (b *Browser) Multipart(method, path string, data any, files ...FilePart) Response {
	b.t.Helper()
	var buf bytes.Buffer
	mw := multipart.NewWriter(&buf)
	if data != nil {
		raw, _ := json.Marshal(data)
		h := textproto.MIMEHeader{}
		h.Set("Content-Disposition", `form-data; name="data"`)
		h.Set("Content-Type", "application/json")
		pw, _ := mw.CreatePart(h)
		pw.Write(raw)
	}
	for _, f := range files {
		h := textproto.MIMEHeader{}
		quote := strings.NewReplacer(`\`, `\\`, `"`, `\"`).Replace // as mime/multipart does
		h.Set("Content-Disposition", fmt.Sprintf(`form-data; name="%s"; filename="%s"`, quote(f.Field), quote(f.Name)))
		if f.ContentType != "" {
			h.Set("Content-Type", f.ContentType)
		}
		pw, _ := mw.CreatePart(h)
		pw.Write(f.Data)
	}
	mw.Close()

	req := httptest.NewRequest(method, path, &buf)
	req.Header.Set("Content-Type", mw.FormDataContentType())
	return b.Send(req)
}

// Send runs req with the Browser's cookies and bearer token.
func (b *Browser) Send(req *http.Request) Response { return b.serve(req) }

func (b *Browser) serve(req *http.Request) Response {
	for _, c := range b.Cookies {
		req.AddCookie(c)
	}
	if b.Token != "" {
		req.Header.Set("Authorization", "Bearer "+b.Token)
	}
	rec := httptest.NewRecorder()
	b.H.ServeHTTP(rec, req)
	res := rec.Result()
	for _, c := range res.Cookies() {
		if c.MaxAge < 0 {
			delete(b.Cookies, c.Name)
		} else {
			b.Cookies[c.Name] = c
		}
	}
	// Keep the JWT from a successful login/register and drop it on logout,
	// as the frontend does.
	if req.Method == http.MethodPost && req.URL.Path == "/auth/logout" {
		b.Token = ""
	}
	if req.Method == http.MethodPost && (req.URL.Path == "/auth/login" || req.URL.Path == "/auth/register") &&
		(rec.Code == http.StatusOK || rec.Code == http.StatusCreated) {
		var body struct {
			Token string `json:"token"`
		}
		if json.Unmarshal(rec.Body.Bytes(), &body) == nil && body.Token != "" {
			b.Token = body.Token
		}
	}
	return Response{Code: rec.Code, Header: rec.Header(), Raw: rec.Body.String(), Cookies: res.Cookies()}
}
