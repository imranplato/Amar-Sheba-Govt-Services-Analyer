package repo

import (
	"context"
	"database/sql"
	"encoding/json"
	"errors"
	"fmt"
	"strings"
	"time"

	"github.com/jmoiron/sqlx"
)

// Announcement statuses and file kinds (CHECK constraints in 000005/000006).
const (
	AnnouncementDraft     = "draft"
	AnnouncementPublished = "published"
	KindPDF               = "pdf"
	KindExcel             = "excel"
	KindImage             = "image"
)

// MaxAttachments is the number of extra files (besides the PDF) one
// announcement may have. Checked inside the transaction.
const MaxAttachments = 5

// ErrTooManyAttachments: the change would leave more than MaxAttachments.
var ErrTooManyAttachments = errors.New("too many attachments")

// Announcement is a row with its files. Never sent to a client as-is.
type Announcement struct {
	ID                   string
	TitleBn, TitleEn     string
	SummaryBn, SummaryEn string
	IssuerBn, IssuerEn   string
	Services             []string
	Type                 string
	Date                 string // YYYY-MM-DD
	SourceURL            string
	IsSample             bool
	Status               string
	UpdatedBy            *string
	CreatedAt, UpdatedAt time.Time
	PDF                  *StoredFile
	Attachments          []StoredFile // extra files, never the PDF
}

// StoredFile is a row of attachments. StorageName is the random file name
// in UPLOAD_DIR and never leaves the server.
type StoredFile struct {
	ID          string `db:"id"`
	Kind        string `db:"kind"`
	DisplayName string `db:"display_name"`
	StorageName string `db:"storage_name"`
	MimeType    string `db:"mime_type"`
	SizeBytes   int64  `db:"size_bytes"`
}

// NewFile is a file already written to storage, to be recorded.
type NewFile struct {
	Kind, DisplayName, StorageName, MimeType string
	SizeBytes                                int64
}

// AnnouncementInput is a complete, validated announcement (create).
type AnnouncementInput struct {
	TitleBn, TitleEn, SummaryBn, SummaryEn, IssuerBn, IssuerEn string
	Services                                                   []string
	Type, Date, SourceURL, Status                              string
}

// AnnouncementPatch changes only the non-nil fields (update).
type AnnouncementPatch struct {
	TitleBn, TitleEn, SummaryBn, SummaryEn, IssuerBn, IssuerEn *string
	Services                                                   *[]string
	Type, Date, SourceURL, Status                              *string
	// NewPDF replaces the current PDF; RemovePDF drops it (NewPDF wins).
	NewPDF              *NewFile
	RemovePDF           bool
	RemoveAttachmentIDs []string
	// AddAttachments are added after the removals.
	AddAttachments []NewFile
}

// Changed lists the field names the patch sets, for the audit log.
func (p AnnouncementPatch) Changed() []string {
	var out []string
	add := func(name string, set bool) {
		if set {
			out = append(out, name)
		}
	}
	add("title", p.TitleBn != nil || p.TitleEn != nil)
	add("summary", p.SummaryBn != nil || p.SummaryEn != nil)
	add("issuer", p.IssuerBn != nil || p.IssuerEn != nil)
	add("services", p.Services != nil)
	add("type", p.Type != nil)
	add("date", p.Date != nil)
	add("sourceUrl", p.SourceURL != nil)
	add("status", p.Status != nil)
	return out
}

// AnnouncementFilter selects a page of announcements. PublishedOnly lists
// for the public, newest date first; otherwise newest updatedAt first.
type AnnouncementFilter struct {
	PublishedOnly bool
	Status        string // admin only; "" = any
	Service       string
	Type          string
	Q             string
	Limit, Offset int
}

