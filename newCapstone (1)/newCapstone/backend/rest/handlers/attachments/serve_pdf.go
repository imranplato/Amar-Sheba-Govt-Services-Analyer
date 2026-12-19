package attachments

import (
	"errors"
	"log/slog"
	"net/http"
	"strings"
	"time"

	"amar_sheba/infra/storage"
	"amar_sheba/repo"
	"amar_sheba/rest/middlewares"
	"amar_sheba/util"
)

// ServePDF handles GET /api/files/announcements/{file} where file is
// "<announcementId>.pdf" (public; HEAD and Range work too).
//
//	200/206 the PDF | 401 (?download=1 without a session) | 404
//
// A draft's PDF is 404 to everyone except admins. Content-Type is always
// application/pdf (checked at upload), with nosniff. It is inline for the
// preview and an attachment with ?download=1. Only this endpoint allows
// framing, by this site only, so the inline preview works:
// X-Frame-Options SAMEORIGIN and frame-ancestors 'self'.
func (h *Handler) ServePDF(w http.ResponseWriter, r *http.Request) {
	id, ok := strings.CutSuffix(r.PathValue("file"), ".pdf")
	if !ok || !util.IsUUID(id) {
		fileNotFound(w)
		return
	}
	a, err := h.repo.Get(r.Context(), id)
	if errors.Is(err, repo.ErrNotFound) {
		fileNotFound(w)
		return
	}
	if err != nil {
		util.SendServerError(w, "serve pdf: lookup", err)
		return
	}
	if a.PDF == nil || (a.Status != repo.AnnouncementPublished && !middlewares.IsAdmin(r)) {
		fileNotFound(w) // a draft looks exactly like a missing file
		return
	}
	download := r.URL.Query().Get("download") == "1"
	if download && middlewares.CurrentUser(r) == nil {
		util.SendError(w, http.StatusUnauthorized, util.CodeUnauthenticated, "Please log in to download")
		return
	}

	f, err := h.store.Open(a.PDF.StorageName)
	if errors.Is(err, storage.ErrNotFound) {
		slog.Error("serve pdf: file is in the database but not on disk", "announcement", a.ID)
		fileNotFound(w)
		return
	}
	if err != nil {
		util.SendServerError(w, "serve pdf: open", err)
		return
	}
	defer f.Close()
	modTime := time.Time{}
	if st, err := f.Stat(); err == nil {
		modTime = st.ModTime()
	}

	hd := w.Header()
	hd.Set("Content-Type", "application/pdf")
	disposition := "inline"
	if download {
		disposition = "attachment"
	}
	hd.Set("Content-Disposition", contentDisposition(disposition, a.PDF.DisplayName))
	hd.Set("X-Frame-Options", "SAMEORIGIN")
	// No default-src 'none' here: browsers' built-in PDF viewers can break
	// under it. The file is never treated as HTML (fixed Content-Type plus
	// nosniff), so it cannot run script in this origin.
	hd.Set("Content-Security-Policy", "frame-ancestors 'self'")
	http.ServeContent(w, r, "", modTime, f)
}
