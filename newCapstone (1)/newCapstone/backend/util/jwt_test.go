package util

import (
	"testing"
	"time"

	"github.com/golang-jwt/jwt/v5"
)

var testSecret = []byte("test-secret-0123456789abcdef0123456789")

const testIssuer = "amar-sheba"

func TestJWTRoundTrip(t *testing.T) {
	raw, err := NewJWT(testSecret, testIssuer, "user-1", time.Minute)
	if err != nil {
		t.Fatalf("NewJWT: %v", err)
	}
	c, err := ParseJWT(raw, testSecret, testIssuer)
	if err != nil {
		t.Fatalf("ParseJWT: %v", err)
	}
	if c.Subject != "user-1" || c.ID == "" {
		t.Errorf("claims = %+v", c)
	}
}

func TestJWTUniqueIDs(t *testing.T) {
	a, _ := NewJWT(testSecret, testIssuer, "u", time.Minute)
	b, _ := NewJWT(testSecret, testIssuer, "u", time.Minute)
	ca, _ := ParseJWT(a, testSecret, testIssuer)
	cb, _ := ParseJWT(b, testSecret, testIssuer)
	if ca == nil || cb == nil || ca.ID == cb.ID {
		t.Fatal("expected distinct token IDs")
	}
}

func TestJWTRejected(t *testing.T) {
	good, _ := NewJWT(testSecret, testIssuer, "u", time.Minute)
	expired, _ := NewJWT(testSecret, testIssuer, "u", -time.Minute)
	noSubject, _ := NewJWT(testSecret, testIssuer, "", time.Minute)

	sign := func(m jwt.SigningMethod, key any, claims jwt.Claims) string {
		s, err := jwt.NewWithClaims(m, claims).SignedString(key)
		if err != nil {
			t.Fatalf("sign: %v", err)
		}
		return s
	}
	base := func() jwt.RegisteredClaims {
		now := time.Now()
		return jwt.RegisteredClaims{
			Subject:   "u",
			Issuer:    testIssuer,
			Audience:  jwt.ClaimStrings{jwtAudience},
			ExpiresAt: jwt.NewNumericDate(now.Add(time.Minute)),
		}
	}
	noExp := base()
	noExp.ExpiresAt = nil
	wrongAud := base()
	wrongAud.Audience = jwt.ClaimStrings{"someone-else"}

	cases := map[string]struct {
		raw    string
		secret []byte
		issuer string
	}{
		"wrong secret":   {good, []byte("another-secret-0123456789abcdef012345"), testIssuer},
		"wrong issuer":   {good, testSecret, "evil"},
		"expired":        {expired, testSecret, testIssuer},
		"empty subject":  {noSubject, testSecret, testIssuer},
		"tampered":       {good[:len(good)-2] + "xx", testSecret, testIssuer},
		"garbage":        {"not.a.jwt", testSecret, testIssuer},
		"empty":          {"", testSecret, testIssuer},
		"alg none":       {sign(jwt.SigningMethodNone, jwt.UnsafeAllowNoneSignatureType, base()), testSecret, testIssuer},
		"alg HS512":      {sign(jwt.SigningMethodHS512, testSecret, base()), testSecret, testIssuer},
		"no expiry":      {sign(jwt.SigningMethodHS256, testSecret, noExp), testSecret, testIssuer},
		"wrong audience": {sign(jwt.SigningMethodHS256, testSecret, wrongAud), testSecret, testIssuer},
	}
	for name, tc := range cases {
		t.Run(name, func(t *testing.T) {
			c, err := ParseJWT(tc.raw, tc.secret, tc.issuer)
			if err != ErrInvalidJWT || c != nil {
				t.Fatalf("got claims=%v err=%v, want ErrInvalidJWT", c, err)
			}
		})
	}
}
