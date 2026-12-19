package announcements

import (
	"encoding/json"
	"net/http"
	"net/url"
	"strings"
	"time"
	"unicode/utf8"

	"amar_sheba/repo"
	"amar_sheba/util"
)

// Limits (API_CONTRACT.md section 4).
const (
	maxTitle     = 200
	maxSummary   = 1000
	maxIssuer    = 200
	maxSourceURL = 2048
	maxQuery     = 100
	// DefaultPageSize for both lists.
	DefaultPageSize = 10
)

var announcementTypes = map[string]bool{"notice": true, "gazette": true, "circular": true, "deadline": true, "press": true}

// Announcement-specific field codes.
const (
	fieldMinOne     = "min_one"
	fieldScheme     = "scheme"
	fieldTooMany    = "too_many"
	fieldUnexpected = "unexpected"
)

// dataIn is the "data" JSON part. nil = not sent: required on create,
// "leave unchanged" on update.
type dataIn struct {
	Title     *[]string `json:"title"`
	Summary   *[]string `json:"summary"`
	Issuer    *[]string `json:"issuer"`
	Services  *[]string `json:"services"`
	Type      *string   `json:"type"`
	Date      *string   `json:"date"`
	SourceURL *string   `json:"sourceUrl"`
	Status    *string   `json:"status"`

	// Update only.
	RemovePDF           bool     `json:"removePdf"`
	RemoveAttachmentIDs []string `json:"removeAttachmentIds"`
}

// parseData decodes and validates the data JSON into a patch with cleaned
// values; on create every field ends up set (or reported).
func parseData(raw []byte, create bool) (*repo.AnnouncementPatch, util.Fields) {
	fields := util.Fields{}
	var in dataIn
	if len(raw) == 0 {
		raw = []byte("{}")
	}
	if err := json.Unmarshal(raw, &in); err != nil {
		fields.Add("data", util.FieldInvalid)
		return nil, fields
	}
	p := &repo.AnnouncementPatch{RemovePDF: in.RemovePDF}

	p.TitleBn, p.TitleEn = textPair(fields, "title", in.Title, maxTitle, false, create)
	p.SummaryBn, p.SummaryEn = textPair(fields, "summary", in.Summary, maxSummary, true, create)
	p.IssuerBn, p.IssuerEn = textPair(fields, "issuer", in.Issuer, maxIssuer, false, create)

	if in.Services != nil || create {
		var list []string
		if in.Services != nil {
			list = *in.Services
		}
		seen := map[string]bool{}
		clean := []string{}
		for _, s := range list {
			if !util.IsServiceID(s) {
				fields.Add("services", util.FieldInvalid)
				break
			}
			if !seen[s] {
				seen[s] = true
				clean = append(clean, s)
			}
		}
		if len(clean) == 0 {
			fields.Add("services", fieldMinOne)
		}
		p.Services = &clean
	}

	if in.Type != nil || create {
		t := ""
		if in.Type != nil {
			t = strings.TrimSpace(*in.Type)
		}
		if t == "" {
			fields.Add("type", util.FieldRequired)
		} else if !announcementTypes[t] {
			fields.Add("type", util.FieldInvalid)
		}
		p.Type = &t
	}

	if in.Date != nil || create {
		d := ""
		if in.Date != nil {
			d = strings.TrimSpace(*in.Date)
		}
		if d == "" {
			fields.Add("date", util.FieldRequired)
		} else if parsed, err := time.Parse("2006-01-02", d); err != nil || parsed.Format("2006-01-02") != d {
			fields.Add("date", util.FieldInvalid) // e.g. 2026-02-30 or 2026-1-5
		}
		p.Date = &d
	}

	if in.SourceURL != nil || create {
		u := ""
		if in.SourceURL != nil {
			u = strings.TrimSpace(*in.SourceURL)
		}
		if code := checkSourceURL(u); code != "" {
			fields.Add("sourceUrl", code)
		}
		p.SourceURL = &u
	}

	if in.Status != nil || create {
		s := repo.AnnouncementDraft
		if in.Status != nil {
			s = *in.Status
		}
		if s != repo.AnnouncementDraft && s != repo.AnnouncementPublished {
			fields.Add("status", util.FieldInvalid)
		}
		p.Status = &s
	}

	if len(in.RemoveAttachmentIDs) > 20 {
		fields.Add("removeAttachmentIds", fieldTooMany)
	}
	for _, id := range in.RemoveAttachmentIDs {
		if !util.IsUUID(id) {
			fields.Add("removeAttachmentIds", util.FieldInvalid)
			break
		}
	}
	p.RemoveAttachmentIDs = in.RemoveAttachmentIDs
	return p, fields
}

