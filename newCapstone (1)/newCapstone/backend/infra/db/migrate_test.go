package db

import (
	"context"
	"os"
	"strings"
	"testing"
	"testing/fstest"

	"amar_sheba/migrations"
)

func file(s string) *fstest.MapFile { return &fstest.MapFile{Data: []byte(s)} }

func TestEmbeddedMigrationsLoad(t *testing.T) {
	all, err := LoadMigrations(migrations.FS)
	if err != nil {
		t.Fatalf("load: %v", err)
	}
	want := []string{
		"create_users", "create_sessions", "create_conversations", "create_messages",
		"create_announcements", "create_attachments", "create_audit_logs", "create_rate_limits",
	}
	if len(all) != len(want) {
		t.Fatalf("got %d migrations, want %d", len(all), len(want))
	}
	for i, m := range all {
		if m.Version != i+1 || m.Name != want[i] {
			t.Errorf("migration %d = %06d_%s, want %06d_%s", i, m.Version, m.Name, i+1, want[i])
		}
		if !strings.Contains(m.Down, "DROP TABLE") {
			t.Errorf("%s down does not drop its table", m.Name)
		}
	}
}

func TestLoadMigrationsRejectsBadSets(t *testing.T) {
	cases := map[string]fstest.MapFS{
		"missing down": {
			"000001_a.up.sql": file("SELECT 1;"),
		},
		"gap": {
			"000001_a.up.sql": file("SELECT 1;"), "000001_a.down.sql": file("SELECT 1;"),
			"000003_c.up.sql": file("SELECT 1;"), "000003_c.down.sql": file("SELECT 1;"),
		},
		"does not start at 1": {
			"000002_b.up.sql": file("SELECT 1;"), "000002_b.down.sql": file("SELECT 1;"),
		},
		"two names for one version": {
			"000001_a.up.sql": file("SELECT 1;"), "000001_b.down.sql": file("SELECT 1;"),
		},
		"bad file name": {
			"1_a.up.sql": file("SELECT 1;"),
		},
		"empty file": {
			"000001_a.up.sql": file("  \n"), "000001_a.down.sql": file("SELECT 1;"),
		},
	}
	for name, fsys := range cases {
		t.Run(name, func(t *testing.T) {
			if _, err := LoadMigrations(fsys); err == nil {
				t.Fatal("expected an error")
			}
		})
	}
}

func TestLoadMigrationsIgnoresOtherFiles(t *testing.T) {
	all, err := LoadMigrations(fstest.MapFS{
		"000001_a.up.sql": file("SELECT 1;"), "000001_a.down.sql": file("SELECT 1;"),
		"embed.go": file("package migrations"), "README.md": file("notes"),
	})
	if err != nil || len(all) != 1 {
		t.Fatalf("got %v, %v", all, err)
	}
}

// TestMigrateUpDownUp runs only when TEST_DATABASE_URL points at a
// THROWAWAY database: it drops every table. It is never read from .env.
func TestMigrateUpDownUp(t *testing.T) {
	url := os.Getenv("TEST_DATABASE_URL")
	if url == "" {
		t.Skip("TEST_DATABASE_URL not set (it must be a throwaway database)")
	}
	ctx := context.Background()
	conn, err := Connect(ctx, url)
	if err != nil {
		t.Fatalf("connect: %v", err)
	}
	t.Cleanup(func() { _ = Close() })

	if _, err := MigrateUp(ctx, conn, migrations.FS); err != nil {
		t.Fatalf("up: %v", err)
	}
	again, err := MigrateUp(ctx, conn, migrations.FS)
	if err != nil || len(again) != 0 {
		t.Fatalf("second up should do nothing: %v, %v", again, err)
	}
	down, err := MigrateDown(ctx, conn, migrations.FS, 8)
	if err != nil || len(down) != 8 {
		t.Fatalf("down: %d reverted, %v", len(down), err)
	}
	var tables int
	if err := conn.GetContext(ctx, &tables, `SELECT count(*) FROM information_schema.tables
		WHERE table_schema = 'public' AND table_name <> 'schema_migrations'`); err != nil || tables != 0 {
		t.Fatalf("tables left after down: %d, %v", tables, err)
	}
	up, err := MigrateUp(ctx, conn, migrations.FS)
	if err != nil || len(up) != 8 {
		t.Fatalf("up again: %d applied, %v", len(up), err)
	}
}
