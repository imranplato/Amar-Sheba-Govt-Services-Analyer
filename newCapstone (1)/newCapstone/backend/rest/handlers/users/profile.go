package users

import (
	"errors"
	"net/http"

	"amar_sheba/repo"
	"amar_sheba/rest/middlewares"
	"amar_sheba/util"
)

// updateProfileRequest: pointers tell "not sent" from "sent empty". Only
// name and lang; email and role can never be changed here.
type updateProfileRequest struct {
	Name *string `json:"name"`
	Lang *string `json:"lang"`
}

// UpdateProfile handles PATCH /api/auth/profile (user).
//
//	200 User | 401 | 422 VALIDATION
func (h *Handler) UpdateProfile(w http.ResponseWriter, r *http.Request) {
	current := middlewares.CurrentUser(r)

	var req updateProfileRequest
	if !util.DecodeJSON(w, r, &req) {
		return
	}

	var patch repo.ProfileUpdate
	fields := util.Fields{}
	if req.Name != nil {
		name := util.CleanName(*req.Name)
		if code := util.ValidateName(name); code != "" {
			fields.Add("name", code)
		}
		patch.Name = &name
	}
	if req.Lang != nil {
		if code := util.ValidateLang(*req.Lang); code != "" {
			fields.Add("lang", code)
		}
		patch.Lang = req.Lang
	}
	if fields.Any() {
		util.SendValidationError(w, "Invalid profile data", fields)
		return
	}

	user, err := h.users.UpdateProfile(r.Context(), current.ID, patch)
	if errors.Is(err, repo.ErrNotFound) {
		util.SendError(w, http.StatusUnauthorized, util.CodeUnauthenticated, "Please log in")
		return
	}
	if err != nil {
		util.SendServerError(w, "update profile", err)
		return
	}
	util.SendData(w, http.StatusOK, util.ToPublicUser(user))
}
