package attachments

import (
	"errors"
	"log/slog"
	"net/http"
	"time"

	"amar_sheba/infra/storage"
	"amar_sheba/repo"
	"amar_sheba/rest/middlewares"
	"amar_sheba/util"
)

// ServeAttachment handles GET /api/files/announcements/attachments/{id}
// (public; HEAD and Range work too).
//
//	200/206 the file | 401 (?download=1 without a session) | 404
//
// A draft's files, and every attachment while ATTACHMENTS_ENABLED=false,
// are 404. Content-Type is the type detected at upload, with nosniff.
// Excel is always sent as an attachment (downloaded, never opened in the
// page); images are inline unless ?download=1.
func (h *Handler) ServeAttachment(w http.ResponseWriter, r *http.Request) {
	id := r.PathValue("id")
	if !h.cnf.AttachmentsEnabled || !util.IsUUID(id) {
		fileNotFound(w)
		return
	}
	file, status, err := h.attachments.Get(r.Context(), id)
	if errors.Is(err, repo.ErrNotFound) {
		fileNotFound(w)
		return
	}
	if err != nil {
		util.SendServerError(w, "serve attachment: lookup", err)
		return
	}
	if status != repo.AnnouncementPublished && !middlewares.IsAdmin(r) {
		fileNotFound(w)
		return
	}
	download := r.URL.Query().Get("download") == "1"
	if download && middlewares.CurrentUser(r) == nil {
		util.SendError(w, http.StatusUnauthorized, util.CodeUnauthenticated, "Please log in to download")
		return
	}
	if file.MimeType != mimeXLSX && file.MimeType != mimePNG && file.MimeType != mimeJPEG {
		fileNotFound(w) // never serve a type we did not create
		return
	}

	f, err := h.store.Open(file.StorageName)
	if errors.Is(err, storage.ErrNotFound) {
		slog.Error("serve attachment: file is in the database but not on disk", "attachment", file.ID)
		fileNotFound(w)
		return
	}
	if err != nil {
		util.SendServerError(w, "serve attachment: open", err)
		return
	}
	defer f.Close()
	modTime := time.Time{}
	if st, err := f.Stat(); err == nil {
		modTime = st.ModTime()
	}

	hd := w.Header()
	hd.Set("Content-Type", file.MimeType)
	disposition := "inline"
	if download || file.Kind == repo.KindExcel {
		disposition = "attachment"
	}
	hd.Set("Content-Disposition", contentDisposition(disposition, file.DisplayName))
	if file.Kind == repo.KindImage {
		// Images may be shown in a frame on this site, like the PDF.
		hd.Set("X-Frame-Options", "SAMEORIGIN")
		hd.Set("Content-Security-Policy", "default-src 'none'; frame-ancestors 'self'")
	}
	http.ServeContent(w, r, "", modTime, f)
}
