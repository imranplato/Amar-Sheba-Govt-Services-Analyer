package util

import "regexp"

var uuidPattern = regexp.MustCompile(`^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$`)

// IsUUID reports whether s is a UUID in the usual 8-4-4-4-12 form. Path
// ids are checked with it first, so a malformed id is a 404, not a
// database error.
func IsUUID(s string) bool { return uuidPattern.MatchString(s) }
