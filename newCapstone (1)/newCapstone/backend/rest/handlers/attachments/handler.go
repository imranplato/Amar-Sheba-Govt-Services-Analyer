// Package attachments serves announcement files and checks every upload
// (API_CONTRACT.md section 5, API_CONTRACT_SHOWCASE.md section 4,
// DECISIONS.md D1, D2, D6, D7). It owns the two file routes: the PDF at
// /api/files/announcements/<id>.pdf and the extra files at
// /api/files/announcements/attachments/<id>. The announcements resource
// uses its checks (CheckPDF, CheckAttachment) and its Store.
//
// A draft's files are 404 to everyone except admins.
// ATTACHMENTS_ENABLED=false switches extra attachments off completely:
// uploads are refused with 422 ATTACHMENTS_DISABLED, existing ones are left
// out of responses and their URLs answer 404. The PDF is not affected.
package attachments

import (
	"io"
	"io/fs"

	"amar_sheba/config"
	"amar_sheba/infra/storage"
	"amar_sheba/repo"
)

// FileURLPrefix is where files are served: the PDF at
// FileURLPrefix + <announcementId> + ".pdf", attachments at
// FileURLPrefix + "attachments/" + <attachmentId>.
const FileURLPrefix = "/files/announcements/"

// Handler serves the file routes (see route.go).
type Handler struct {
	cnf         *config.Config
	repo        repo.AnnouncementRepo
	attachments repo.AttachmentRepo
	store       Store
}

// NewHandler builds the file handlers.
func NewHandler(cnf *config.Config, r repo.AnnouncementRepo, attachments repo.AttachmentRepo, store Store) *Handler {
	return &Handler{cnf: cnf, repo: r, attachments: attachments, store: store}
}

// Store is the part of the file storage the handlers need (tests fake it).
type Store interface {
	Save(name string, data []byte) error
	Open(name string) (File, error)
	Remove(name string) error
}

// LocalStore adapts storage.Local to Store.
type LocalStore struct{ *storage.Local }

// Open returns the stored file.
func (s LocalStore) Open(name string) (File, error) { return s.Local.Open(name) }

// File is an open stored file (*os.File satisfies it).
type File interface {
	io.ReadSeekCloser
	Stat() (fs.FileInfo, error)
}
