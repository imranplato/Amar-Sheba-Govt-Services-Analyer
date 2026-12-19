package util

import (
	"io"
	"log/slog"
	"strings"
)

// sensitiveKeys: any log attribute whose key contains one of these is
// replaced with "[redacted]". A second line of defence: the code already
// never passes such values to the logger.
var sensitiveKeys = []string{
	"password", "passwd", "secret", "token", "cookie", "authorization",
	"csrf", "session", "question", "answer", "database_url",
}

// Redacted is what a sensitive value is replaced with.
const Redacted = "[redacted]"

// NewLogger returns the server's logger: text lines on w, with
// sensitive attributes redacted (also inside groups).
func NewLogger(w io.Writer) *slog.Logger {
	return slog.New(slog.NewTextHandler(w, &slog.HandlerOptions{
		Level:       slog.LevelInfo,
		ReplaceAttr: redactAttr,
	}))
}

func redactAttr(_ []string, a slog.Attr) slog.Attr {
	k := strings.ToLower(a.Key)
	for _, s := range sensitiveKeys {
		if strings.Contains(k, s) {
			return slog.String(a.Key, Redacted)
		}
	}
	return a
}