// AnnouncementRepo reads and writes announcements, their files and the
// audit log entry of every change (in the same transaction).
type AnnouncementRepo interface {
	// List returns one page and the total number of matches.
	List(ctx context.Context, f AnnouncementFilter) ([]Announcement, int, error)
	// Get returns any status (the handler hides drafts). ErrNotFound.
	Get(ctx context.Context, id string) (*Announcement, error)
	// Create: ErrTooManyAttachments if more than MaxAttachments are given.
	Create(ctx context.Context, in AnnouncementInput, pdf *NewFile, attachments []NewFile, by Actor) (*Announcement, error)
	// Update returns the storage names of files that are no longer used;
	// the caller deletes them after this returns. ErrNotFound,
	// ErrTooManyAttachments.
	Update(ctx context.Context, id string, p AnnouncementPatch, by Actor) (*Announcement, []string, error)
	SetStatus(ctx context.Context, id, status string, by Actor) (*Announcement, error)
	// Delete returns the storage names of the deleted files. ErrNotFound.
	Delete(ctx context.Context, id string, by Actor) ([]string, error)
}

type announcementRepo struct{ db *sqlx.DB }

// NewAnnouncementRepo returns an AnnouncementRepo on db.
func NewAnnouncementRepo(db *sqlx.DB) AnnouncementRepo { return &announcementRepo{db: db} }

type announcementRow struct {
	ID        string    `db:"id"`
	TitleBn   string    `db:"title_bn"`
	TitleEn   string    `db:"title_en"`
	SummaryBn string    `db:"summary_bn"`
	SummaryEn string    `db:"summary_en"`
	IssuerBn  string    `db:"issuer_bn"`
	IssuerEn  string    `db:"issuer_en"`
	Services  string    `db:"services"` // JSON array
	Type      string    `db:"type"`
	Date      string    `db:"date"`
	SourceURL string    `db:"source_url"`
	IsSample  bool      `db:"is_sample"`
	Status    string    `db:"status"`
	UpdatedBy *string   `db:"updated_by"`
	CreatedAt time.Time `db:"created_at"`
	UpdatedAt time.Time `db:"updated_at"`
}

const announcementColumns = `id::text AS id, title_bn, title_en, summary_bn, summary_en, issuer_bn, issuer_en,
	to_json(services)::text AS services, type, to_char(date, 'YYYY-MM-DD') AS date, source_url,
	is_sample, status, updated_by::text AS updated_by, created_at, updated_at`

const fileColumns = `id::text AS id, kind, display_name, storage_name, mime_type, size_bytes`

type fileRow struct {
	AnnouncementID string `db:"announcement_id"`
	StoredFile
}

// escapeLike makes s match literally inside ILIKE ... ESCAPE '\'.
func escapeLike(s string) string {
	return strings.NewReplacer(`\`, `\\`, `%`, `\%`, `_`, `\_`).Replace(s)
}

func (r *announcementRepo) List(ctx context.Context, f AnnouncementFilter) ([]Announcement, int, error) {
	var where []string
	var args []any
	arg := func(v any) string {
		args = append(args, v)
		return fmt.Sprintf("$%d", len(args))
	}
	switch {
	case f.PublishedOnly:
		where = append(where, "status = 'published'")
	case f.Status != "":
		where = append(where, "status = "+arg(f.Status))
	}
	if f.Service != "" {
		where = append(where, arg(f.Service)+" = ANY(services)")
	}
	if f.Type != "" {
		where = append(where, "type = "+arg(f.Type))
	}
	if f.Q != "" {
		p := arg("%" + escapeLike(f.Q) + "%")
		var ors []string
		for _, c := range []string{"title_bn", "title_en", "summary_bn", "summary_en", "issuer_bn", "issuer_en"} {
			ors = append(ors, c+" ILIKE "+p+` ESCAPE '\'`)
		}
		where = append(where, "("+strings.Join(ors, " OR ")+")")
	}
	cond := ""
	if len(where) > 0 {
		cond = "WHERE " + strings.Join(where, " AND ")
	}
	order := "updated_at DESC, id"
	if f.PublishedOnly {
		order = "date DESC, created_at DESC, id"
	}

	var total int
	if err := r.db.GetContext(ctx, &total, `SELECT count(*) FROM announcements `+cond, args...); err != nil {
		return nil, 0, err
	}
	var rows []announcementRow
	query := `SELECT ` + announcementColumns + ` FROM announcements ` + cond +
		` ORDER BY ` + order + ` LIMIT ` + arg(f.Limit) + ` OFFSET ` + arg(f.Offset)
	if err := r.db.SelectContext(ctx, &rows, query, args...); err != nil {
		return nil, 0, err
	}
	out, err := withFiles(ctx, r.db, rows)
	return out, total, err
}

