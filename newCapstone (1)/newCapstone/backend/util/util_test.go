package util

import (
	"net/http/httptest"
	"strings"
	"testing"
)

func TestHashAndVerifyPassword(t *testing.T) {
	h, err := HashPassword("correct-horse-battery")
	if err != nil {
		t.Fatal(err)
	}
	if !strings.HasPrefix(h, "$argon2id$v=19$m=19456,t=2,p=1$") {
		t.Errorf("hash format = %s", h)
	}
	if !VerifyPassword("correct-horse-battery", h) {
		t.Error("right password rejected")
	}
	if VerifyPassword("correct-horse-batterY", h) {
		t.Error("wrong password accepted")
	}
	h2, _ := HashPassword("correct-horse-battery")
	if h == h2 {
		t.Error("two hashes of the same password are equal (salt missing)")
	}
}

func TestVerifyRejectsMalformedOrDangerousHashes(t *testing.T) {
	good, _ := HashPassword("correct-horse-battery")
	parts := strings.Split(good, "$")
	for name, h := range map[string]string{
		"empty":       "",
		"bcrypt":      "$2a$10$abcdefghijklmnopqrstuv",
		"argon2i":     strings.Replace(good, "argon2id", "argon2i", 1),
		"huge memory": "$argon2id$v=19$m=4194304,t=2,p=1$" + parts[4] + "$" + parts[5],
		"huge time":   "$argon2id$v=19$m=19456,t=1000,p=1$" + parts[4] + "$" + parts[5],
		"bad salt":    "$argon2id$v=19$m=19456,t=2,p=1$!!!$" + parts[5],
	} {
		if VerifyPassword("correct-horse-battery", h) {
			t.Errorf("%s: accepted", name)
		}
	}
}

func TestValidatePassword(t *testing.T) {
	for pw, want := range map[string]string{
		"":                       FieldRequired,
		"short-pw9":              FieldTooShort,
		"ten-chars!":             "",
		"১২৩৪৫৬৭৮৯০ক":            "", // Bangla counts characters, not bytes
		strings.Repeat("x", 129): FieldTooLong,
		"QWERTYUIOP":             FieldTooCommon,
		"1234567890":             FieldTooCommon,
		"aaaaaaaaaaaa":           FieldTooCommon,
		"correct-horse-battery":  "",
	} {
		if got := ValidatePassword(pw); got != want {
			t.Errorf("ValidatePassword(%q) = %q, want %q", pw, got, want)
		}
	}
}

func TestValidateEmail(t *testing.T) {
	for email, want := range map[string]string{
		"a@example.com":                    "",
		"first.last@sub.example.bd":        "",
		"":                                 FieldRequired,
		"no-at-sign":                       FieldInvalid,
		"a@localhost":                      FieldInvalid,
		"a@.example.com":                   FieldInvalid,
		"a b@example.com":                  FieldInvalid,
		"name <a@example.com>":             FieldInvalid,
		strings.Repeat("a", 250) + "@x.co": FieldTooLong,
	} {
		if got := ValidateEmail(NormalizeEmail(email)); got != want {
			t.Errorf("ValidateEmail(%q) = %q, want %q", email, got, want)
		}
	}
}

func TestCleanAndValidateName(t *testing.T) {
	if got := CleanName("  রহিম \t  উদ্দিন  "); got != "রহিম উদ্দিন" {
		t.Errorf("CleanName = %q", got)
	}
	for name, want := range map[string]string{
		"Rahim":                                "",
		"":                                     FieldRequired,
		strings.Repeat("ক", 101):               FieldTooLong,
		"evil" + string(rune(0x202E)) + "eman": FieldInvalid, // right-to-left override
		"nul\x00byte":                          FieldInvalid,
	} {
		if got := ValidateName(name); got != want {
			t.Errorf("ValidateName(%q) = %q, want %q", name, got, want)
		}
	}
}

func TestTokens(t *testing.T) {
	a, _ := NewToken()
	b, _ := NewToken()
	if a == b || len(a) != 43 {
		t.Fatalf("tokens %q %q", a, b)
	}
	if len(HashToken(a)) != 32 || string(HashToken(a)) == string(HashToken(b)) {
		t.Error("HashToken")
	}
}

func TestClientIP(t *testing.T) {
	r := httptest.NewRequest("GET", "/", nil)
	r.RemoteAddr = "127.0.0.1:54321"
	r.Header.Set("X-Forwarded-For", "6.6.6.6, 10.0.0.9")
	if got := ClientIP(r, false); got != "127.0.0.1" {
		t.Errorf("without TRUST_PROXY = %q (must ignore X-Forwarded-For)", got)
	}
	if got := ClientIP(r, true); got != "10.0.0.9" {
		t.Errorf("with TRUST_PROXY = %q (must take the last entry)", got)
	}
}

func TestCleanQuestion(t *testing.T) {
	rlo := string(rune(0x202E))
	bom := string(rune(0xFEFF))
	for in, want := range map[string]string{
		"  NID card fee koto  ":     "NID card fee koto",
		"line one\nline two\r\n":    "line one line two",
		"nul\x00byte":               "nul byte",
		"a" + rlo + "b" + bom + "c": "abc",
		"bad utf8 \xff\xfe here":    "bad utf8 here",
		"\x00\x01":                  "",
		"ক্ষ":                       "ক্ষ", // Bangla conjunct stays intact
		"é":                        "é",   // NFC composes
	} {
		if got := CleanQuestion(in); got != want {
			t.Errorf("CleanQuestion(%q) = %q, want %q", in, got, want)
		}
	}
}
