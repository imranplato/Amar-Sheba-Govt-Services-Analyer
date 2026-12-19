// Package config reads the settings from environment variables, with an
// optional .env file as a fallback. A real environment variable always
// wins over the same name in .env.
//
// The Config value holds secrets (DATABASE_URL, JWT_SECRET). Never log or print it.
package config

import (
	"bufio"
	"errors"
	"fmt"
	"net"
	"net/url"
	"os"
	"strconv"
	"strings"
	"time"
)

// Config is every setting the backend uses. Names match .env.example.
type Config struct {
	ServiceName string

	HTTPAddr       string
	AllowedOrigins []string
	TrustProxy     bool

	DatabaseURL string

	SessionIdleTimeout time.Duration
	SessionMaxAge      time.Duration

	JWTSecret string // secret: never log or print
	JWTIssuer string

	RAGURL                string
	RAGTimeout            time.Duration
	RAGMaxConcurrent      int
	AskRatePerMinute      int // per signed-in user
	AskGuestRatePerMinute int // per IP, for guests
	AskMaxQuestionChars   int

	UploadDir          string
	MaxFileBytes       int64
	AttachmentsEnabled bool
}

// DotEnvFile is the file Load reads when it exists.
const DotEnvFile = ".env"

// Load reads .env (if present) and the environment, applies defaults and
// validates the result. All problems are reported together.
func Load() (*Config, error) {
	file, err := readDotEnv(DotEnvFile)
	if err != nil {
		return nil, err
	}
	return load(func(key string) (string, bool) {
		if v, ok := os.LookupEnv(key); ok {
			return v, true
		}
		v, ok := file[key]
		return v, ok
	})
}

// load builds a Config from a lookup function, so tests need no real env.
func load(lookup func(string) (string, bool)) (*Config, error) {
	r := reader{lookup: lookup}

	c := &Config{
		ServiceName: r.str("SERVICE_NAME", "AMAR_SHEBA"),

		HTTPAddr:       r.str("HTTP_ADDR", "127.0.0.1:8001"),
		AllowedOrigins: r.list("ALLOWED_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"),
		TrustProxy:     r.boolean("TRUST_PROXY", false),

		DatabaseURL: r.str("DATABASE_URL", ""), // required, checked in validate

		SessionIdleTimeout: r.duration("SESSION_IDLE_TIMEOUT", 30*time.Minute),
		SessionMaxAge:      r.duration("SESSION_MAX_AGE", 168*time.Hour),

		JWTSecret: r.str("JWT_SECRET", ""), // required, checked in validate
		JWTIssuer: r.str("JWT_ISSUER", "amar-sheba"),

		RAGURL:                r.str("RAG_URL", "http://127.0.0.1:8000"),
		RAGTimeout:            time.Duration(r.positiveInt("RAG_TIMEOUT_SECONDS", 60)) * time.Second,
		RAGMaxConcurrent:      r.positiveInt("RAG_MAX_CONCURRENT", 2),
		AskRatePerMinute:      r.positiveInt("ASK_RATE_PER_MINUTE", 30),
		AskGuestRatePerMinute: r.positiveInt("ASK_GUEST_RATE_PER_MINUTE", 10),
		AskMaxQuestionChars:   r.positiveInt("ASK_MAX_QUESTION_CHARS", 500),

		UploadDir:          r.str("UPLOAD_DIR", "./data/uploads"),
		MaxFileBytes:       int64(r.positiveInt("MAX_FILE_BYTES", 5<<20)),
		AttachmentsEnabled: r.boolean("ATTACHMENTS_ENABLED", true),
	}

	c.validate(&r)
	if len(r.errs) > 0 {
		return nil, errors.Join(r.errs...)
	}
	return c, nil
}