func (r *announcementRepo) Get(ctx context.Context, id string) (*Announcement, error) {
	return getAnnouncement(ctx, r.db, id, false)
}

func getAnnouncement(ctx context.Context, q sqlx.QueryerContext, id string, lock bool) (*Announcement, error) {
	query := `SELECT ` + announcementColumns + ` FROM announcements WHERE id = $1::uuid`
	if lock {
		query += ` FOR UPDATE`
	}
	var row announcementRow
	err := sqlx.GetContext(ctx, q, &row, query, id)
	if errors.Is(err, sql.ErrNoRows) {
		return nil, ErrNotFound
	}
	if err != nil {
		return nil, err
	}
	list, err := withFiles(ctx, q, []announcementRow{row})
	if err != nil {
		return nil, err
	}
	return &list[0], nil
}

// withFiles loads the files of every row in one query.
func withFiles(ctx context.Context, q sqlx.QueryerContext, rows []announcementRow) ([]Announcement, error) {
	out := make([]Announcement, len(rows))
	if len(rows) == 0 {
		return out, nil
	}
	ids := make([]string, len(rows))
	for i, row := range rows {
		ids[i] = row.ID
	}
	var files []fileRow
	if err := sqlx.SelectContext(ctx, q, &files, `
		SELECT announcement_id::text AS announcement_id, `+fileColumns+`
		FROM attachments
		WHERE announcement_id = ANY($1::uuid[])
		ORDER BY created_at, id`, ids); err != nil {
		return nil, err
	}
	byID := map[string]*Announcement{}
	for i, row := range rows {
		a := &out[i]
		*a = Announcement{
			ID: row.ID, TitleBn: row.TitleBn, TitleEn: row.TitleEn, SummaryBn: row.SummaryBn,
			SummaryEn: row.SummaryEn, IssuerBn: row.IssuerBn, IssuerEn: row.IssuerEn,
			Type: row.Type, Date: row.Date, SourceURL: row.SourceURL, IsSample: row.IsSample,
			Status: row.Status, UpdatedBy: row.UpdatedBy, CreatedAt: row.CreatedAt, UpdatedAt: row.UpdatedAt,
			Attachments: []StoredFile{},
		}
		if err := json.Unmarshal([]byte(row.Services), &a.Services); err != nil {
			return nil, err
		}
		byID[row.ID] = a
	}
	for _, f := range files {
		a := byID[f.AnnouncementID]
		if f.Kind == KindPDF {
			pdf := f.StoredFile
			a.PDF = &pdf
		} else {
			a.Attachments = append(a.Attachments, f.StoredFile)
		}
	}
	return out, nil
}

func insertFile(ctx context.Context, tx *sqlx.Tx, announcementID string, f NewFile) error {
	_, err := tx.ExecContext(ctx, `
		INSERT INTO attachments (announcement_id, kind, display_name, storage_name, mime_type, size_bytes)
		VALUES ($1::uuid, $2, $3, $4, $5, $6)`,
		announcementID, f.Kind, f.DisplayName, f.StorageName, f.MimeType, f.SizeBytes)
	return err
}

