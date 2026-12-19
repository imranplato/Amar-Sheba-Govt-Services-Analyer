package testkit

import (
	"context"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"slices"
	"sort"
	"strings"
	"sync"
	"time"

	"amar_sheba/repo"
)

// FakeDB is an in-memory stand-in for the users and sessions tables, with
// the same rules the SQL enforces (unique email, cascade on delete,
// timeouts). Its clock can be moved forward to test the idle timeout.
type FakeDB struct {
	mu        sync.Mutex
	users     map[string]*repo.User
	sessions  map[string]*fakeSession // key: hex of the token hash
	rates     map[string]*fakeWindow
	convs     []*repo.Conversation // with UserID in convOwner
	convOwner map[*repo.Conversation]string
	news      []*repo.Announcement
	audit     []AuditEntry
	nextID    int
	clock     time.Time
}

type fakeSession struct {
	id, userID        string
	lastSeen, expires time.Time
}

func NewFakeDB() *FakeDB {
	return &FakeDB{
		users:     map[string]*repo.User{},
		sessions:  map[string]*fakeSession{},
		clock:     time.Date(2026, 11, 18, 12, 0, 0, 0, time.UTC),
		convOwner: map[*repo.Conversation]string{},
	}
}

func (f *FakeDB) Advance(d time.Duration) {
	f.mu.Lock()
	defer f.mu.Unlock()
	f.clock = f.clock.Add(d)
}

func (f *FakeDB) Repos() *repo.Repos {
	return &repo.Repos{Users: fakeUsers{f}, Sessions: fakeSessions{f}, RateLimits: fakeRates{f}, Conversations: fakeConversations{f}, Announcements: fakeAnnouncements{f}, Attachments: fakeAttachments{f}}
}

type fakeWindow struct {
	count int
	start time.Time
	size  time.Duration
}

type fakeRates struct{ *FakeDB }

func (f fakeRates) current(key string, window time.Duration) (*fakeWindow, time.Time) {
	start := f.clock.Truncate(window)
	if f.rates == nil {
		f.rates = map[string]*fakeWindow{}
	}
	w := f.rates[key]
	if w == nil || !w.start.Equal(start) {
		return nil, start
	}
	return w, start
}

func (f fakeRates) Hit(_ context.Context, key string, window time.Duration) (int, time.Duration, error) {
	f.mu.Lock()
	defer f.mu.Unlock()
	w, start := f.current(key, window)
	if w == nil {
		w = &fakeWindow{start: start, size: window}
		f.rates[key] = w
	}
	w.count++
	return w.count, start.Add(window).Sub(f.clock), nil
}

func (f fakeRates) Count(_ context.Context, key string, window time.Duration) (int, time.Duration, error) {
	f.mu.Lock()
	defer f.mu.Unlock()
	w, start := f.current(key, window)
	if w == nil {
		return 0, 0, nil
	}
	return w.count, start.Add(window).Sub(f.clock), nil
}

func (f fakeRates) Reset(_ context.Context, key string) error {
	f.mu.Lock()
	defer f.mu.Unlock()
	delete(f.rates, key)
	return nil
}

func (f fakeRates) DeleteExpired(context.Context) (int64, error) { return 0, nil }

func (f *FakeDB) newID() string {
	f.nextID++
	return fmt.Sprintf("00000000-0000-4000-8000-%012d", f.nextID)
}

func (f *FakeDB) SessionCount(userID string) int {
	f.mu.Lock()
	defer f.mu.Unlock()
	n := 0
	for _, s := range f.sessions {
		if s.userID == userID {
			n++
		}
	}
	return n
}

func (f *FakeDB) SetStatus(email, status string) {
	f.mu.Lock()
	defer f.mu.Unlock()
	for _, u := range f.users {
		if u.Email == email {
			u.Status = status
		}
	}
}

func copyUser(u *repo.User) *repo.User { c := *u; return &c }

type fakeUsers struct{ *FakeDB }

