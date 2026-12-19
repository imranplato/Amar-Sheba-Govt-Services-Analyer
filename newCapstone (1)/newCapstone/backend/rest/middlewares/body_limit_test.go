package middlewares_test

import (
	"net/http"
	"strings"
	"testing"

	"amar_sheba/internal/testkit"
	"amar_sheba/rest/middlewares"
	"amar_sheba/util"
)

func TestBodyLimit(t *testing.T) {
	_, b := testkit.NewApp(t)
	big := strings.Repeat("x", int(middlewares.DefaultBodyLimit)+1)
	res := b.Do("POST", "/auth/login", map[string]any{"email": big, "password": "x"})
	if res.Code != http.StatusRequestEntityTooLarge || res.ErrorCode(t) != util.CodePayloadTooLarge {
		t.Fatalf("status %d", res.Code)
	}
}