func (r *announcementRepo) Create(ctx context.Context, in AnnouncementInput, pdf *NewFile, attachments []NewFile, by Actor) (*Announcement, error) {
	if len(attachments) > MaxAttachments {
		return nil, ErrTooManyAttachments
	}
	tx, err := r.db.BeginTxx(ctx, nil)
	if err != nil {
		return nil, err
	}
	defer func() { _ = tx.Rollback() }()

	var id string
	if err := tx.GetContext(ctx, &id, `
		INSERT INTO announcements (title_bn, title_en, summary_bn, summary_en, issuer_bn, issuer_en,
			services, type, date, source_url, status, published_at, created_by, updated_by)
		VALUES ($1, $2, $3, $4, $5, $6, $7::text[], $8, $9::date, $10, $11,
			CASE WHEN $11 = 'published' THEN now() END, $12::uuid, $12::uuid)
		RETURNING id::text`,
		in.TitleBn, in.TitleEn, in.SummaryBn, in.SummaryEn, in.IssuerBn, in.IssuerEn,
		in.Services, in.Type, in.Date, in.SourceURL, in.Status, nullIfEmpty(by.UserID)); err != nil {
		return nil, err
	}
	if pdf != nil {
		if err := insertFile(ctx, tx, id, *pdf); err != nil {
			return nil, err
		}
	}
	for _, f := range attachments {
		if err := insertFile(ctx, tx, id, f); err != nil {
			return nil, err
		}
	}
	if err := insertAudit(ctx, tx, by, AuditAnnouncementCreate, EntityAnnouncement, id,
		map[string]any{"status": in.Status, "hasPdf": pdf != nil, "attachments": len(attachments)}); err != nil {
		return nil, err
	}
	a, err := getAnnouncement(ctx, tx, id, false)
	if err != nil {
		return nil, err
	}
	return a, tx.Commit()
}

func (r *announcementRepo) Update(ctx context.Context, id string, p AnnouncementPatch, by Actor) (*Announcement, []string, error) {
	tx, err := r.db.BeginTxx(ctx, nil)
	if err != nil {
		return nil, nil, err
	}
	defer func() { _ = tx.Rollback() }()

	cur, err := getAnnouncement(ctx, tx, id, true)
	if err != nil {
		return nil, nil, err
	}

	if _, err := tx.ExecContext(ctx, `
		UPDATE announcements SET
			title_bn = COALESCE($2, title_bn), title_en = COALESCE($3, title_en),
			summary_bn = COALESCE($4, summary_bn), summary_en = COALESCE($5, summary_en),
			issuer_bn = COALESCE($6, issuer_bn), issuer_en = COALESCE($7, issuer_en),
			services = COALESCE($8::text[], services), type = COALESCE($9, type),
			date = COALESCE($10::date, date), source_url = COALESCE($11, source_url),
			status = COALESCE($12, status),
			published_at = CASE WHEN COALESCE($12, status) = 'published' THEN COALESCE(published_at, now()) ELSE published_at END,
			updated_by = $13::uuid, updated_at = now()
		WHERE id = $1::uuid`,
		id, p.TitleBn, p.TitleEn, p.SummaryBn, p.SummaryEn, p.IssuerBn, p.IssuerEn,
		servicesArg(p.Services), p.Type, p.Date, p.SourceURL, p.Status, nullIfEmpty(by.UserID)); err != nil {
		return nil, nil, err
	}

	var removed []string
	pdfChange := ""
	if cur.PDF != nil && (p.NewPDF != nil || p.RemovePDF) {
		if _, err := tx.ExecContext(ctx, `DELETE FROM attachments WHERE id = $1::uuid`, cur.PDF.ID); err != nil {
			return nil, nil, err
		}
		removed = append(removed, cur.PDF.StorageName)
		pdfChange = "removed"
	}
	if p.NewPDF != nil {
		if err := insertFile(ctx, tx, id, *p.NewPDF); err != nil {
			return nil, nil, err
		}
		pdfChange = "replaced"
		if cur.PDF == nil {
			pdfChange = "added"
		}
	}
	var removedAttachments []string
	if len(p.RemoveAttachmentIDs) > 0 {
		var gone []StoredFile
		if err := tx.SelectContext(ctx, &gone, `
			DELETE FROM attachments
			WHERE announcement_id = $1::uuid AND kind <> 'pdf' AND id = ANY($2::uuid[])
			RETURNING `+fileColumns, id, p.RemoveAttachmentIDs); err != nil {
			return nil, nil, err
		}
		for _, f := range gone {
			removed = append(removed, f.StorageName)
			removedAttachments = append(removedAttachments, f.ID)
		}
	}

	if len(p.AddAttachments) > 0 {
		var count int
		if err := tx.GetContext(ctx, &count, `
			SELECT count(*) FROM attachments WHERE announcement_id = $1::uuid AND kind <> 'pdf'`, id); err != nil {
			return nil, nil, err
		}
		if count+len(p.AddAttachments) > MaxAttachments {
			return nil, nil, ErrTooManyAttachments
		}
		for _, f := range p.AddAttachments {
			if err := insertFile(ctx, tx, id, f); err != nil {
				return nil, nil, err
			}
		}
	}

	details := map[string]any{"fields": nonNil(p.Changed())}
	if len(p.AddAttachments) > 0 {
		details["addedAttachments"] = len(p.AddAttachments)
	}
	if pdfChange != "" {
		details["pdf"] = pdfChange
	}
	if len(removedAttachments) > 0 {
		details["removedAttachments"] = removedAttachments
	}
	if p.Status != nil && *p.Status != cur.Status {
		details["from"], details["to"] = cur.Status, *p.Status
	}
	if err := insertAudit(ctx, tx, by, AuditAnnouncementUpdate, EntityAnnouncement, id, details); err != nil {
		return nil, nil, err
	}
	a, err := getAnnouncement(ctx, tx, id, false)
	if err != nil {
		return nil, nil, err
	}
	if err := tx.Commit(); err != nil {
		return nil, nil, err
	}
	return a, removed, nil
}

