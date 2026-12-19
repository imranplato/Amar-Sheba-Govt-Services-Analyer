package attachments

import (
	"path/filepath"
	"strings"
	"unicode"

	"amar_sheba/util"
)

// maxDisplayName is the stored file name length (characters, extension included).
const maxDisplayName = 120

// baseName drops any folder part: `C:\x\a.pdf` and "../../a.pdf" become "a.pdf".
func baseName(name string) string {
	if i := strings.LastIndexAny(name, `/\`); i >= 0 {
		name = name[i+1:]
	}
	return name
}

// sanitizeFileName makes a display name safe to store and to put in a
// Content-Disposition header: no folders, no control, bidi or invisible
// characters, none of <>:"|?*, length-limited, and always ext at the end.
func sanitizeFileName(name, ext string) string {
	var b strings.Builder
	for _, r := range baseName(name) {
		switch {
		case r == unicode.ReplacementChar, !util.IsSafeText(string(r)), unicode.Is(unicode.Cf, r):
			continue
		case strings.ContainsRune(`<>:"|?*`, r):
			b.WriteRune('_')
		default:
			b.WriteRune(r)
		}
	}
	clean := strings.Join(strings.Fields(b.String()), " ")
	stem := strings.Trim(strings.TrimSuffix(clean, filepath.Ext(clean)), " .")
	if stem == "" {
		stem = "file"
	}
	if rs := []rune(stem); len(rs) > maxDisplayName-len(ext) {
		stem = string(rs[:maxDisplayName-len(ext)])
	}
	return stem + ext
}
