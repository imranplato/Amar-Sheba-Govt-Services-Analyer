package attachments

import (
	"net/http"
	"net/url"
	"strings"

	"amar_sheba/util"
)

// contentDisposition builds
//
//	inline; filename="notice.pdf"; filename*=UTF-8''%E0%A6%A8.pdf
//
// filename= is an ASCII fallback; filename* carries the real (possibly
// Bangla) name, percent-encoded so nothing can break out of the header.
func contentDisposition(kind, name string) string {
	ascii := strings.Map(func(r rune) rune {
		if r < 0x20 || r > 0x7e || r == '"' || r == '\\' || r == '%' || r == ';' {
			return '_'
		}
		return r
	}, name)
	return kind + `; filename="` + ascii + `"; filename*=UTF-8''` + url.PathEscape(name)
}

func fileNotFound(w http.ResponseWriter) {
	util.SendError(w, http.StatusNotFound, util.CodeNotFound, "File not found")
}
