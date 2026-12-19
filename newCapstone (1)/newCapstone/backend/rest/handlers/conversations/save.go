package conversations

import (
	"encoding/json"
	"errors"
	"net/http"
	"time"

	"amar_sheba/repo"
	"amar_sheba/rest/middlewares"
	"amar_sheba/util"
)

type saveRequest struct {
	Title     string            `json:"title"`
	CreatedAt *string           `json:"createdAt"`
	Memo      json.RawMessage   `json:"memo"`
	Messages  []json.RawMessage `json:"messages"`
}

// Save handles PUT /api/conversations/{id}, an idempotent upsert: the
// frontend sends the whole conversation after every bot reply. The first
// save creates it, later saves replace title, memo and messages; the
// first createdAt is kept and updatedAt becomes now.
//
//	200 Conversation | 401 | 422 VALIDATION | 422 LIMIT_REACHED
//
// Client ids are unique per user, so the same id from another user simply
// creates that user's own conversation; it never touches the first one.
func (h *Handler) Save(w http.ResponseWriter, r *http.Request) {
	id := r.PathValue("id")
	var req saveRequest
	if !util.DecodeJSON(w, r, &req) {
		return
	}

	fields := util.Fields{}
	if !idPattern.MatchString(id) {
		fields.Add("id", util.FieldInvalid)
	}
	title, code := cleanTitle(req.Title)
	if code == util.FieldRequired {
		title, code = DefaultTitle, ""
	}
	if code != "" {
		fields.Add("title", code)
	}
	memo := json.RawMessage(`{}`)
	if len(req.Memo) > 0 && string(req.Memo) != "null" {
		if len(req.Memo) > MaxMemoBytes {
			fields.Add("memo", util.FieldTooLong)
		} else if !isJSONObject(req.Memo) {
			fields.Add("memo", util.FieldInvalid)
		} else {
			memo = req.Memo
		}
	}
	if code := checkMessages(req.Messages); code != "" {
		fields.Add("messages", code)
	}
	var createdAt *time.Time
	if req.CreatedAt != nil && *req.CreatedAt != "" {
		t, err := time.Parse(time.RFC3339Nano, *req.CreatedAt)
		if err != nil {
			fields.Add("createdAt", util.FieldInvalid)
		} else {
			createdAt = &t
		}
	}
	if fields.Any() {
		util.SendValidationError(w, "Invalid conversation", fields)
		return
	}

	c, err := h.conversations.Save(r.Context(), middlewares.CurrentUser(r).ID, repo.SaveConversation{
		ClientID: id, Title: title, Memo: memo, CreatedAt: createdAt, Messages: req.Messages,
	}, repo.ConversationLimits{MaxConversations: MaxConversations, MaxMessageBytes: MaxUserMessageBytes})
	switch {
	case errors.Is(err, repo.ErrLimitReached):
		util.SendError(w, http.StatusUnprocessableEntity, util.CodeLimitReached,
			"You can keep at most 200 conversations. Delete one to start a new one.")
		return
	case errors.Is(err, repo.ErrQuotaExceeded):
		util.SendError(w, http.StatusUnprocessableEntity, util.CodeLimitReached,
			"Your saved chats are over the 5 MB limit. Delete some to save more.")
		return
	}
	h.reply(w, "save conversation", c, err)
}
