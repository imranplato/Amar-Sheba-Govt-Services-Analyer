package conversations

import (
	"net/http"

	"amar_sheba/rest/middlewares"
	"amar_sheba/util"
)

// List handles GET /api/conversations: 200 [Conversation, ...], all of
// the user's conversations with their messages, newest updatedAt first.
func (h *Handler) List(w http.ResponseWriter, r *http.Request) {
	list, err := h.conversations.List(r.Context(), middlewares.CurrentUser(r).ID)
	if err != nil {
		util.SendServerError(w, "list conversations", err)
		return
	}
	out := make([]Conversation, len(list))
	for i := range list {
		out[i] = toConversation(&list[i])
	}
	util.SendData(w, http.StatusOK, out)
}