func (f fakeUsers) Create(_ context.Context, n repo.NewUser) (*repo.User, error) {
	f.mu.Lock()
	defer f.mu.Unlock()
	for _, u := range f.users {
		if strings.EqualFold(u.Email, n.Email) {
			return nil, repo.ErrEmailTaken
		}
	}
	u := &repo.User{
		ID: f.newID(), Name: n.Name, Email: n.Email, PasswordHash: n.PasswordHash,
		Lang: n.Lang, Role: n.Role, Status: repo.StatusActive, CreatedAt: f.clock, UpdatedAt: f.clock,
	}
	f.users[u.ID] = u
	return copyUser(u), nil
}

func (f fakeUsers) GetByID(_ context.Context, id string) (*repo.User, error) {
	f.mu.Lock()
	defer f.mu.Unlock()
	if u, ok := f.users[id]; ok {
		return copyUser(u), nil
	}
	return nil, repo.ErrNotFound
}

func (f fakeUsers) GetByEmail(_ context.Context, email string) (*repo.User, error) {
	f.mu.Lock()
	defer f.mu.Unlock()
	for _, u := range f.users {
		if strings.EqualFold(u.Email, email) {
			return copyUser(u), nil
		}
	}
	return nil, repo.ErrNotFound
}

func (f fakeUsers) UpdateProfile(_ context.Context, id string, p repo.ProfileUpdate) (*repo.User, error) {
	f.mu.Lock()
	defer f.mu.Unlock()
	u, ok := f.users[id]
	if !ok {
		return nil, repo.ErrNotFound
	}
	if p.Name != nil {
		u.Name = *p.Name
	}
	if p.Lang != nil {
		u.Lang = *p.Lang
	}
	return copyUser(u), nil
}

func (f fakeUsers) RecordLogin(_ context.Context, id string) error {
	f.mu.Lock()
	defer f.mu.Unlock()
	if u, ok := f.users[id]; ok {
		t := f.clock
		u.LastLoginAt = &t
	}
	return nil
}

func (f fakeUsers) Delete(_ context.Context, id string) error {
	f.mu.Lock()
	defer f.mu.Unlock()
	if _, ok := f.users[id]; !ok {
		return repo.ErrNotFound
	}
	delete(f.users, id)
	for k, s := range f.sessions { // ON DELETE CASCADE
		if s.userID == id {
			delete(f.sessions, k)
		}
	}
	for _, c := range append([]*repo.Conversation{}, f.convs...) {
		if f.convOwner[c] == id {
			f.dropConv(c)
		}
	}
	return nil
}

type fakeSessions struct{ *FakeDB }

func (f fakeSessions) Create(_ context.Context, n repo.NewSession) error {
	f.mu.Lock()
	defer f.mu.Unlock()
	key := hex.EncodeToString(n.TokenHash)
	if _, dup := f.sessions[key]; dup {
		return fmt.Errorf("duplicate token hash")
	}
	f.sessions[key] = &fakeSession{id: f.newID(), userID: n.UserID, lastSeen: f.clock, expires: f.clock.Add(n.MaxAge)}
	return nil
}

func (f fakeSessions) FindActive(_ context.Context, hash []byte, idle time.Duration) (*repo.Session, *repo.User, error) {
	f.mu.Lock()
	defer f.mu.Unlock()
	s, ok := f.sessions[hex.EncodeToString(hash)]
	if !ok || !s.expires.After(f.clock) || !s.lastSeen.After(f.clock.Add(-idle)) {
		return nil, nil, repo.ErrNotFound
	}
	u, ok := f.users[s.userID]
	if !ok {
		return nil, nil, repo.ErrNotFound
	}
	return &repo.Session{ID: s.id, LastSeenAt: s.lastSeen, ExpiresAt: s.expires}, copyUser(u), nil
}

func (f fakeSessions) Touch(_ context.Context, id string) error {
	f.mu.Lock()
	defer f.mu.Unlock()
	for _, s := range f.sessions {
		if s.id == id {
			s.lastSeen = f.clock
		}
	}
	return nil
}

func (f fakeSessions) DeleteByTokenHash(_ context.Context, hash []byte) error {
	f.mu.Lock()
	defer f.mu.Unlock()
	delete(f.sessions, hex.EncodeToString(hash))
	return nil
}

func (f fakeSessions) DeleteStale(_ context.Context, userID string, idle time.Duration) error {
	f.mu.Lock()
	defer f.mu.Unlock()
	for k, s := range f.sessions {
		if s.userID == userID && (!s.expires.After(f.clock) || !s.lastSeen.After(f.clock.Add(-idle))) {
			delete(f.sessions, k)
		}
	}
	return nil
}

