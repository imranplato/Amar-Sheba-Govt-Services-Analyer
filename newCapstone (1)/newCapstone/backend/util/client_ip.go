package util

import (
	"net"
	"net/http"
	"strings"
)

// ClientIP returns the caller's IP. X-Forwarded-For is used only when
// trustProxy is true (TRUST_PROXY), and then only its last entry, the one
// added by our own proxy; earlier entries can be faked by the client.
func ClientIP(r *http.Request, trustProxy bool) string {
	if trustProxy {
		if xff := r.Header.Get("X-Forwarded-For"); xff != "" {
			parts := strings.Split(xff, ",")
			if ip := net.ParseIP(strings.TrimSpace(parts[len(parts)-1])); ip != nil {
				return ip.String()
			}
		}
	}
	host, _, err := net.SplitHostPort(r.RemoteAddr)
	if err != nil {
		host = r.RemoteAddr
	}
	if ip := net.ParseIP(host); ip != nil {
		return ip.String()
	}
	return ""
}
