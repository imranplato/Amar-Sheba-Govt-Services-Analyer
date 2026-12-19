// Package util holds small helpers shared by the handlers: JSON responses
// and the error shape, request decoding, validation, passwords, tokens,
// cookies and the client IP.
package util

import (
	"encoding/json"
	"log/slog"
	"net/http"
)

// Error codes (API_CONTRACT.md section 0).
const (
	CodeBadRequest         = "BAD_REQUEST"
	CodeUnauthenticated    = "UNAUTHENTICATED"
	CodeInvalidCredentials = "INVALID_CREDENTIALS"
	CodeForbidden          = "FORBIDDEN"
	CodeAccountSuspended   = "ACCOUNT_SUSPENDED"
	CodeNotFound           = "NOT_FOUND"
	CodeEmailTaken         = "EMAIL_TAKEN"
	CodePayloadTooLarge    = "PAYLOAD_TOO_LARGE"
	CodeUnsupportedMedia   = "UNSUPPORTED_MEDIA"
	CodeValidation         = "VALIDATION"
	CodeLimitReached       = "LIMIT_REACHED"
	CodeAttachmentsOff     = "ATTACHMENTS_DISABLED"
	CodeRateLimited        = "RATE_LIMITED"
	CodeServerError        = "SERVER_ERROR"
	CodeServiceUnavailable = "SERVICE_UNAVAILABLE"
)

// ErrorBody is the inside of every error response:
//
//	{ "error": { "code": "VALIDATION", "message": "...", "fields": { "email": "invalid" } } }
type ErrorBody struct {
	Code    string            `json:"code"`
	Message string            `json:"message"`
	Fields  map[string]string `json:"fields,omitempty"`
}

type errorEnvelope struct {
	Error ErrorBody `json:"error"`
}

// SendData writes data as JSON with the given status. There is no
// envelope: the body is the object itself (nil becomes "null").
func SendData(w http.ResponseWriter, status int, data any) {
	w.Header().Set("Content-Type", "application/json; charset=utf-8")
	w.WriteHeader(status)
	if err := json.NewEncoder(w).Encode(data); err != nil {
		slog.Error("SendData: encode failed", "error", err) // headers already sent
	}
}

// SendNoContent writes 204.
func SendNoContent(w http.ResponseWriter) {
	w.WriteHeader(http.StatusNoContent)
}

// SendError writes { "error": { code, message } }.
func SendError(w http.ResponseWriter, status int, code, message string) {
	SendData(w, status, errorEnvelope{Error: ErrorBody{Code: code, Message: message}})
}

// SendErrorFields writes an error that names the fields it is about, for
// example 415 with { "pdf": "not_pdf" }.
func SendErrorFields(w http.ResponseWriter, status int, code, message string, fields Fields) {
	SendData(w, status, errorEnvelope{Error: ErrorBody{Code: code, Message: message, Fields: fields}})
}

// SendValidationError writes 422 VALIDATION with per-field codes.
func SendValidationError(w http.ResponseWriter, message string, fields Fields) {
	SendData(w, http.StatusUnprocessableEntity, errorEnvelope{Error: ErrorBody{
		Code: CodeValidation, Message: message, Fields: fields,
	}})
}

// SendServerError logs the real error and sends a generic 500. `where` is
// a short label so the log says which handler failed.
func SendServerError(w http.ResponseWriter, where string, err error) {
	slog.Error("request failed", "where", where, "error", err)
	SendError(w, http.StatusInternalServerError, CodeServerError, "Something went wrong")
}
