package auth

import (
	"errors"
	"net/http"

	"amar_sheba/repo"
	"amar_sheba/util"
)

// registerRequest lists the ONLY fields read. A "role" sent by the client
// is simply not decoded, so nobody can register as an admin.
type registerRequest struct {
	Name     string `json:"name"`
	Email    string `json:"email"`
	Password string `json:"password"`
	Lang     string `json:"lang"`
}

// Register handles POST /api/auth/register (public).
//
//	201 User + token (JWT) | 409 EMAIL_TAKEN | 422 VALIDATION
func (h *Handler) Register(w http.ResponseWriter, r *http.Request) {
	var req registerRequest
	if !util.DecodeJSON(w, r, &req) {
		return
	}

	name := util.CleanName(req.Name)
	email := util.NormalizeEmail(req.Email)
	lang := req.Lang
	if lang == "" {
		lang = "bn"
	}

	fields := util.Fields{}
	if code := util.ValidateName(name); code != "" {
		fields.Add("name", code)
	}
	if code := util.ValidateEmail(email); code != "" {
		fields.Add("email", code)
	}
	if code := util.ValidatePassword(req.Password); code != "" {
		fields.Add("password", code)
	}
	if code := util.ValidateLang(lang); code != "" {
		fields.Add("lang", code)
	}
	if fields.Any() {
		util.SendValidationError(w, "Invalid registration data", fields)
		return
	}

	hash, err := util.HashPassword(req.Password)
	if err != nil {
		util.SendServerError(w, "register: hash", err)
		return
	}
	user, err := h.users.Create(r.Context(), repo.NewUser{
		Name: name, Email: email, PasswordHash: hash, Lang: lang, Role: repo.RoleUser,
	})
	if errors.Is(err, repo.ErrEmailTaken) {
		util.SendError(w, http.StatusConflict, util.CodeEmailTaken, "Email already registered")
		return
	}
	if err != nil {
		util.SendServerError(w, "register: create user", err)
		return
	}

	token, err := h.startSession(r, user)
	if err != nil {
		util.SendServerError(w, "register: start session", err)
		return
	}
	util.SendData(w, http.StatusCreated, authResponse{PublicUser: util.ToPublicUser(user), Token: token})
}