// textPair validates a [bn, en] field. Errors are titleBn, titleEn, ...
func textPair(fields util.Fields, name string, v *[]string, max int, multiline, required bool) (*string, *string) {
	if v == nil {
		if required {
			fields.Add(name+"Bn", util.FieldRequired)
			fields.Add(name+"En", util.FieldRequired)
		}
		return nil, nil
	}
	if len(*v) != 2 {
		fields.Add(name, util.FieldInvalid)
		return nil, nil
	}
	out := [2]*string{}
	for i, lang := range []string{"Bn", "En"} {
		s := cleanText((*v)[i], multiline)
		switch {
		case s == "":
			fields.Add(name+lang, util.FieldRequired)
		case utf8.RuneCountInString(s) > max:
			fields.Add(name+lang, util.FieldTooLong)
		case !isSafeMultiline(s, multiline):
			fields.Add(name+lang, util.FieldInvalid)
		}
		out[i] = &s
	}
	return out[0], out[1]
}

// cleanText trims; single-line fields collapse spaces, multi-line fields
// keep their line breaks (normalized to \n).
func cleanText(s string, multiline bool) string {
	if !multiline {
		return util.CleanName(s)
	}
	s = strings.ReplaceAll(strings.ReplaceAll(s, "\r\n", "\n"), "\r", "\n")
	return strings.TrimSpace(s)
}

func isSafeMultiline(s string, multiline bool) bool {
	if multiline {
		s = strings.ReplaceAll(s, "\n", " ")
	}
	return util.IsSafeText(s)
}

// checkSourceURL: empty, or an http/https URL with a host.
func checkSourceURL(s string) string {
	if s == "" {
		return ""
	}
	if len(s) > maxSourceURL {
		return util.FieldTooLong
	}
	u, err := url.Parse(s)
	if err != nil || strings.ContainsAny(s, " \t\r\n") || !util.IsSafeText(s) {
		return util.FieldInvalid
	}
	if scheme := strings.ToLower(u.Scheme); scheme != "http" && scheme != "https" {
		return fieldScheme
	}
	if u.Host == "" || u.User != nil {
		return util.FieldInvalid
	}
	return ""
}

func toInput(p *repo.AnnouncementPatch) repo.AnnouncementInput {
	return repo.AnnouncementInput{
		TitleBn: *p.TitleBn, TitleEn: *p.TitleEn, SummaryBn: *p.SummaryBn, SummaryEn: *p.SummaryEn,
		IssuerBn: *p.IssuerBn, IssuerEn: *p.IssuerEn, Services: *p.Services,
		Type: *p.Type, Date: *p.Date, SourceURL: *p.SourceURL, Status: *p.Status,
	}
}

// parseFilter reads the list query. Unknown filter values are 422; bad
// paging values fall back to defaults (contract). status is admin only.
func parseFilter(r *http.Request, admin bool) (repo.AnnouncementFilter, util.Page, util.Fields) {
	q := r.URL.Query()
	fields := util.Fields{}
	page := util.ParsePage(r, DefaultPageSize)
	f := repo.AnnouncementFilter{PublishedOnly: !admin, Limit: page.PageSize, Offset: page.Offset()}

	if s := q.Get("service"); s != "" {
		if !util.IsServiceID(s) {
			fields.Add("service", util.FieldInvalid)
		}
		f.Service = s
	}
	if t := q.Get("type"); t != "" {
		if !announcementTypes[t] {
			fields.Add("type", util.FieldInvalid)
		}
		f.Type = t
	}
	if admin {
		if s := q.Get("status"); s != "" {
			if s != repo.AnnouncementDraft && s != repo.AnnouncementPublished {
				fields.Add("status", util.FieldInvalid)
			}
			f.Status = s
		}
	}
	search := util.CleanName(q.Get("q"))
	if rs := []rune(search); len(rs) > maxQuery {
		search = string(rs[:maxQuery])
	}
	f.Q = search
	return f, page, fields
}
