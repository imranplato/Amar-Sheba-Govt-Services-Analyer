// Package db owns the PostgreSQL connection pool and the migration runner.
package db

import (
	"context"
	"fmt"
	"sync"
	"time"

	_ "github.com/jackc/pgx/v5/stdlib" // registers the "pgx" database/sql driver
	"github.com/jmoiron/sqlx"
)

// Pool settings for one laptop and a handful of users. PostgreSQL's default
// max_connections is 100, so this leaves plenty for pgAdmin and the RAG.
const (
	maxOpenConns    = 10
	maxIdleConns    = 5
	connMaxLifetime = 30 * time.Minute
	connMaxIdleTime = 5 * time.Minute
	pingTimeout     = 5 * time.Second
)

var (
	connectOnce sync.Once
	closeOnce   sync.Once
	instance    *sqlx.DB
	connectErr  error
)

// Connect opens the pool on the first call, checks it with PingContext and
// returns the same *sqlx.DB on every later call (singleton). If the first
// attempt fails, every later call returns that same error: the server is
// expected to exit and be restarted, not to retry in a loop.
//
// The error never contains the password: pgx redacts it.
func Connect(ctx context.Context, databaseURL string) (*sqlx.DB, error) {
	connectOnce.Do(func() {
		instance, connectErr = open(ctx, databaseURL)
	})
	return instance, connectErr
}

func open(ctx context.Context, databaseURL string) (*sqlx.DB, error) {
	conn, err := sqlx.Open("pgx", databaseURL)
	if err != nil {
		return nil, fmt.Errorf("open database: %w", err)
	}
	conn.SetMaxOpenConns(maxOpenConns)
	conn.SetMaxIdleConns(maxIdleConns)
	conn.SetConnMaxLifetime(connMaxLifetime)
	conn.SetConnMaxIdleTime(connMaxIdleTime)

	pingCtx, cancel := context.WithTimeout(ctx, pingTimeout)
	defer cancel()
	if err := conn.PingContext(pingCtx); err != nil {
		_ = conn.Close()
		return nil, fmt.Errorf("connect to PostgreSQL: %w", err)
	}
	return conn, nil
}

// Close closes the pool once. It waits for queries that are running to
// finish. Safe to call more than once, and before Connect.
func Close() error {
	var err error
	closeOnce.Do(func() {
		if instance != nil {
			err = instance.Close()
		}
	})
	return err
}
