// Package chat implements POST /api/ask: it validates the question and
// forwards it to the RAG service. It stores nothing: it has no access to
// the conversations or messages tables. Signed-in users save their chat
// with PUT /api/conversations/{id}; guests' chats are never stored.
package chat

import (
	"amar_sheba/infra/rag"
)

// Retry-After values for 503: a busy service frees up quickly; a broken
// one needs longer.
const (
	retryBusy    = 5
	retryFailure = 15
)

// Handler serves /api/ask.
type Handler struct {
	rag      *rag.Client
	maxChars int
}

// NewHandler builds the chat handler. maxChars is ASK_MAX_QUESTION_CHARS.
func NewHandler(client *rag.Client, maxChars int) *Handler {
	return &Handler{rag: client, maxChars: maxChars}
}
