package db

import (
	"bytes"
	"context"
	"database/sql"
	"errors"
	"fmt"
	"io/fs"
	"regexp"
	"sort"
	"strconv"
	"strings"

	"github.com/jmoiron/sqlx"
)

// Migration is one numbered schema change with its undo.
type Migration struct {
	Version int
	Name    string
	Up      string
	Down    string
}

// migrationLockKey is the pg_advisory_lock key, so two servers starting at
// the same time never run migrations together. ("amar" in ASCII.)
const migrationLockKey int64 = 0x616d6172

var fileName = regexp.MustCompile(`^(\d{6})_([a-z0-9_]+)\.(up|down)\.sql$`)

// LoadMigrations reads NNNNNN_name.up.sql / .down.sql pairs from fsys and
// checks them: every up has a down with the same name, numbers start at 1
// with no gaps or duplicates, and no file is empty. Other files are ignored.
func LoadMigrations(fsys fs.FS) ([]Migration, error) {
	entries, err := fs.ReadDir(fsys, ".")
	if err != nil {
		return nil, fmt.Errorf("read migrations: %w", err)
	}

	byVersion := map[int]*Migration{}
	for _, e := range entries {
		if e.IsDir() || !strings.HasSuffix(e.Name(), ".sql") {
			continue
		}
		m := fileName.FindStringSubmatch(e.Name())
		if m == nil {
			return nil, fmt.Errorf("migration %q: name must look like 000001_create_users.up.sql", e.Name())
		}
		version, _ := strconv.Atoi(m[1])
		body, err := fs.ReadFile(fsys, e.Name())
		if err != nil {
			return nil, fmt.Errorf("read %s: %w", e.Name(), err)
		}
		if len(bytes.TrimSpace(body)) == 0 {
			return nil, fmt.Errorf("migration %s is empty", e.Name())
		}

		mig := byVersion[version]
		if mig == nil {
			mig = &Migration{Version: version, Name: m[2]}
			byVersion[version] = mig
		} else if mig.Name != m[2] {
			return nil, fmt.Errorf("migration %06d has two names: %q and %q", version, mig.Name, m[2])
		}
		if m[3] == "up" {
			mig.Up = string(body)
		} else {
			mig.Down = string(body)
		}
	}

	out := make([]Migration, 0, len(byVersion))
	for _, m := range byVersion {
		if m.Up == "" || m.Down == "" {
			return nil, fmt.Errorf("migration %06d_%s needs both .up.sql and .down.sql", m.Version, m.Name)
		}
		out = append(out, *m)
	}
	sort.Slice(out, func(i, j int) bool { return out[i].Version < out[j].Version })
	for i, m := range out {
		if m.Version != i+1 {
			return nil, fmt.Errorf("migrations must be numbered 000001, 000002, ... without gaps; found %06d at position %d", m.Version, i+1)
		}
	}
	return out, nil
}

// MigrateUp applies every migration that is not applied yet, in order.
// Each one runs in its own transaction together with its row in
// schema_migrations, so a failure leaves the database at the last good
// version. It returns the migrations it applied.
func MigrateUp(ctx context.Context, conn *sqlx.DB, fsys fs.FS) ([]Migration, error) {
	all, err := LoadMigrations(fsys)
	if err != nil {
		return nil, err
	}
	var done []Migration
	err = withLock(ctx, conn, func(c *sqlx.Conn) error {
		current, err := currentVersion(ctx, c, len(all))
		if err != nil {
			return err
		}
		for _, m := range all[current:] {
			if err := apply(ctx, c, m.Up, func(tx *sqlx.Tx) error {
				_, err := tx.ExecContext(ctx, `INSERT INTO schema_migrations (version, name) VALUES ($1, $2)`, m.Version, m.Name)
				return err
			}); err != nil {
				return fmt.Errorf("migration %06d_%s up: %w", m.Version, m.Name, err)
			}
			done = append(done, m)
		}
		return nil
	})
	return done, err
}