type fakeConversations struct{ *FakeDB }

func copyConv(c *repo.Conversation) *repo.Conversation {
	out := *c
	out.Messages = append([]json.RawMessage{}, c.Messages...)
	return &out
}

func (f *FakeDB) dropConv(c *repo.Conversation) {
	for i, x := range f.convs {
		if x == c {
			f.convs = append(f.convs[:i], f.convs[i+1:]...)
			break
		}
	}
	delete(f.convOwner, c)
}

// find is the fake's "WHERE user_id = $1 AND client_id = $2".
func (f fakeConversations) find(userID, clientID string) *repo.Conversation {
	for _, c := range f.convs {
		if f.convOwner[c] == userID && c.ClientID == clientID {
			return c
		}
	}
	return nil
}

func (f fakeConversations) List(_ context.Context, userID string) ([]repo.Conversation, error) {
	f.mu.Lock()
	defer f.mu.Unlock()
	var out []repo.Conversation
	for _, c := range f.convs {
		if f.convOwner[c] == userID {
			out = append(out, *copyConv(c))
		}
	}
	sort.SliceStable(out, func(i, j int) bool { return out[i].UpdatedAt.After(out[j].UpdatedAt) })
	return out, nil
}

func (f fakeConversations) Get(_ context.Context, userID, clientID string) (*repo.Conversation, error) {
	f.mu.Lock()
	defer f.mu.Unlock()
	if c := f.find(userID, clientID); c != nil {
		return copyConv(c), nil
	}
	return nil, repo.ErrNotFound
}

func (f fakeConversations) Save(_ context.Context, userID string, s repo.SaveConversation, lim repo.ConversationLimits) (*repo.Conversation, error) {
	f.mu.Lock()
	defer f.mu.Unlock()
	if _, ok := f.users[userID]; !ok {
		return nil, repo.ErrNotFound
	}
	c := f.find(userID, s.ClientID)
	if c == nil {
		n := 0
		for _, x := range f.convs {
			if f.convOwner[x] == userID {
				n++
			}
		}
		if n >= lim.MaxConversations {
			return nil, repo.ErrLimitReached
		}
	}
	var bytes int64
	for _, x := range f.convs {
		if f.convOwner[x] == userID && x != c {
			for _, m := range x.Messages {
				bytes += int64(len(m))
			}
		}
	}
	for _, m := range s.Messages {
		bytes += int64(len(m))
	}
	if bytes > lim.MaxMessageBytes {
		return nil, repo.ErrQuotaExceeded
	}
	if c == nil {
		created := f.clock
		if s.CreatedAt != nil && s.CreatedAt.Before(f.clock) {
			created = *s.CreatedAt
		}
		c = &repo.Conversation{ID: f.newID(), ClientID: s.ClientID, CreatedAt: created}
		f.convs = append(f.convs, c)
		f.convOwner[c] = userID
	}
	c.Title, c.Memo, c.Messages, c.UpdatedAt = s.Title, s.Memo, append([]json.RawMessage{}, s.Messages...), f.clock
	return copyConv(c), nil
}

func (f fakeConversations) Rename(_ context.Context, userID, clientID, title string) (*repo.Conversation, error) {
	f.mu.Lock()
	defer f.mu.Unlock()
	c := f.find(userID, clientID)
	if c == nil {
		return nil, repo.ErrNotFound
	}
	c.Title = title
	return copyConv(c), nil
}

func (f fakeConversations) Delete(_ context.Context, userID, clientID string) error {
	f.mu.Lock()
	defer f.mu.Unlock()
	c := f.find(userID, clientID)
	if c == nil {
		return repo.ErrNotFound
	}
	f.dropConv(c)
	return nil
}

type AuditEntry struct {
	ActorID, ActorEmail, Action, EntityID string
	Details                               map[string]any
}

type fakeAnnouncements struct{ *FakeDB }

func copyAnn(a *repo.Announcement) *repo.Announcement {
	out := *a
	out.Services = append([]string{}, a.Services...)
	out.Attachments = append([]repo.StoredFile{}, a.Attachments...)
	if a.PDF != nil {
		pdf := *a.PDF
		out.PDF = &pdf
	}
	return &out
}

