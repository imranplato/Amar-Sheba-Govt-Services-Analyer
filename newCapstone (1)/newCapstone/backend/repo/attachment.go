package repo

import (
	"context"
	"database/sql"
	"errors"

	"github.com/jmoiron/sqlx"
)

// AttachmentRepo looks up one extra file (Excel or image) for serving.
// Adding and removing files goes through AnnouncementRepo, in the
// announcement's transaction.
type AttachmentRepo interface {
	// Get returns the file and its announcement's status. The PDF is not
	// an attachment: its id gives ErrNotFound here.
	Get(ctx context.Context, id string) (*StoredFile, string, error)
}

type attachmentRepo struct{ db *sqlx.DB }

// NewAttachmentRepo returns an AttachmentRepo on db.
func NewAttachmentRepo(db *sqlx.DB) AttachmentRepo { return &attachmentRepo{db: db} }

func (r *attachmentRepo) Get(ctx context.Context, id string) (*StoredFile, string, error) {
	var row struct {
		StoredFile
		Status string `db:"status"`
	}
	err := r.db.GetContext(ctx, &row, `
		SELECT f.id::text AS id, f.kind, f.display_name, f.storage_name, f.mime_type, f.size_bytes, a.status
		FROM attachments f JOIN announcements a ON a.id = f.announcement_id
		WHERE f.id = $1::uuid AND f.kind <> 'pdf'`, id)
	if errors.Is(err, sql.ErrNoRows) {
		return nil, "", ErrNotFound
	}
	if err != nil {
		return nil, "", err
	}
	return &row.StoredFile, row.Status, nil
}
