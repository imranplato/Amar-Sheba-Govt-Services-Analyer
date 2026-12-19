package util

import (
	"errors"
	"time"

	"github.com/golang-jwt/jwt/v5"
)

// jwtAudience is the only audience this backend issues tokens for and accepts.
const jwtAudience = "amar-sheba-web"

// ErrInvalidJWT is the single error for any bad token, so callers never
// learn (or leak) why a token was rejected.
var ErrInvalidJWT = errors.New("invalid token")

// NewJWT signs an HS256 token for userID that expires after ttl. Each token
// gets a random ID (jti) so it can be revoked individually.
func NewJWT(secret []byte, issuer, userID string, ttl time.Duration) (string, error) {
	id, err := NewToken()
	if err != nil {
		return "", err
	}
	now := time.Now()
	claims := jwt.RegisteredClaims{
		Subject:   userID,
		Issuer:    issuer,
		Audience:  jwt.ClaimStrings{jwtAudience},
		IssuedAt:  jwt.NewNumericDate(now),
		NotBefore: jwt.NewNumericDate(now),
		ExpiresAt: jwt.NewNumericDate(now.Add(ttl)),
		ID:        id,
	}
	return jwt.NewWithClaims(jwt.SigningMethodHS256, claims).SignedString(secret)
}

// ParseJWT verifies raw and returns its claims. It accepts only HS256 tokens
// with the expected issuer and audience, a set expiry and a subject.
func ParseJWT(raw string, secret []byte, issuer string) (*jwt.RegisteredClaims, error) {
	claims := &jwt.RegisteredClaims{}
	tok, err := jwt.ParseWithClaims(raw, claims,
		func(*jwt.Token) (any, error) { return secret, nil },
		jwt.WithValidMethods([]string{"HS256"}),
		jwt.WithIssuer(issuer),
		jwt.WithAudience(jwtAudience),
		jwt.WithExpirationRequired(),
		jwt.WithLeeway(5*time.Second),
	)
	if err != nil || !tok.Valid || claims.Subject == "" {
		return nil, ErrInvalidJWT
	}
	return claims, nil
}
