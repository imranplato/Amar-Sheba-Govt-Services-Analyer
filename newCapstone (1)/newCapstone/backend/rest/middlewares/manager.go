package middlewares

import (
	"net/http"
)

// Access is the one declaration every route must make
// (API_CONTRACT_SHOWCASE.md section 6). The zero value is invalid, so a
// route that forgets it fails the route tests, and Guard panics at startup.
type Access int

// The three access levels.
const (
	AccessPublic Access = iota + 1
	AccessUser
	AccessAdmin
)

func (a Access) String() string {
	switch a {
	case AccessPublic:
		return "Public"
	case AccessUser:
		return "RequireUser"
	case AccessAdmin:
		return "RequireAdmin"
	}
	return "UNDECLARED"
}

// Route is one endpoint, as a resource's RegisterRoutes declares it.
type Route struct {
	Pattern string // "METHOD /path"
	Access  Access
	Handler http.HandlerFunc
	// Optional: extra per-route middleware (e.g. a rate limit), applied
	// after the access check, and a body limit other than the default.
	Wrap    func(http.Handler) http.Handler
	MaxBody int64
}

// Manager collects the routes of every resource. Nothing is registered on
// the mux any other way, so Routes is the complete list.
type Manager struct {
	routes []Route
}

// Handle adds a route.
func (m *Manager) Handle(rt Route) {
	m.routes = append(m.routes, rt)
}

// Routes returns every registered route, in registration order.
func (m *Manager) Routes() []Route {
	return append([]Route(nil), m.routes...)
}

// Mux builds the router: each route wrapped in its body limit, then the
// access check, then its own middleware, then the handler.
func (m *Manager) Mux() *http.ServeMux {
	mux := http.NewServeMux()
	for _, rt := range m.routes {
		mux.Handle(rt.Pattern, rt.build())
	}
	return mux
}

func (rt Route) build() http.Handler {
	var h http.Handler = rt.Handler
	if rt.Wrap != nil {
		h = rt.Wrap(h)
	}
	h = Guard(rt.Access, h)
	limit := rt.MaxBody
	if limit == 0 {
		limit = DefaultBodyLimit
	}
	return BodyLimit(limit, h)
}

// Guard wraps a handler with its access check. It panics on a missing or
// invalid declaration.
func Guard(a Access, h http.Handler) http.Handler {
	switch a {
	case AccessPublic:
		return h
	case AccessUser:
		return RequireUser(h)
	case AccessAdmin:
		return RequireAdmin(h)
	}
	panic("route without a valid access declaration")
}
