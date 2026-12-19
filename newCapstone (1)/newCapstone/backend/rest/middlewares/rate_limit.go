package middlewares

import (
	"context"
	"crypto/sha256"
	"encoding/hex"
	"math"
	"net/http"
	"strconv"
	"time"

	"amar_sheba/repo"
	"amar_sheba/util"
)

// Rule is one limit: at most Limit events per Window for each value
// (an email, an IP, a user id).
type Rule struct {
	Name   string
	Limit  int
	Window time.Duration
}

// Decision is the result of a check.
type Decision struct {
	Allowed    bool
	RetryAfter time.Duration
}

// Limiter applies Rules with counters stored in PostgreSQL.
type Limiter struct {
	Repo repo.RateLimitRepo
}

// key is "<rule>:<first 32 hex chars of SHA-256(value)>", so the database
// never holds an email or IP in clear text.
func key(rule Rule, value string) string {
	sum := sha256.Sum256([]byte(value))
	return rule.Name + ":" + hex.EncodeToString(sum[:16])
}

// Hit counts one event and allows it while the count is within the limit.
func (l *Limiter) Hit(ctx context.Context, rule Rule, value string) (Decision, error) {
	n, reset, err := l.Repo.Hit(ctx, key(rule, value), rule.Window)
	if err != nil {
		return Decision{}, err
	}
	return Decision{Allowed: n <= rule.Limit, RetryAfter: reset}, nil
}

// Check reports whether one more event would be allowed, without counting.
func (l *Limiter) Check(ctx context.Context, rule Rule, value string) (Decision, error) {
	n, reset, err := l.Repo.Count(ctx, key(rule, value), rule.Window)
	if err != nil {
		return Decision{}, err
	}
	return Decision{Allowed: n < rule.Limit, RetryAfter: reset}, nil
}

// Reset clears the counter for value.
func (l *Limiter) Reset(ctx context.Context, rule Rule, value string) error {
	return l.Repo.Reset(ctx, key(rule, value))
}

// SendRateLimited writes 429 RATE_LIMITED with Retry-After (whole seconds, at least 1).
func SendRateLimited(w http.ResponseWriter, d Decision, message string) {
	secs := int(math.Ceil(d.RetryAfter.Seconds()))
	if secs < 1 {
		secs = 1
	}
	w.Header().Set("Retry-After", strconv.Itoa(secs))
	util.SendError(w, http.StatusTooManyRequests, util.CodeRateLimited, message)
}

// PerIP limits a route by client IP: every request counts.
func (l *Limiter) PerIP(rule Rule, trustProxy bool, next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		ip := util.ClientIP(r, trustProxy)
		if ip == "" {
			next.ServeHTTP(w, r)
			return
		}
		d, err := l.Hit(r.Context(), rule, ip)
		if err != nil {
			util.SendServerError(w, "rate limit "+rule.Name, err)
			return
		}
		if !d.Allowed {
			SendRateLimited(w, d, "Too many requests, try again later")
			return
		}
		next.ServeHTTP(w, r)
	})
}

// PerUserOrIP limits a public route: signed-in callers by user id with
// userRule, guests by IP with guestRule.
func (l *Limiter) PerUserOrIP(userRule, guestRule Rule, trustProxy bool, next http.Handler) http.Handler {
	byUser := l.PerUser(userRule, next)
	byIP := l.PerIP(guestRule, trustProxy, next)
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if CurrentUser(r) != nil {
			byUser.ServeHTTP(w, r)
			return
		}
		byIP.ServeHTTP(w, r)
	})
}

// PerUser limits a route by signed-in user id (place it after RequireUser).
func (l *Limiter) PerUser(rule Rule, next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		u := CurrentUser(r)
		if u == nil {
			next.ServeHTTP(w, r)
			return
		}
		d, err := l.Hit(r.Context(), rule, u.ID)
		if err != nil {
			util.SendServerError(w, "rate limit "+rule.Name, err)
			return
		}
		if !d.Allowed {
			SendRateLimited(w, d, "Too many requests, try again later")
			return
		}
		next.ServeHTTP(w, r)
	})
}
