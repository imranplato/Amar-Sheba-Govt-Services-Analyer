package util

import (
	"net/mail"
	"strings"
	"unicode"
	"unicode/utf8"
)

// Field error codes shown next to form fields.
const (
	FieldRequired  = "required"
	FieldInvalid   = "invalid"
	FieldTooShort  = "too_short"
	FieldTooLong   = "too_long"
	FieldTooCommon = "too_common"
)

// Limits for account fields.
const (
	NameMaxLength     = 100
	EmailMaxLength    = 254
	PasswordMinLength = 10 // API_CONTRACT_SHOWCASE.md section 2 (the contract said 8)
	PasswordMaxLength = 128
)

// Fields maps a field name to its error code.
type Fields map[string]string

// Add records the first problem for a field.
func (f Fields) Add(field, code string) {
	if _, exists := f[field]; !exists {
		f[field] = code
	}
}

// Any reports whether a problem was recorded.
func (f Fields) Any() bool { return len(f) > 0 }

// CleanName trims and collapses runs of whitespace to one space.
func CleanName(s string) string {
	return strings.Join(strings.Fields(s), " ")
}

// ValidateName checks an already-cleaned name.
func ValidateName(name string) string {
	switch {
	case name == "":
		return FieldRequired
	case utf8.RuneCountInString(name) > NameMaxLength:
		return FieldTooLong
	case !IsSafeText(name):
		return FieldInvalid
	}
	return ""
}

// NormalizeEmail trims and lower-cases an address.
func NormalizeEmail(email string) string {
	return strings.ToLower(strings.TrimSpace(email))
}

// ValidateEmail checks an already-normalized address: a plain addr-spec
// (no display name), a dotted domain, at most 254 characters.
func ValidateEmail(email string) string {
	if email == "" {
		return FieldRequired
	}
	if len(email) > EmailMaxLength {
		return FieldTooLong
	}
	if !IsSafeText(email) {
		return FieldInvalid
	}
	addr, err := mail.ParseAddress(email)
	if err != nil || addr.Address != email || addr.Name != "" {
		return FieldInvalid
	}
	at := strings.LastIndexByte(email, '@')
	domain := email[at+1:]
	if at < 1 || !strings.Contains(domain, ".") || strings.HasPrefix(domain, ".") || strings.HasSuffix(domain, ".") {
		return FieldInvalid
	}
	return ""
}

// ValidatePassword enforces 10 to 128 characters and rejects very common
// passwords. The password itself is never trimmed or logged.
func ValidatePassword(password string) string {
	n := utf8.RuneCountInString(password)
	switch {
	case n == 0:
		return FieldRequired
	case n < PasswordMinLength:
		return FieldTooShort
	case n > PasswordMaxLength:
		return FieldTooLong
	case IsCommonPassword(password):
		return FieldTooCommon
	}
	return ""
}

// ValidateLang accepts "bn" or "en".
func ValidateLang(lang string) string {
	if lang != "bn" && lang != "en" {
		return FieldInvalid
	}
	return ""
}

// IsSafeText rejects control characters, bidi overrides and the BOM, which
// can disguise how a name or title looks.
func IsSafeText(s string) bool {
	if !utf8.ValidString(s) {
		return false
	}
	for _, r := range s {
		if unicode.IsControl(r) || isBidiControl(r) || r == 0xFEFF {
			return false
		}
	}
	return true
}

func isBidiControl(r rune) bool {
	return r == 0x061C || r == 0x200E || r == 0x200F ||
		(r >= 0x202A && r <= 0x202E) || (r >= 0x2066 && r <= 0x2069)
}
