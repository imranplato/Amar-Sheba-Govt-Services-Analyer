package util

import (
	"strings"
	"unicode"

	"golang.org/x/text/unicode/norm"
)

// CleanQuestion prepares chat input (API_CONTRACT_SHOWCASE.md section 5):
// invalid UTF-8 is dropped, the text is NFC-normalized (so Bangla typed on
// different keyboards compares equal), control characters including null
// bytes become spaces, bidi overrides and the BOM are removed, and runs of
// spaces are collapsed. Newlines are kept as spaces too: the RAG takes
// one line.
func CleanQuestion(s string) string {
	s = strings.ToValidUTF8(s, "")
	s = norm.NFC.String(s)
	var b strings.Builder
	b.Grow(len(s))
	for _, r := range s {
		switch {
		case unicode.IsControl(r):
			b.WriteRune(' ')
		case isBidiControl(r) || r == 0xFEFF:
			// dropped
		default:
			b.WriteRune(r)
		}
	}
	return strings.Join(strings.Fields(b.String()), " ")
}

// ServiceIDs are the frontend's service ids, in its order.
var ServiceIDs = []string{"nid", "passport", "driving", "landtax", "gd", "ereturn", "edu"}

// IsServiceID reports whether id is one of ServiceIDs.
func IsServiceID(id string) bool {
	for _, s := range ServiceIDs {
		if s == id {
			return true
		}
	}
	return false
}