func (f fakeAnnouncements) find(id string) *repo.Announcement {
	for _, a := range f.news {
		if a.ID == id {
			return a
		}
	}
	return nil
}

func (f fakeAnnouncements) log(by repo.Actor, action, id string, d map[string]any) {
	f.audit = append(f.audit, AuditEntry{ActorID: by.UserID, ActorEmail: by.Email, Action: action, EntityID: id, Details: d})
}

func (f fakeAnnouncements) List(_ context.Context, flt repo.AnnouncementFilter) ([]repo.Announcement, int, error) {
	f.mu.Lock()
	defer f.mu.Unlock()
	var out []repo.Announcement
	q := strings.ToLower(flt.Q)
	for _, a := range f.news {
		switch {
		case flt.PublishedOnly && a.Status != repo.AnnouncementPublished,
			flt.Status != "" && a.Status != flt.Status,
			flt.Type != "" && a.Type != flt.Type,
			flt.Service != "" && !slices.Contains(a.Services, flt.Service),
			q != "" && !strings.Contains(strings.ToLower(strings.Join([]string{a.TitleBn, a.TitleEn, a.SummaryBn, a.SummaryEn, a.IssuerBn, a.IssuerEn}, "\n")), q):
			continue
		}
		out = append(out, *copyAnn(a))
	}
	sort.SliceStable(out, func(i, j int) bool {
		if flt.PublishedOnly {
			return out[i].Date > out[j].Date
		}
		return out[i].UpdatedAt.After(out[j].UpdatedAt)
	})
	total := len(out)
	lo, hi := min(flt.Offset, total), min(flt.Offset+flt.Limit, total)
	return out[lo:hi], total, nil
}

func (f fakeAnnouncements) Get(_ context.Context, id string) (*repo.Announcement, error) {
	f.mu.Lock()
	defer f.mu.Unlock()
	if a := f.find(id); a != nil {
		return copyAnn(a), nil
	}
	return nil, repo.ErrNotFound
}

func storedPDF(id string, n *repo.NewFile) *repo.StoredFile {
	return &repo.StoredFile{ID: id, Kind: n.Kind, DisplayName: n.DisplayName, StorageName: n.StorageName, MimeType: n.MimeType, SizeBytes: n.SizeBytes}
}

func (f fakeAnnouncements) Create(_ context.Context, in repo.AnnouncementInput, pdf *repo.NewFile, atts []repo.NewFile, by repo.Actor) (*repo.Announcement, error) {
	f.mu.Lock()
	defer f.mu.Unlock()
	if len(atts) > repo.MaxAttachments {
		return nil, repo.ErrTooManyAttachments
	}
	by_ := by.UserID
	a := &repo.Announcement{
		ID: f.newID(), TitleBn: in.TitleBn, TitleEn: in.TitleEn, SummaryBn: in.SummaryBn, SummaryEn: in.SummaryEn,
		IssuerBn: in.IssuerBn, IssuerEn: in.IssuerEn, Services: in.Services, Type: in.Type, Date: in.Date,
		SourceURL: in.SourceURL, Status: in.Status, UpdatedBy: &by_, CreatedAt: f.clock, UpdatedAt: f.clock,
	}
	if pdf != nil {
		a.PDF = storedPDF(f.newID(), pdf)
	}
	for i := range atts {
		a.Attachments = append(a.Attachments, *storedPDF(f.newID(), &atts[i]))
	}
	f.news = append(f.news, a)
	f.log(by, repo.AuditAnnouncementCreate, a.ID, map[string]any{"status": in.Status, "hasPdf": pdf != nil})
	return copyAnn(a), nil
}

