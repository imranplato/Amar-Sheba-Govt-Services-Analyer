package repo

import (
	"context"
	"database/sql"
	"encoding/json"
	"errors"
	"time"

	"github.com/jmoiron/sqlx"
)

// Errors from ConversationRepo.Save.
var (
	// ErrLimitReached: the user already has the maximum number of
	// conversations and this save would create a new one.
	ErrLimitReached = errors.New("conversation limit reached")
	// ErrQuotaExceeded: the save would take the user's stored messages
	// over their byte quota.
	ErrQuotaExceeded = errors.New("message storage quota exceeded")
)

// Conversation is a conversation row with its messages in order. ID is
// the internal UUID and never leaves the server; clients see ClientID.
type Conversation struct {
	ID        string
	ClientID  string
	Title     string
	Memo      json.RawMessage
	CreatedAt time.Time
	UpdatedAt time.Time
	Messages  []json.RawMessage
}

// SaveConversation is a full replacement of one conversation (PUT).
type SaveConversation struct {
	ClientID string
	Title    string
	Memo     json.RawMessage // a JSON object
	// CreatedAt is used only when the conversation is new; nil means now.
	// A time in the future is clamped to now.
	CreatedAt *time.Time
	Messages  []json.RawMessage // JSON objects, in order
}

// ConversationLimits are checked inside Save's transaction, so two
// concurrent saves cannot both slip past them.
type ConversationLimits struct {
	MaxConversations int   // per user
	MaxMessageBytes  int64 // total message bytes per user
}

// ConversationRepo reads and writes conversations and their messages.
// Every method takes the owner's user id and filters by it in the SQL: a
// conversation of another user is ErrNotFound, exactly like a missing one.
// Client ids are unique per user, not globally.
type ConversationRepo interface {
	// List returns all of the user's conversations, newest updatedAt first.
	List(ctx context.Context, userID string) ([]Conversation, error)
	// Get returns ErrNotFound if the user has no conversation with that id.
	Get(ctx context.Context, userID, clientID string) (*Conversation, error)
	// Save creates or replaces a conversation (idempotent upsert). A new one
	// keeps the given createdAt; an existing one keeps its first createdAt.
	// updatedAt becomes now. ErrLimitReached, ErrQuotaExceeded, or
	// ErrNotFound if the user is gone.
	Save(ctx context.Context, userID string, c SaveConversation, lim ConversationLimits) (*Conversation, error)
	// Rename changes only the title (updatedAt is kept). ErrNotFound.
	Rename(ctx context.Context, userID, clientID, title string) (*Conversation, error)
	// Delete removes the conversation and its messages. ErrNotFound.
	Delete(ctx context.Context, userID, clientID string) error
}

type conversationRepo struct{ db *sqlx.DB }

// NewConversationRepo returns a ConversationRepo on db.
func NewConversationRepo(db *sqlx.DB) ConversationRepo { return &conversationRepo{db: db} }

type conversationRow struct {
	ID        string    `db:"id"`
	ClientID  string    `db:"client_id"`
	Title     string    `db:"title"`
	Memo      string    `db:"memo"`
	CreatedAt time.Time `db:"created_at"`
	UpdatedAt time.Time `db:"updated_at"`
}

type messageRow struct {
	ConversationID string `db:"conversation_id"`
	Body           string `db:"body"`
}

const conversationColumns = `id::text AS id, client_id, title, memo::text AS memo, created_at, updated_at`

// sqlx.DB and sqlx.Tx both satisfy this, so reads work inside Save's
// transaction too.
type queryer interface {
	GetContext(ctx context.Context, dest any, query string, args ...any) error
	SelectContext(ctx context.Context, dest any, query string, args ...any) error
}

func (r *conversationRepo) List(ctx context.Context, userID string) ([]Conversation, error) {
	var rows []conversationRow
	if err := r.db.SelectContext(ctx, &rows, `
		SELECT `+conversationColumns+`
		FROM conversations
		WHERE user_id = $1::uuid
		ORDER BY updated_at DESC, id`, userID); err != nil {
		return nil, err
	}
	var msgs []messageRow
	if err := r.db.SelectContext(ctx, &msgs, `
		SELECT conversation_id::text AS conversation_id, body::text AS body
		FROM messages
		WHERE user_id = $1::uuid
		ORDER BY conversation_id, position`, userID); err != nil {
		return nil, err
	}
	byConv := map[string][]json.RawMessage{}
	for _, m := range msgs {
		byConv[m.ConversationID] = append(byConv[m.ConversationID], json.RawMessage(m.Body))
	}
	out := make([]Conversation, 0, len(rows))
	for _, row := range rows {
		out = append(out, row.toConversation(byConv[row.ID]))
	}
	return out, nil
}

func (r *conversationRepo) Get(ctx context.Context, userID, clientID string) (*Conversation, error) {
	return getConversation(ctx, r.db, userID, clientID)
}

func getConversation(ctx context.Context, q queryer, userID, clientID string) (*Conversation, error) {
	var row conversationRow
	err := q.GetContext(ctx, &row, `
		SELECT `+conversationColumns+`
		FROM conversations
		WHERE user_id = $1::uuid AND client_id = $2`, userID, clientID)
	if errors.Is(err, sql.ErrNoRows) {
		return nil, ErrNotFound
	}
	if err != nil {
		return nil, err
	}
	var bodies []string
	if err := q.SelectContext(ctx, &bodies, `
		SELECT body::text
		FROM messages
		WHERE conversation_id = $1::uuid AND user_id = $2::uuid
		ORDER BY position`, row.ID, userID); err != nil {
		return nil, err
	}
	msgs := make([]json.RawMessage, len(bodies))
	for i, b := range bodies {
		msgs[i] = json.RawMessage(b)
	}
	c := row.toConversation(msgs)
	return &c, nil
}

