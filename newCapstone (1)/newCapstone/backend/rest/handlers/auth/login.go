package auth

import (
	"errors"
	"log/slog"
	"net/http"
	"unicode/utf8"

	"amar_sheba/repo"
	"amar_sheba/rest/middlewares"
	"amar_sheba/util"
)

type loginRequest struct {
	Email    string `json:"email"`
	Password string `json:"password"`
}

// Login handles POST /api/auth/login (public).
//
//	200 User + token (JWT) | 401 INVALID_CREDENTIALS |
//	403 ACCOUNT_SUSPENDED | 422 VALIDATION (empty fields) | 429 RATE_LIMITED
//
// Unknown email and wrong password give the SAME answer after the same
// amount of hashing, so the endpoint does not reveal who has an account.
// Admins log in here too.
func (h *Handler) Login(w http.ResponseWriter, r *http.Request) {
	var req loginRequest
	if !util.DecodeJSON(w, r, &req) {
		return
	}
	email := util.NormalizeEmail(req.Email)

	fields := util.Fields{}
	if email == "" {
		fields.Add("email", util.FieldRequired)
	}
	if req.Password == "" {
		fields.Add("password", util.FieldRequired)
	}
	if fields.Any() {
		util.SendValidationError(w, "Email and password are required", fields)
		return
	}

	ip := util.ClientIP(r, h.cnf.TrustProxy)
	checks := []struct {
		rule  middlewares.Rule
		value string
	}{{LoginPerAccount, email}, {LoginPerIP, ip}}
	for _, c := range checks {
		if c.value == "" {
			continue
		}
		d, err := h.limits.Check(r.Context(), c.rule, c.value)
		if err != nil {
			util.SendServerError(w, "login: rate limit", err)
			return
		}
		if !d.Allowed {
			middlewares.SendRateLimited(w, d, "Too many failed logins, try again later")
			return
		}
	}

	user, err := h.users.GetByEmail(r.Context(), email)
	if err != nil && !errors.Is(err, repo.ErrNotFound) {
		util.SendServerError(w, "login: find user", err)
		return
	}
	ok := false
	if user == nil || utf8.RuneCountInString(req.Password) > util.PasswordMaxLength {
		util.EqualizeTiming(req.Password)
	} else {
		ok = util.VerifyPassword(req.Password, user.PasswordHash)
	}
	if !ok {
		for _, c := range checks {
			if c.value == "" {
				continue
			}
			if _, err := h.limits.Hit(r.Context(), c.rule, c.value); err != nil {
				slog.Error("login: count failed attempt", "rule", c.rule.Name, "error", err)
			}
		}
		util.SendError(w, http.StatusUnauthorized, util.CodeInvalidCredentials, "Wrong email or password")
		return
	}
	// Clear the account's count (not the IP's: one right password must not
	// reset an attacker's budget for other accounts).
	if err := h.limits.Reset(r.Context(), LoginPerAccount, email); err != nil {
		slog.Warn("login: reset account counter", "error", err)
	}

	// Only after the right password, so this does not leak either.
	if user.Status != repo.StatusActive {
		util.SendError(w, http.StatusForbidden, util.CodeAccountSuspended, "This account is suspended")
		return
	}

	if err := h.sessions.DeleteStale(r.Context(), user.ID, h.cnf.SessionIdleTimeout); err != nil {
		slog.Warn("login: delete stale sessions", "error", err) // housekeeping only
	}
	token, err := h.startSession(r, user)
	if err != nil {
		util.SendServerError(w, "login: start session", err)
		return
	}
	if err := h.users.RecordLogin(r.Context(), user.ID); err != nil {
		slog.Warn("login: record last login", "error", err)
	}
	util.SendData(w, http.StatusOK, authResponse{PublicUser: util.ToPublicUser(user), Token: token})
}