// MigrateDown reverts the last `steps` applied migrations, newest first.
// It returns the migrations it reverted. Used by tests and by hand; the
// server never calls it.
func MigrateDown(ctx context.Context, conn *sqlx.DB, fsys fs.FS, steps int) ([]Migration, error) {
	if steps < 1 {
		return nil, errors.New("steps must be at least 1")
	}
	all, err := LoadMigrations(fsys)
	if err != nil {
		return nil, err
	}
	var done []Migration
	err = withLock(ctx, conn, func(c *sqlx.Conn) error {
		current, err := currentVersion(ctx, c, len(all))
		if err != nil {
			return err
		}
		for v := current; v > 0 && len(done) < steps; v-- {
			m := all[v-1]
			if err := apply(ctx, c, m.Down, func(tx *sqlx.Tx) error {
				_, err := tx.ExecContext(ctx, `DELETE FROM schema_migrations WHERE version = $1`, m.Version)
				return err
			}); err != nil {
				return fmt.Errorf("migration %06d_%s down: %w", m.Version, m.Name, err)
			}
			done = append(done, m)
		}
		return nil
	})
	return done, err
}

// withLock runs fn on one dedicated connection holding the advisory lock.
func withLock(ctx context.Context, conn *sqlx.DB, fn func(*sqlx.Conn) error) (err error) {
	c, err := conn.Connx(ctx)
	if err != nil {
		return fmt.Errorf("migrations: get connection: %w", err)
	}
	defer c.Close()

	if _, err := c.ExecContext(ctx, `SELECT pg_advisory_lock($1)`, migrationLockKey); err != nil {
		return fmt.Errorf("migrations: lock: %w", err)
	}
	defer func() {
		// Unlock even if ctx was cancelled; closing the connection would
		// also release it, but only when the pool drops the connection.
		if _, uerr := c.ExecContext(context.Background(), `SELECT pg_advisory_unlock($1)`, migrationLockKey); uerr != nil && err == nil {
			err = fmt.Errorf("migrations: unlock: %w", uerr)
		}
	}()

	if _, err := c.ExecContext(ctx, `CREATE TABLE IF NOT EXISTS schema_migrations (
		version    integer     PRIMARY KEY,
		name       text        NOT NULL,
		applied_at timestamptz NOT NULL DEFAULT now()
	)`); err != nil {
		return fmt.Errorf("migrations: create schema_migrations: %w", err)
	}
	return fn(c)
}

// currentVersion returns how many migrations are applied, after checking
// that they are exactly 1..n and that this binary knows all of them.
func currentVersion(ctx context.Context, c *sqlx.Conn, known int) (int, error) {
	var versions []int
	if err := c.SelectContext(ctx, &versions, `SELECT version FROM schema_migrations ORDER BY version`); err != nil {
		return 0, fmt.Errorf("migrations: read schema_migrations: %w", err)
	}
	for i, v := range versions {
		if v != i+1 {
			return 0, fmt.Errorf("schema_migrations is inconsistent: expected version %d, found %d", i+1, v)
		}
	}
	if len(versions) > known {
		return 0, fmt.Errorf("the database is at version %d but this program only knows %d migrations; run a newer build", len(versions), known)
	}
	return len(versions), nil
}

// apply runs one migration script and its bookkeeping in one transaction.
// The script has no parameters, so pgx sends it with the simple protocol,
// which allows several statements in one string.
func apply(ctx context.Context, c *sqlx.Conn, script string, record func(*sqlx.Tx) error) error {
	tx, err := c.BeginTxx(ctx, &sql.TxOptions{})
	if err != nil {
		return err
	}
	defer tx.Rollback() //nolint:errcheck // no-op after Commit

	if _, err := tx.ExecContext(ctx, script); err != nil {
		return err
	}
	if err := record(tx); err != nil {
		return err
	}
	return tx.Commit()
}
