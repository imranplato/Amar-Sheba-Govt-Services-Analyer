package config

import (
	"bufio"
	"strings"
	"testing"
	"time"
)

const (
	testDBURL     = "postgres://app:pw@127.0.0.1:5432/app?sslmode=disable"
	testJWTSecret = "test-jwt-secret-0123456789abcdef0123456789"
)

// lookupFrom serves m, plus a valid DATABASE_URL and JWT_SECRET unless m
// sets its own.
func lookupFrom(m map[string]string) func(string) (string, bool) {
	return func(k string) (string, bool) {
		v, ok := m[k]
		if !ok && k == "DATABASE_URL" {
			return testDBURL, true
		}
		if !ok && k == "JWT_SECRET" {
			return testJWTSecret, true
		}
		return v, ok
	}
}

func TestJWTSecretIsRequired(t *testing.T) {
	_, err := load(lookupFrom(map[string]string{"JWT_SECRET": ""}))
	if err == nil || !strings.Contains(err.Error(), "JWT_SECRET: is required") {
		t.Fatalf("err = %v", err)
	}
}

func TestShortJWTSecretIsRejectedWithoutLeaking(t *testing.T) {
	_, err := load(lookupFrom(map[string]string{"JWT_SECRET": "tooshort-hunter2"}))
	if err == nil || !strings.Contains(err.Error(), "JWT_SECRET") {
		t.Fatalf("err = %v", err)
	}
	if strings.Contains(err.Error(), "hunter2") {
		t.Errorf("error leaks the JWT secret: %v", err)
	}
}

func TestDatabaseURLIsRequired(t *testing.T) {
	_, err := load(lookupFrom(map[string]string{"DATABASE_URL": ""}))
	if err == nil || !strings.Contains(err.Error(), "DATABASE_URL: is required") {
		t.Fatalf("err = %v", err)
	}
}

func TestDefaults(t *testing.T) {
	c, err := load(lookupFrom(nil))
	if err != nil {
		t.Fatalf("load: %v", err)
	}
	if c.HTTPAddr != "127.0.0.1:8001" {
		t.Errorf("HTTPAddr = %q", c.HTTPAddr)
	}
	if c.SessionIdleTimeout != 30*time.Minute || c.SessionMaxAge != 168*time.Hour {
		t.Errorf("session timeouts = %v / %v", c.SessionIdleTimeout, c.SessionMaxAge)
	}
	if c.RAGTimeout != 60*time.Second || c.RAGMaxConcurrent != 2 {
		t.Errorf("RAG = %v / %d", c.RAGTimeout, c.RAGMaxConcurrent)
	}
	if c.MaxFileBytes != 5<<20 || !c.AttachmentsEnabled || c.TrustProxy {
		t.Errorf("files/proxy defaults wrong: %+v", c)
	}
	if len(c.AllowedOrigins) != 2 {
		t.Errorf("AllowedOrigins = %v", c.AllowedOrigins)
	}
	if c.JWTIssuer != "amar-sheba" || c.JWTSecret != testJWTSecret {
		t.Errorf("JWTIssuer = %q, JWTSecret set = %v", c.JWTIssuer, c.JWTSecret == testJWTSecret)
	}
}

func TestValuesAreTrimmedAndParsed(t *testing.T) {
	c, err := load(lookupFrom(map[string]string{
		"SERVICE_NAME":         " AMAR_SHEBA ",
		"ALLOWED_ORIGINS":      "https://a.example, http://localhost:5173 ,",
		"TRUST_PROXY":          "true",
		"SESSION_IDLE_TIMEOUT": "10m",
		"SESSION_MAX_AGE":      "1h",
		"RAG_TIMEOUT_SECONDS":  "5",
	}))
	if err != nil {
		t.Fatalf("load: %v", err)
	}
	if c.ServiceName != "AMAR_SHEBA" || !c.TrustProxy || c.RAGTimeout != 5*time.Second {
		t.Errorf("got %+v", c)
	}
	if len(c.AllowedOrigins) != 2 || c.AllowedOrigins[1] != "http://localhost:5173" {
		t.Errorf("AllowedOrigins = %v", c.AllowedOrigins)
	}
}

func TestInvalidValuesAreAllReported(t *testing.T) {
	_, err := load(lookupFrom(map[string]string{
		"HTTP_ADDR":            "8001",
		"ALLOWED_ORIGINS":      "*",
		"TRUST_PROXY":          "maybe",
		"RAG_MAX_CONCURRENT":   "0",
		"SESSION_IDLE_TIMEOUT": "2h",
		"SESSION_MAX_AGE":      "1h",
		"DATABASE_URL":         "mysql://user:DBPASSWORD@host/db",
	}))
	if err == nil {
		t.Fatal("expected an error")
	}
	msg := err.Error()
	for _, key := range []string{"HTTP_ADDR", "ALLOWED_ORIGINS", "TRUST_PROXY", "RAG_MAX_CONCURRENT", "SESSION_MAX_AGE", "DATABASE_URL"} {
		if !strings.Contains(msg, key) {
			t.Errorf("error does not mention %s: %s", key, msg)
		}
	}
	if strings.Contains(msg, "DBPASSWORD") {
		t.Errorf("error leaks the database password: %s", msg)
	}
}

func TestOriginWithPathIsRejected(t *testing.T) {
	if _, err := load(lookupFrom(map[string]string{"ALLOWED_ORIGINS": "http://localhost:5173/"})); err == nil {
		t.Fatal("expected trailing slash to be rejected")
	}
}

func TestParseDotEnv(t *testing.T) {
	in := utf8BOM + "FIRST=1\n# comment\n\nSERVICE_NAME= AMAR_SHEBA\nexport RAG_URL=\"http://127.0.0.1:8000\"\nEMPTY=\nQUOTED='a b'\n"
	got, err := parseDotEnv(bufio.NewScanner(strings.NewReader(in)), "test.env")
	if err != nil {
		t.Fatalf("parse: %v", err)
	}
	want := map[string]string{
		"FIRST":        "1",
		"SERVICE_NAME": "AMAR_SHEBA",
		"RAG_URL":      "http://127.0.0.1:8000",
		"EMPTY":        "",
		"QUOTED":       "a b",
	}
	for k, v := range want {
		if got[k] != v {
			t.Errorf("%s = %q, want %q", k, got[k], v)
		}
	}
}

func TestParseDotEnvBadLineHidesContent(t *testing.T) {
	_, err := parseDotEnv(bufio.NewScanner(strings.NewReader("OK=1\npassword-without-equals\n")), "test.env")
	if err == nil || !strings.Contains(err.Error(), "line 2") {
		t.Fatalf("err = %v", err)
	}
	if strings.Contains(err.Error(), "password") {
		t.Errorf("error leaks line content: %v", err)
	}
}
