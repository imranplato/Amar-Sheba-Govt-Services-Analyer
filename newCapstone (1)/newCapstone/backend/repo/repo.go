// Package repo is the only code that talks SQL. Each table has a
// repository: an interface (what handlers depend on, so tests can swap in
// a fake) and a constructor that receives the shared connection.
//
// The interfaces are empty in Phase B. Each later phase adds the methods
// it needs, and every query on user-owned data filters by user id inside
// the SQL (API_CONTRACT_SHOWCASE.md section 6).
package repo

import "github.com/jmoiron/sqlx"

// Repos bundles every repository, built from one connection pool.
type Repos struct {
	Users         UserRepo
	Sessions      SessionRepo
	Conversations ConversationRepo
	Announcements AnnouncementRepo
	Attachments   AttachmentRepo
	Audit         AuditRepo
	RateLimits    RateLimitRepo
}

// New builds every repository on the given connection.
func New(db *sqlx.DB) *Repos {
	return &Repos{
		Users:         NewUserRepo(db),
		Sessions:      NewSessionRepo(db),
		Conversations: NewConversationRepo(db),
		Announcements: NewAnnouncementRepo(db),
		Attachments:   NewAttachmentRepo(db),
		Audit:         NewAuditRepo(db),
		RateLimits:    NewRateLimitRepo(db),
	}
}
