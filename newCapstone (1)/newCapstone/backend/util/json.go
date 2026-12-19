package util

import (
	"encoding/json"
	"errors"
	"io"
	"mime"
	"net/http"
)

// MaxJSONBytes is the body limit for every JSON request.
const MaxJSONBytes = 1 << 20

// DecodeJSON reads one JSON value from the body into dst. It writes the
// error response itself and returns false when the request is unusable:
//
//	415 UNSUPPORTED_MEDIA  Content-Type is not application/json
//	413 PAYLOAD_TOO_LARGE  body over MaxJSONBytes
//	400 BAD_REQUEST        malformed JSON, or more than one value
//
// Fields not in dst are ignored, so a client sending "role" changes nothing.
func DecodeJSON(w http.ResponseWriter, r *http.Request, dst any) bool {
	mediaType, _, err := mime.ParseMediaType(r.Header.Get("Content-Type"))
	if err != nil || mediaType != "application/json" {
		SendError(w, http.StatusUnsupportedMediaType, CodeUnsupportedMedia, "Content-Type must be application/json")
		return false
	}

	r.Body = http.MaxBytesReader(w, r.Body, MaxJSONBytes)
	dec := json.NewDecoder(r.Body)
	if err := dec.Decode(dst); err != nil {
		var tooBig *http.MaxBytesError
		if errors.As(err, &tooBig) {
			SendError(w, http.StatusRequestEntityTooLarge, CodePayloadTooLarge, "Request body is too large")
			return false
		}
		SendError(w, http.StatusBadRequest, CodeBadRequest, "Malformed JSON")
		return false
	}
	var extra json.RawMessage
	if err := dec.Decode(&extra); !errors.Is(err, io.EOF) {
		SendError(w, http.StatusBadRequest, CodeBadRequest, "Body must be a single JSON value")
		return false
	}
	return true
}