func (r *conversationRepo) Save(ctx context.Context, userID string, c SaveConversation, lim ConversationLimits) (*Conversation, error) {
	tx, err := r.db.BeginTxx(ctx, nil)
	if err != nil {
		return nil, err
	}
	defer func() { _ = tx.Rollback() }()

	// Lock the owner's row: saves by the same user run one at a time, so
	// the count and quota checks below cannot race. Other users are not
	// blocked.
	var one int
	err = tx.GetContext(ctx, &one, `SELECT 1 FROM users WHERE id = $1::uuid FOR UPDATE`, userID)
	if errors.Is(err, sql.ErrNoRows) {
		return nil, ErrNotFound
	}
	if err != nil {
		return nil, err
	}

	var convID string
	err = tx.GetContext(ctx, &convID, `
		SELECT id::text FROM conversations WHERE user_id = $1::uuid AND client_id = $2`, userID, c.ClientID)
	isNew := errors.Is(err, sql.ErrNoRows)
	if err != nil && !isNew {
		return nil, err
	}

	if isNew {
		var count int
		if err := tx.GetContext(ctx, &count, `SELECT count(*) FROM conversations WHERE user_id = $1::uuid`, userID); err != nil {
			return nil, err
		}
		if count >= lim.MaxConversations {
			return nil, ErrLimitReached
		}
	}

	bodies := make([]string, len(c.Messages))
	var newBytes int64
	for i, m := range c.Messages {
		bodies[i] = string(m)
		newBytes += int64(len(m))
	}
	var otherBytes int64
	if err := tx.GetContext(ctx, &otherBytes, `
		SELECT COALESCE(SUM(size_bytes), 0)
		FROM messages
		WHERE user_id = $1::uuid AND conversation_id IS DISTINCT FROM $2::uuid`, userID, nullIfEmpty(convID)); err != nil {
		return nil, err
	}
	if otherBytes+newBytes > lim.MaxMessageBytes {
		return nil, ErrQuotaExceeded
	}

	if isNew {
		err = tx.GetContext(ctx, &convID, `
			INSERT INTO conversations (user_id, client_id, title, memo, created_at, updated_at)
			VALUES ($1::uuid, $2, $3, $4::jsonb, LEAST(COALESCE($5, now()), now()), now())
			RETURNING id::text`, userID, c.ClientID, c.Title, string(c.Memo), c.CreatedAt)
	} else {
		_, err = tx.ExecContext(ctx, `
			UPDATE conversations SET title = $3, memo = $4::jsonb, updated_at = now()
			WHERE id = $1::uuid AND user_id = $2::uuid`, convID, userID, c.Title, string(c.Memo))
	}
	if err != nil {
		return nil, err
	}

	if _, err := tx.ExecContext(ctx, `
		DELETE FROM messages WHERE conversation_id = $1::uuid AND user_id = $2::uuid`, convID, userID); err != nil {
		return nil, err
	}
	if len(bodies) > 0 {
		// size_bytes is the size as sent, the same number the quota check used.
		if _, err := tx.ExecContext(ctx, `
			INSERT INTO messages (conversation_id, user_id, position, body, size_bytes)
			SELECT $1::uuid, $2::uuid, t.ord - 1, t.body::jsonb, octet_length(t.body)
			FROM unnest($3::text[]) WITH ORDINALITY AS t(body, ord)`, convID, userID, bodies); err != nil {
			return nil, err
		}
	}

	out, err := getConversation(ctx, tx, userID, c.ClientID)
	if err != nil {
		return nil, err
	}
	if err := tx.Commit(); err != nil {
		return nil, err
	}
	return out, nil
}

func (r *conversationRepo) Rename(ctx context.Context, userID, clientID, title string) (*Conversation, error) {
	res, err := r.db.ExecContext(ctx, `
		UPDATE conversations SET title = $3
		WHERE user_id = $1::uuid AND client_id = $2`, userID, clientID, title)
	if err != nil {
		return nil, err
	}
	if n, err := res.RowsAffected(); err != nil {
		return nil, err
	} else if n == 0 {
		return nil, ErrNotFound
	}
	return r.Get(ctx, userID, clientID)
}

func (r *conversationRepo) Delete(ctx context.Context, userID, clientID string) error {
	// Messages go with it (ON DELETE CASCADE).
	res, err := r.db.ExecContext(ctx, `
		DELETE FROM conversations WHERE user_id = $1::uuid AND client_id = $2`, userID, clientID)
	if err != nil {
		return err
	}
	if n, err := res.RowsAffected(); err != nil {
		return err
	} else if n == 0 {
		return ErrNotFound
	}
	return nil
}

func (row conversationRow) toConversation(msgs []json.RawMessage) Conversation {
	if msgs == nil {
		msgs = []json.RawMessage{}
	}
	return Conversation{
		ID: row.ID, ClientID: row.ClientID, Title: row.Title, Memo: json.RawMessage(row.Memo),
		CreatedAt: row.CreatedAt, UpdatedAt: row.UpdatedAt, Messages: msgs,
	}
}

func nullIfEmpty(s string) *string {
	if s == "" {
		return nil
	}
	return &s
}
