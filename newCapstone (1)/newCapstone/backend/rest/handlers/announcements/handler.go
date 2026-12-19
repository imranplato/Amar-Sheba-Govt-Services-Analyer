// Package announcements implements announcements (API_CONTRACT.md
// section 4, with API_CONTRACT_SHOWCASE.md section 4): the public list and
// detail, and the admin routes under /api/admin/announcements (create,
// update, status, delete) with their audit-log entries. Drafts are 404 to
// everyone except admins. File checks and file serving are the
// attachments resource.
package announcements

import (
	"amar_sheba/rest/handlers/attachments"
	"log/slog"
	"net/http"

	"amar_sheba/config"
	"amar_sheba/repo"
	"amar_sheba/rest/middlewares"
	"amar_sheba/util"
)

// Handler serves the announcement routes (see route.go).
type Handler struct {
	cnf   *config.Config
	repo  repo.AnnouncementRepo
	store attachments.Store
}

// NewHandler builds the announcement handlers.
func NewHandler(cnf *config.Config, r repo.AnnouncementRepo, store attachments.Store) *Handler {
	return &Handler{cnf: cnf, repo: r, store: store}
}

func (h *Handler) actor(r *http.Request) repo.Actor {
	u := middlewares.CurrentUser(r)
	return repo.Actor{UserID: u.ID, Email: u.Email, IP: util.ClientIP(r, h.cnf.TrustProxy)}
}

func notFound(w http.ResponseWriter) {
	util.SendError(w, http.StatusNotFound, util.CodeNotFound, "Announcement not found")
}

// removeFiles deletes stored files that nothing references any more. A
// failure leaves an orphan file behind, which is logged, not fatal.
func (h *Handler) removeFiles(names []string) {
	for _, n := range names {
		if err := h.store.Remove(n); err != nil {
			slog.Error("announcement: could not remove file", "file", n, "error", err)
		}
	}
}