func (f fakeAnnouncements) Update(_ context.Context, id string, p repo.AnnouncementPatch, by repo.Actor) (*repo.Announcement, []string, error) {
	f.mu.Lock()
	defer f.mu.Unlock()
	a := f.find(id)
	if a == nil {
		return nil, nil, repo.ErrNotFound
	}
	left := 0 // like the transaction: refuse before changing anything
	for _, x := range a.Attachments {
		if !slices.Contains(p.RemoveAttachmentIDs, x.ID) {
			left++
		}
	}
	if left+len(p.AddAttachments) > repo.MaxAttachments {
		return nil, nil, repo.ErrTooManyAttachments
	}
	set := func(dst *string, v *string) {
		if v != nil {
			*dst = *v
		}
	}
	set(&a.TitleBn, p.TitleBn)
	set(&a.TitleEn, p.TitleEn)
	set(&a.SummaryBn, p.SummaryBn)
	set(&a.SummaryEn, p.SummaryEn)
	set(&a.IssuerBn, p.IssuerBn)
	set(&a.IssuerEn, p.IssuerEn)
	set(&a.Type, p.Type)
	set(&a.Date, p.Date)
	set(&a.SourceURL, p.SourceURL)
	set(&a.Status, p.Status)
	if p.Services != nil {
		a.Services = *p.Services
	}
	var removed []string
	if a.PDF != nil && (p.NewPDF != nil || p.RemovePDF) {
		removed = append(removed, a.PDF.StorageName)
		a.PDF = nil
	}
	if p.NewPDF != nil {
		a.PDF = storedPDF(f.newID(), p.NewPDF)
	}
	kept := []repo.StoredFile{}
	for _, x := range a.Attachments {
		if slices.Contains(p.RemoveAttachmentIDs, x.ID) {
			removed = append(removed, x.StorageName)
		} else {
			kept = append(kept, x)
		}
	}
	a.Attachments = kept
	for i := range p.AddAttachments {
		a.Attachments = append(a.Attachments, *storedPDF(f.newID(), &p.AddAttachments[i]))
	}
	by_ := by.UserID
	a.UpdatedBy, a.UpdatedAt = &by_, f.clock
	f.log(by, repo.AuditAnnouncementUpdate, id, map[string]any{"fields": p.Changed()})
	return copyAnn(a), removed, nil
}

func (f fakeAnnouncements) SetStatus(_ context.Context, id, status string, by repo.Actor) (*repo.Announcement, error) {
	f.mu.Lock()
	defer f.mu.Unlock()
	a := f.find(id)
	if a == nil {
		return nil, repo.ErrNotFound
	}
	from := a.Status
	by_ := by.UserID
	a.Status, a.UpdatedBy, a.UpdatedAt = status, &by_, f.clock
	f.log(by, repo.AuditAnnouncementStatus, id, map[string]any{"from": from, "to": status})
	return copyAnn(a), nil
}

func (f fakeAnnouncements) Delete(_ context.Context, id string, by repo.Actor) ([]string, error) {
	f.mu.Lock()
	defer f.mu.Unlock()
	a := f.find(id)
	if a == nil {
		return nil, repo.ErrNotFound
	}
	f.news = slices.DeleteFunc(f.news, func(x *repo.Announcement) bool { return x == a })
	f.log(by, repo.AuditAnnouncementDelete, id, nil)
	var names []string
	if a.PDF != nil {
		names = append(names, a.PDF.StorageName)
	}
	for _, x := range a.Attachments {
		names = append(names, x.StorageName)
	}
	return names, nil
}

type fakeAttachments struct{ *FakeDB }

func (f fakeAttachments) Get(_ context.Context, id string) (*repo.StoredFile, string, error) {
	f.mu.Lock()
	defer f.mu.Unlock()
	for _, a := range f.news {
		for _, x := range a.Attachments {
			if x.ID == id {
				c := x
				return &c, a.Status, nil
			}
		}
	}
	return nil, "", repo.ErrNotFound
}

func (f *FakeDB) AuditLog() []AuditEntry {
	f.mu.Lock()
	defer f.mu.Unlock()
	return append([]AuditEntry{}, f.audit...)
}

// RateKeys lists the stored rate-limit keys (tests check they are hashed).
func (f *FakeDB) RateKeys() []string {
	f.mu.Lock()
	defer f.mu.Unlock()
	var out []string
	for k := range f.rates {
		out = append(out, k)
	}
	return out
}

// Counts returns how many users and sessions are stored.
func (f *FakeDB) Counts() (users, sessions int) {
	f.mu.Lock()
	defer f.mu.Unlock()
	return len(f.users), len(f.sessions)
}
