// Package conversations implements the signed-in user's chat history
// (API_CONTRACT.md section 3, limits from API_CONTRACT_SHOWCASE.md
// section 3). Every route is RequireUser, and every repository call passes
// the user id from the session, so another user's conversation is a 404,
// exactly like one that does not exist. Messages are part of a
// conversation: they are saved with PUT /api/conversations/{id}.
package conversations

import (
	"encoding/json"
	"errors"
	"net/http"
	"regexp"
	"time"

	"amar_sheba/repo"
	"amar_sheba/util"
)

// Limits (showcase values; the old backend's are in DECISIONS.md D3).
const (
	MaxConversations     = 200
	MaxMessages          = 200
	MaxMessageChars      = 20000   // characters of one message's JSON
	MaxUserMessageBytes  = 5 << 20 // all of a user's messages
	MaxMemoBytes         = 16 << 10
	MaxTitleLength       = 200
	DefaultTitle         = "Untitled"
	fieldNoUserMessage   = "no_user_message"
	fieldTooMany         = "too_many"
	conversationNotFound = "Conversation not found"
)

var idPattern = regexp.MustCompile(`^c_[A-Za-z0-9_-]{1,64}$`)

// Handler serves /api/conversations*.
type Handler struct {
	conversations repo.ConversationRepo
}

// NewHandler builds the chat-history handlers.
func NewHandler(conversations repo.ConversationRepo) *Handler {
	return &Handler{conversations: conversations}
}

// Conversation is the contract's Conversation. id is the client's c_...
// id; the internal UUID is never sent.
type Conversation struct {
	ID        string            `json:"id"`
	Title     string            `json:"title"`
	Memo      json.RawMessage   `json:"memo"`
	CreatedAt time.Time         `json:"createdAt"`
	UpdatedAt time.Time         `json:"updatedAt"`
	Messages  []json.RawMessage `json:"messages"`
}

func toConversation(c *repo.Conversation) Conversation {
	msgs := c.Messages
	if msgs == nil {
		msgs = []json.RawMessage{}
	}
	memo := c.Memo
	if len(memo) == 0 {
		memo = json.RawMessage(`{}`)
	}
	return Conversation{
		ID: c.ClientID, Title: c.Title, Memo: memo,
		CreatedAt: c.CreatedAt.UTC(), UpdatedAt: c.UpdatedAt.UTC(), Messages: msgs,
	}
}

func notFound(w http.ResponseWriter) {
	util.SendError(w, http.StatusNotFound, util.CodeNotFound, conversationNotFound)
}

func (h *Handler) reply(w http.ResponseWriter, where string, c *repo.Conversation, err error) {
	if errors.Is(err, repo.ErrNotFound) {
		notFound(w)
		return
	}
	if err != nil {
		util.SendServerError(w, where, err)
		return
	}
	util.SendData(w, http.StatusOK, toConversation(c))
}
