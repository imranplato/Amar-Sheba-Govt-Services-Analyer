package chat

import (
	"errors"
	"log/slog"
	"net/http"
	"strconv"
	"time"
	"unicode/utf8"

	"amar_sheba/infra/rag"
	"amar_sheba/rest/middlewares"
	"amar_sheba/util"
)

type askRequest struct {
	Question    string  `json:"question"`
	ServiceHint *string `json:"service_hint"`
}

// Ask handles POST /api/ask (public, optional session: D4).
//
//	200  the RAG's JSON, unchanged
//	415  not application/json (this also stops cross-site form posts)
//	422  VALIDATION (question blank or too long, unknown service_hint)
//	429  RATE_LIMITED (10/min per IP for guests, 30/min per user)
//	503  SERVICE_UNAVAILABLE + Retry-After (RAG down, busy, slow or broken)
//
// Logs only: request id, question length, language, service, abstained,
// duration, status, and whether the caller was a guest. Never the
// question or the answer.
func (h *Handler) Ask(w http.ResponseWriter, r *http.Request) {
	start := time.Now()
	var req askRequest
	if !util.DecodeJSON(w, r, &req) {
		return
	}

	question := util.CleanQuestion(req.Question)
	n := utf8.RuneCountInString(question)
	fields := util.Fields{}
	switch {
	case n == 0:
		fields.Add("question", util.FieldRequired)
	case n > h.maxChars:
		fields.Add("question", util.FieldTooLong)
	}
	// Validated but not forwarded: the RAG's /ask takes only "question".
	if req.ServiceHint != nil && !util.IsServiceID(*req.ServiceHint) {
		fields.Add("service_hint", util.FieldInvalid)
	}
	if fields.Any() {
		util.SendValidationError(w, "Invalid question", fields)
		return
	}

	guest := middlewares.CurrentUser(r) == nil
	answer, err := h.rag.Ask(r.Context(), question)
	status := http.StatusOK
	if err != nil {
		status = http.StatusServiceUnavailable
		retry := retryFailure
		if errors.Is(err, rag.ErrBusy) {
			retry = retryBusy
		}
		slog.Warn("ask failed", "request_id", middlewares.RequestID(r), "length", n, "guest", guest,
			"duration_ms", time.Since(start).Milliseconds(), "status", status, "error", err)
		w.Header().Set("Retry-After", strconv.Itoa(retry))
		util.SendError(w, status, util.CodeServiceUnavailable, "The assistant is not available right now, please try again")
		return
	}

	slog.Info("ask", "request_id", middlewares.RequestID(r), "length", n, "guest", guest,
		"language", answer.Language, "service", answer.Service, "abstained", answer.Abstained,
		"duration_ms", time.Since(start).Milliseconds(), "status", status)
	w.Header().Set("Content-Type", "application/json; charset=utf-8")
	w.WriteHeader(status)
	_, _ = w.Write(answer.Raw)
}
