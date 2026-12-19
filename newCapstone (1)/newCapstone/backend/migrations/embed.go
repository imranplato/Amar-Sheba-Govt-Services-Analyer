// Package migrations embeds the SQL migration files into the binary, so
// the server needs no migrations folder at run time.
//
// Files come in pairs, NNNNNN_name.up.sql and NNNNNN_name.down.sql,
// numbered from 000001 without gaps. Never edit a migration that has been
// applied anywhere; add a new one instead.
package migrations

import "embed"

// FS holds every *.sql file in this folder.
//
//go:embed *.sql
var FS embed.FS