func (r *announcementRepo) SetStatus(ctx context.Context, id, status string, by Actor) (*Announcement, error) {
	tx, err := r.db.BeginTxx(ctx, nil)
	if err != nil {
		return nil, err
	}
	defer func() { _ = tx.Rollback() }()

	var from string
	err = tx.GetContext(ctx, &from, `SELECT status FROM announcements WHERE id = $1::uuid FOR UPDATE`, id)
	if errors.Is(err, sql.ErrNoRows) {
		return nil, ErrNotFound
	}
	if err != nil {
		return nil, err
	}
	if _, err := tx.ExecContext(ctx, `
		UPDATE announcements SET status = $2,
			published_at = CASE WHEN $2 = 'published' THEN COALESCE(published_at, now()) ELSE published_at END,
			updated_by = $3::uuid, updated_at = now()
		WHERE id = $1::uuid`, id, status, nullIfEmpty(by.UserID)); err != nil {
		return nil, err
	}
	if err := insertAudit(ctx, tx, by, AuditAnnouncementStatus, EntityAnnouncement, id,
		map[string]any{"from": from, "to": status}); err != nil {
		return nil, err
	}
	a, err := getAnnouncement(ctx, tx, id, false)
	if err != nil {
		return nil, err
	}
	return a, tx.Commit()
}

func (r *announcementRepo) Delete(ctx context.Context, id string, by Actor) ([]string, error) {
	tx, err := r.db.BeginTxx(ctx, nil)
	if err != nil {
		return nil, err
	}
	defer func() { _ = tx.Rollback() }()

	cur, err := getAnnouncement(ctx, tx, id, true)
	if err != nil {
		return nil, err
	}
	// The file rows go with it (ON DELETE CASCADE).
	if _, err := tx.ExecContext(ctx, `DELETE FROM announcements WHERE id = $1::uuid`, id); err != nil {
		return nil, err
	}
	if err := insertAudit(ctx, tx, by, AuditAnnouncementDelete, EntityAnnouncement, id,
		map[string]any{"titleEn": cur.TitleEn, "status": cur.Status}); err != nil {
		return nil, err
	}
	if err := tx.Commit(); err != nil {
		return nil, err
	}
	var names []string
	if cur.PDF != nil {
		names = append(names, cur.PDF.StorageName)
	}
	for _, f := range cur.Attachments {
		names = append(names, f.StorageName)
	}
	return names, nil
}

// servicesArg passes nil (SQL NULL) for "not changed".
func servicesArg(s *[]string) any {
	if s == nil {
		return nil
	}
	return *s
}

func nonNil(s []string) []string {
	if s == nil {
		return []string{}
	}
	return s
}
