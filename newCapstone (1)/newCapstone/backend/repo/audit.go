package repo

import (
	"context"
	"encoding/json"
	"net"

	"github.com/jmoiron/sqlx"
)

// Actor is who performed an admin action, for the audit log.
type Actor struct {
	UserID string
	Email  string
	IP     string // "" if unknown
}

// Audit actions and entity types.
const (
	AuditAnnouncementCreate = "announcement.create"
	AuditAnnouncementUpdate = "announcement.update"
	AuditAnnouncementStatus = "announcement.status"
	AuditAnnouncementDelete = "announcement.delete"
	EntityAnnouncement      = "announcement"
)

// AuditRepo lists the audit_logs table (admin phase). Entries are written
// by the repository that makes the change, inside its own transaction, via
// insertAudit, so an action and its log entry commit or fail together.
type AuditRepo interface{}

type auditRepo struct{ db *sqlx.DB }

// NewAuditRepo returns an AuditRepo on db.
func NewAuditRepo(db *sqlx.DB) AuditRepo { return &auditRepo{db: db} }

// insertAudit writes one entry. details must never hold file contents,
// questions or answers.
func insertAudit(ctx context.Context, ex sqlx.ExtContext, a Actor, action, entityType, entityID string, details map[string]any) error {
	if details == nil {
		details = map[string]any{}
	}
	d, err := json.Marshal(details)
	if err != nil {
		return err
	}
	var ip *string
	if parsed := net.ParseIP(a.IP); parsed != nil {
		s := parsed.String()
		ip = &s
	}
	_, err = ex.ExecContext(ctx, `
		INSERT INTO audit_logs (actor_id, actor_email, action, entity_type, entity_id, details, ip_address)
		VALUES ($1::uuid, $2, $3, $4, $5, $6::jsonb, $7::inet)`,
		nullIfEmpty(a.UserID), a.Email, action, entityType, entityID, string(d), ip)
	return err
}