func (c *Config) validate(r *reader) {
	if _, _, err := net.SplitHostPort(c.HTTPAddr); err != nil {
		r.fail("HTTP_ADDR", "must be host:port, e.g. 127.0.0.1:8001")
	}
	for _, o := range c.AllowedOrigins {
		u, err := url.Parse(o)
		if o == "*" || err != nil || (u.Scheme != "http" && u.Scheme != "https") || u.Host == "" ||
			u.Path != "" || u.RawQuery != "" {
			r.fail("ALLOWED_ORIGINS", fmt.Sprintf("%q is not an exact origin like http://localhost:5173", o))
		}
	}
	if c.DatabaseURL == "" {
		r.fail("DATABASE_URL", "is required (see .env.example)")
	} else if u, err := url.Parse(c.DatabaseURL); err != nil || (u.Scheme != "postgres" && u.Scheme != "postgresql") || u.Host == "" {
		// Do not echo the value: it contains the password.
		r.fail("DATABASE_URL", "must be a postgres:// URL with a host")
	}
	if u, err := url.Parse(c.RAGURL); err != nil || (u.Scheme != "http" && u.Scheme != "https") || u.Host == "" {
		r.fail("RAG_URL", "must be an http(s) URL")
	}
	if c.SessionIdleTimeout <= 0 {
		r.fail("SESSION_IDLE_TIMEOUT", "must be positive")
	}
	if c.SessionMaxAge < c.SessionIdleTimeout {
		r.fail("SESSION_MAX_AGE", "must be at least SESSION_IDLE_TIMEOUT")
	}
	if len(c.JWTSecret) < 32 {
		// Do not echo the value: it is a secret.
		r.fail("JWT_SECRET", "is required and must be at least 32 characters")
	}
	if strings.TrimSpace(c.UploadDir) == "" {
		r.fail("UPLOAD_DIR", "must not be empty")
	}
}

// reader turns raw strings into typed values and collects errors.
type reader struct {
	lookup func(string) (string, bool)
	errs   []error
}

func (r *reader) fail(key, msg string) {
	r.errs = append(r.errs, fmt.Errorf("%s: %s", key, msg))
}

// raw returns the trimmed value, or "" and false when unset or blank.
func (r *reader) raw(key string) (string, bool) {
	v, ok := r.lookup(key)
	v = strings.TrimSpace(v)
	return v, ok && v != ""
}

func (r *reader) str(key, def string) string {
	if v, ok := r.raw(key); ok {
		return v
	}
	return def
}

func (r *reader) list(key, def string) []string {
	var out []string
	for _, p := range strings.Split(r.str(key, def), ",") {
		if p = strings.TrimSpace(p); p != "" {
			out = append(out, p)
		}
	}
	return out
}

func (r *reader) boolean(key string, def bool) bool {
	v, ok := r.raw(key)
	if !ok {
		return def
	}
	b, err := strconv.ParseBool(v)
	if err != nil {
		r.fail(key, "must be true or false")
		return def
	}
	return b
}

func (r *reader) positiveInt(key string, def int) int {
	v, ok := r.raw(key)
	if !ok {
		return def
	}
	n, err := strconv.Atoi(v)
	if err != nil || n <= 0 {
		r.fail(key, "must be a positive whole number")
		return def
	}
	return n
}

func (r *reader) duration(key string, def time.Duration) time.Duration {
	v, ok := r.raw(key)
	if !ok {
		return def
	}
	d, err := time.ParseDuration(v)
	if err != nil {
		r.fail(key, "must be a Go duration such as 30m or 168h")
		return def
	}
	return d
}

// readDotEnv parses KEY=VALUE lines. Blank lines and # comments are
// skipped, an optional "export " prefix is allowed, spaces around key and
// value are trimmed, and matching surrounding quotes are removed. A missing
// file is not an error.
func readDotEnv(path string) (map[string]string, error) {
	f, err := os.Open(path)
	if errors.Is(err, os.ErrNotExist) {
		return map[string]string{}, nil
	}
	if err != nil {
		return nil, fmt.Errorf("open %s: %w", path, err)
	}
	defer f.Close()
	return parseDotEnv(bufio.NewScanner(f), path)
}

// utf8BOM is the byte order mark U+FEFF, written this way so the source
// file itself never contains the invisible character.
var utf8BOM = string(rune(0xFEFF))

func parseDotEnv(sc *bufio.Scanner, path string) (map[string]string, error) {
	out := map[string]string{}
	line := 0
	for sc.Scan() {
		line++
		text := strings.TrimSpace(sc.Text())
		if line == 1 {
			text = strings.TrimPrefix(text, utf8BOM) // added by some Windows editors
		}
		if text == "" || strings.HasPrefix(text, "#") {
			continue
		}
		text = strings.TrimPrefix(text, "export ")
		key, value, ok := strings.Cut(text, "=")
		key = strings.TrimSpace(key)
		if !ok || key == "" {
			// Report only the line number: the line may hold a secret.
			return nil, fmt.Errorf("%s line %d: expected KEY=VALUE", path, line)
		}
		value = strings.TrimSpace(value)
		if n := len(value); n >= 2 && (value[0] == '"' || value[0] == '\'') && value[n-1] == value[0] {
			value = value[1 : n-1]
		}
		out[key] = value
	}
	if err := sc.Err(); err != nil {
		return nil, fmt.Errorf("read %s: %w", path, err)
	}
	return out, nil
}
