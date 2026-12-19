// Package rest is the HTTP layer: the router, middleware and handlers.
package rest

import (
	"context"
	"encoding/json"
	"errors"
	"log/slog"
	"net"
	"net/http"
	"time"

	"amar_sheba/config"
	"amar_sheba/infra/rag"
	"amar_sheba/infra/storage"
	"amar_sheba/repo"
	"amar_sheba/rest/handlers/admin"
	"amar_sheba/rest/handlers/announcements"
	"amar_sheba/rest/handlers/attachments"
	"amar_sheba/rest/handlers/auth"
	"amar_sheba/rest/handlers/chat"
	"amar_sheba/rest/handlers/conversations"
	"amar_sheba/rest/handlers/users"
	"amar_sheba/rest/middlewares"
)

const (
	// shutdownGrace is how long in-flight requests may finish on shutdown.
	shutdownGrace = 15 * time.Second
	// healthDBTimeout keeps /health fast when the database hangs.
	healthDBTimeout = 2 * time.Second
)

// Pinger is the part of the database pool /health needs (tests fake it).
type Pinger interface {
	PingContext(ctx context.Context) error
}

// Server is the HTTP API.
type Server struct {
	cnf      *config.Config
	db       Pinger
	sessions *middlewares.Sessions
	routes   *middlewares.Manager
}

// NewServer builds a server from the configuration, the database pool and
// the repositories built on that pool. Each resource registers its own
// routes (handlers/<resource>/route.go); GET /health is the server's own
// route and is registered here.
func NewServer(cnf *config.Config, db Pinger, repos *repo.Repos) *Server {
	s := &Server{
		cnf:      cnf,
		db:       db,
		sessions: &middlewares.Sessions{Repo: repos.Sessions, Idle: cnf.SessionIdleTimeout, Secret: []byte(cnf.JWTSecret), Issuer: cnf.JWTIssuer},
		routes:   &middlewares.Manager{},
	}
	limiter := &middlewares.Limiter{Repo: repos.RateLimits}
	store := attachments.LocalStore{Local: &storage.Local{Dir: cnf.UploadDir}}
	m := s.routes

	m.Handle(middlewares.Route{Pattern: "GET /health", Access: middlewares.AccessPublic, Handler: s.health})
	auth.RegisterRoutes(m, auth.NewHandler(cnf, repos.Users, repos.Sessions, limiter))
	users.RegisterRoutes(m, users.NewHandler(cnf, repos.Users))
	conversations.RegisterRoutes(m, conversations.NewHandler(repos.Conversations))
	chat.RegisterRoutes(m, chat.NewHandler(rag.New(cnf.RAGURL, cnf.RAGTimeout, cnf.RAGMaxConcurrent), cnf.AskMaxQuestionChars), limiter, cnf)
	announcements.RegisterRoutes(m, announcements.NewHandler(cnf, repos.Announcements, store))
	attachments.RegisterRoutes(m, attachments.NewHandler(cnf, repos.Announcements, repos.Attachments, store))
	admin.RegisterRoutes(m, admin.NewHandler(repos.Users))
	return s
}

// Routes returns every registered route (the route tests read it).
func (s *Server) Routes() []middlewares.Route { return s.routes.Routes() }

// Handler returns the router with every route registered, wrapped in the
// global middleware. From the outside in:
//
//	RequestLogger    one log line per request, X-Request-ID
//	Recover          a panic becomes a logged 500
//	SecurityHeaders  nosniff, frame and CSP headers, no-store
//	CORS             ALLOWED_ORIGINS only; answers preflights
//	LoadSession      the signed-in user, from the Bearer JWT + session row
//
// Each route then adds its body limit, access check and own middleware.
func (s *Server) Handler() http.Handler {
	var h http.Handler = s.routes.Mux()
	h = s.sessions.LoadSession(h)
	h = middlewares.CORS(s.cnf.AllowedOrigins)(h)
	h = middlewares.SecurityHeaders(h)
	h = middlewares.Recover(h)
	h = middlewares.RequestLogger(h)
	return h
}

// Start listens on HTTP_ADDR and serves until ctx is cancelled, then shuts
// down gracefully.
func (s *Server) Start(ctx context.Context) error {
	srv := &http.Server{
		Addr:              s.cnf.HTTPAddr,
		Handler:           s.Handler(),
		ReadHeaderTimeout: 10 * time.Second,
		ReadTimeout:       60 * time.Second,
		// Must exceed RAG_TIMEOUT_SECONDS so /ask can answer 503 itself.
		WriteTimeout:   s.cnf.RAGTimeout + 15*time.Second,
		IdleTimeout:    120 * time.Second,
		MaxHeaderBytes: 1 << 20,
		BaseContext:    func(net.Listener) context.Context { return ctx },
	}

	ln, err := net.Listen("tcp", s.cnf.HTTPAddr)
	if err != nil {
		return err
	}
	slog.Info("server listening", "service", s.cnf.ServiceName, "addr", "http://"+ln.Addr().String())

	errCh := make(chan error, 1)
	go func() { errCh <- srv.Serve(ln) }()

	select {
	case err := <-errCh:
		if errors.Is(err, http.ErrServerClosed) {
			return nil
		}
		return err
	case <-ctx.Done():
	}

	slog.Info("shutting down")
	shutdownCtx, cancel := context.WithTimeout(context.Background(), shutdownGrace)
	defer cancel()
	return srv.Shutdown(shutdownCtx)
}

// healthResponse is the body of GET /health.
type healthResponse struct {
	Status  string `json:"status"`
	Service string `json:"service"`
	DB      string `json:"db"`
}

// health handles GET /health (public).
//
//	200 { "status": "ok", "service": ..., "db": "ok" }
//	503 { "status": "unavailable", "service": ..., "db": "down" }
//
// The database error is logged, never sent to the client.
func (s *Server) health(w http.ResponseWriter, r *http.Request) {
	body := healthResponse{Status: "ok", Service: s.cnf.ServiceName, DB: "ok"}
	code := http.StatusOK

	ctx, cancel := context.WithTimeout(r.Context(), healthDBTimeout)
	defer cancel()
	if err := s.db.PingContext(ctx); err != nil {
		slog.Warn("health: database ping failed", "error", err)
		body.Status, body.DB, code = "unavailable", "down", http.StatusServiceUnavailable
	}

	w.Header().Set("Content-Type", "application/json; charset=utf-8")
	w.Header().Set("Cache-Control", "no-store")
	w.WriteHeader(code)
	_ = json.NewEncoder(w).Encode(body)
}
