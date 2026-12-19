package conversations

import (
	"bytes"
	"encoding/json"
	"unicode/utf8"

	"amar_sheba/util"
)

// cleanTitle trims and collapses spaces. FieldRequired means blank.
func cleanTitle(s string) (string, string) {
	t := util.CleanName(s)
	switch {
	case t == "":
		return "", util.FieldRequired
	case utf8.RuneCountInString(t) > MaxTitleLength:
		return "", util.FieldTooLong
	case !util.IsSafeText(t):
		return "", util.FieldInvalid
	}
	return t, ""
}

func isJSONObject(raw json.RawMessage) bool {
	t := bytes.TrimLeft(raw, " \t\r\n")
	return len(t) > 0 && t[0] == '{'
}

// checkMessages validates the message list just enough to store it
// safely: 1 to 200 JSON objects, each with "from" "user" or "bot" and at
// most 20,000 characters, and at least one user message. Everything else
// in a message is stored and returned as sent.
func checkMessages(msgs []json.RawMessage) string {
	if len(msgs) == 0 {
		return util.FieldRequired
	}
	if len(msgs) > MaxMessages {
		return fieldTooMany
	}
	hasUser := false
	for _, m := range msgs {
		if !isJSONObject(m) {
			return util.FieldInvalid
		}
		if utf8.RuneCount(m) > MaxMessageChars {
			return util.FieldTooLong
		}
		var head struct {
			From string `json:"from"`
		}
		if err := json.Unmarshal(m, &head); err != nil {
			return util.FieldInvalid
		}
		switch head.From {
		case "user":
			hasUser = true
		case "bot":
		default:
			return util.FieldInvalid
		}
	}
	if !hasUser {
		return fieldNoUserMessage
	}
	return ""
}
