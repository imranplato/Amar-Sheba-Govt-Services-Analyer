// Package cmd holds the program's entry point. Serve starts the HTTP API;
// the createadmin subcommand lives here too, as unexported functions.
package cmd

import (
	"bufio"
	"context"
	"errors"
	"fmt"
	"io"
	"log/slog"
	"os"
	"os/signal"
	"strings"
	"syscall"
	"time"

	"golang.org/x/term"

	"amar_sheba/config"
	"amar_sheba/infra/db"
	"amar_sheba/migrations"
	"amar_sheba/repo"
	"amar_sheba/rest"
	"amar_sheba/util"
)

const usage = `Usage:
  go run .               start the API server
  go run . createadmin   create an admin account (asks for the password)`

// Serve is the program entry point. With no arguments it loads the
// configuration, connects to PostgreSQL, applies pending migrations and
// runs the HTTP server until Ctrl+C (or SIGTERM), then shuts down and
// closes the pool. `createadmin` runs that subcommand instead. Any error
// exits with status 1; unknown arguments with status 2.
func Serve() {
	// Every log line goes through the redacting logger (util.NewLogger).
	slog.SetDefault(util.NewLogger(os.Stderr))

	args := os.Args[1:]
	switch {
	case len(args) == 0:
		if err := serve(); err != nil {
			slog.Error("server stopped", "error", err)
			os.Exit(1)
		}
	case len(args) == 1 && args[0] == "createadmin":
		if err := createAdmin(); err != nil {
			fmt.Fprintln(os.Stderr, "createadmin failed:", err)
			os.Exit(1)
		}
	default:
		fmt.Fprintln(os.Stderr, usage)
		os.Exit(2)
	}
}

// serve returns instead of exiting, so the deferred Close always runs.
func serve() error {
	cnf, err := config.Load()
	if err != nil {
		return fmt.Errorf("invalid configuration:\n%w", err)
	}

	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer stop()

	conn, err := db.Connect(ctx, cnf.DatabaseURL)
	if err != nil {
		return err
	}
	defer func() {
		if err := db.Close(); err != nil {
			slog.Error("closing the database pool", "error", err)
			return
		}
		slog.Info("database connection closed")
	}()
	slog.Info("Connected to PostgreSQL")

	applied, err := db.MigrateUp(ctx, conn, migrations.FS)
	for _, m := range applied {
		slog.Info("migration applied", "version", fmt.Sprintf("%06d", m.Version), "name", m.Name)
	}
	if err != nil {
		return err
	}
	if len(applied) == 0 {
		slog.Info("database schema is up to date")
	}

	repos := repo.New(conn)
	go cleanRateLimits(ctx, repos.RateLimits)
	return rest.NewServer(cnf, conn, repos).Start(ctx)
}

// rateLimitCleanup is how often finished rate-limit windows are deleted.
const rateLimitCleanup = 10 * time.Minute

// cleanRateLimits deletes finished rate-limit windows now and then every
// rateLimitCleanup, until ctx is cancelled.
func cleanRateLimits(ctx context.Context, rl repo.RateLimitRepo) {
	t := time.NewTicker(rateLimitCleanup)
	defer t.Stop()
	for {
		if n, err := rl.DeleteExpired(ctx); err != nil && ctx.Err() == nil {
			slog.Warn("rate limit cleanup", "error", err)
		} else if n > 0 {
			slog.Info("rate limit cleanup", "deleted", n)
		}
		select {
		case <-ctx.Done():
			return
		case <-t.C:
		}
	}
}

// createAdmin handles `go run . createadmin`: it asks for a name, email
// and password (typed hidden, twice) and creates an account with role
// admin. This is the only way an admin is ever created; the API never
// takes a role from the client.
func createAdmin() error {
	cnf, err := config.Load()
	if err != nil {
		return fmt.Errorf("invalid configuration:\n%w", err)
	}
	ctx := context.Background()
	conn, err := db.Connect(ctx, cnf.DatabaseURL)
	if err != nil {
		return err
	}
	defer db.Close()
	if _, err := db.MigrateUp(ctx, conn, migrations.FS); err != nil {
		return err
	}

	in := bufio.NewReader(os.Stdin)
	p := &prompter{in: in, out: os.Stdout, readSecret: secretReader(in, os.Stdout)}
	return runCreateAdmin(ctx, repo.NewUserRepo(conn), p)
}

// prompter asks questions; tests replace readSecret and the streams.
type prompter struct {
	in         *bufio.Reader
	out        io.Writer
	readSecret func(prompt string) (string, error)
}

func (p *prompter) ask(prompt string) (string, error) {
	fmt.Fprint(p.out, prompt)
	line, err := p.in.ReadString('\n')
	if err != nil && !(errors.Is(err, io.EOF) && line != "") {
		return "", fmt.Errorf("read input: %w", err)
	}
	return strings.TrimRight(line, "\r\n"), nil
}

// secretReader hides typing when stdin is a terminal. Piped input (for
// scripts) is read as a plain line, with a warning when it is visible.
func secretReader(in *bufio.Reader, out io.Writer) func(string) (string, error) {
	fd := int(os.Stdin.Fd())
	return func(prompt string) (string, error) {
		fmt.Fprint(out, prompt)
		if term.IsTerminal(fd) {
			b, err := term.ReadPassword(fd)
			fmt.Fprintln(out)
			if err != nil {
				return "", fmt.Errorf("read password: %w", err)
			}
			return string(b), nil
		}
		line, err := in.ReadString('\n')
		if err != nil && !(errors.Is(err, io.EOF) && line != "") {
			return "", fmt.Errorf("read password: %w", err)
		}
		return strings.TrimRight(line, "\r\n"), nil
	}
}

func runCreateAdmin(ctx context.Context, users repo.UserRepo, p *prompter) error {
	fmt.Fprintln(p.out, "Create an admin account for Amar Sheba.")

	rawName, err := p.ask("Name: ")
	if err != nil {
		return err
	}
	name := util.CleanName(rawName)
	if code := util.ValidateName(name); code != "" {
		return fmt.Errorf("name: %s", code)
	}

	rawEmail, err := p.ask("Email: ")
	if err != nil {
		return err
	}
	email := util.NormalizeEmail(rawEmail)
	if code := util.ValidateEmail(email); code != "" {
		return fmt.Errorf("email: %s", code)
	}

	password, err := p.readSecret(fmt.Sprintf("Password (at least %d characters, hidden): ", util.PasswordMinLength))
	if err != nil {
		return err
	}
	if code := util.ValidatePassword(password); code != "" {
		return fmt.Errorf("password: %s", code)
	}
	again, err := p.readSecret("Repeat password: ")
	if err != nil {
		return err
	}
	if again != password {
		return errors.New("the two passwords do not match")
	}

	hash, err := util.HashPassword(password)
	if err != nil {
		return err
	}
	u, err := users.Create(ctx, repo.NewUser{
		Name: name, Email: email, PasswordHash: hash, Lang: "bn", Role: repo.RoleAdmin,
	})
	if errors.Is(err, repo.ErrEmailTaken) {
		return fmt.Errorf("an account with %s already exists", email)
	}
	if err != nil {
		return fmt.Errorf("create admin: %w", err)
	}
	fmt.Fprintf(p.out, "Admin created: %s (id %s). Log in through the normal login page.\n", u.Email, u.ID)
	return nil
}
