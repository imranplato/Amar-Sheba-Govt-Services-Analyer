package announcements_test

import (
	"bytes"
	"fmt"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"

	"amar_sheba/internal/testkit"
	"amar_sheba/util"
)

func TestRenamedExeAsPDFIs415(t *testing.T) {
	app := testkit.NewAnnApp(t)
	cases := []struct {
		name string
		part testkit.FilePart
	}{
		{"renamed exe", testkit.PDFPart("notice.pdf", testkit.RenamedExe)},
		{"renamed exe, upper-case name", testkit.PDFPart("NOTICE.PDF", testkit.RenamedExe)},
		{"html as pdf", testkit.PDFPart("notice.pdf", []byte("<html><script>alert(1)</script></html>"))},
		{"pdf bytes, .exe name", testkit.PDFPart("notice.exe", testkit.RealPDF)},
		{"pdf bytes, html content type", testkit.FilePart{Field: "pdf", Name: "notice.pdf", ContentType: "text/html", Data: testkit.RealPDF}},
		{"empty file", testkit.PDFPart("notice.pdf", nil)},
	}
	for _, tc := range cases {
		res := app.Admin.Multipart("POST", "/admin/announcements", testkit.AnnouncementData("published"), tc.part)
		if res.Code != http.StatusUnsupportedMediaType || res.ErrorCode(t) != util.CodeUnsupportedMedia || res.Field(t, "pdf") != "not_pdf" {
			t.Errorf("%s: %d %s, want 415 UNSUPPORTED_MEDIA pdf=not_pdf", tc.name, res.Code, res.Raw)
		}
	}
	// The same on update, and nothing was stored or changed.
	a := app.Create(t, "published", testkit.PDFPart("real.pdf", testkit.RealPDF))
	res := app.Admin.Multipart("PUT", "/admin/announcements/"+a["id"].(string), map[string]any{}, testkit.PDFPart("notice.pdf", testkit.RenamedExe))
	testkit.WantStatus(t, "update with renamed exe", res, http.StatusUnsupportedMediaType, util.CodeUnsupportedMedia)
	list := app.Admin.Get("/admin/announcements").JSON(t)
	if list["total"] != float64(1) {
		t.Errorf("total after refused uploads = %v, want 1", list["total"])
	}
	if files := app.Files(t); len(files) != 1 {
		t.Errorf("files on disk = %v, want only the real PDF", files)
	}
	got := app.Guest.Get(a["pdfUrl"].(string))
	if got.Code != http.StatusOK || got.Raw != string(testkit.RealPDF) {
		t.Errorf("real PDF after refused replacement: %d %q", got.Code, got.Raw)
	}
}

func TestPDFSizeLimitIs413(t *testing.T) {
	app := testkit.NewAnnApp(t)
	big := append(append([]byte{}, testkit.RealPDF...), bytes.Repeat([]byte("x"), 5<<20)...) // just over 5 MB
	res := app.Admin.Multipart("POST", "/admin/announcements", testkit.AnnouncementData("published"), testkit.PDFPart("big.pdf", big))
	if res.Code != http.StatusRequestEntityTooLarge || res.ErrorCode(t) != util.CodePayloadTooLarge || res.Field(t, "pdf") != "too_large" {
		t.Errorf("5 MB + 1: %d %s", res.Code, res.Raw)
	}
	huge := bytes.Repeat([]byte("x"), 8<<20) // over the whole request limit
	res = app.Admin.Multipart("POST", "/admin/announcements", testkit.AnnouncementData("published"), testkit.PDFPart("huge.pdf", huge))
	testkit.WantStatus(t, "8 MB", res, http.StatusRequestEntityTooLarge, util.CodePayloadTooLarge)

	exact := append(append([]byte{}, testkit.RealPDF...), bytes.Repeat([]byte("x"), 5<<20-len(testkit.RealPDF))...)
	res = app.Admin.Multipart("POST", "/admin/announcements", testkit.AnnouncementData("published"), testkit.PDFPart("exact.pdf", exact))
	testkit.WantStatus(t, "exactly 5 MB", res, http.StatusCreated, "")
	if n := len(app.Files(t)); n != 1 {
		t.Errorf("files on disk = %d, want 1", n)
	}
}

func TestDraftsStayHidden(t *testing.T) {
	app := testkit.NewAnnApp(t)
	draft := app.Create(t, "draft", testkit.PDFPart("draft.pdf", testkit.RealPDF))
	id, pdfURL := draft["id"].(string), draft["pdfUrl"].(string)
	published := app.Create(t, "published")

	for who, b := range map[string]*testkit.Browser{"guest": app.Guest, "user": app.User} {
		for _, path := range []string{"/announcements", "/announcements?status=draft", "/announcements?q=Passport"} {
			list := b.Get(path).JSON(t)
			items := list["items"].([]any)
			if list["total"] != float64(1) || len(items) != 1 || items[0].(map[string]any)["id"] != published["id"] {
				t.Errorf("%s %s = %v, want only the published one", who, path, list)
			}
		}
		testkit.WantStatus(t, who+" GET draft", b.Get("/announcements/"+id), http.StatusNotFound, util.CodeNotFound)
		testkit.WantStatus(t, who+" draft PDF", b.Get(pdfURL), http.StatusNotFound, util.CodeNotFound)
		testkit.WantStatus(t, who+" draft PDF download", b.Get(pdfURL+"?download=1"), http.StatusNotFound, util.CodeNotFound)
		// Same answer as an id that never existed.
		if missing := b.Get("/announcements/00000000-0000-4000-8000-000000000999"); missing.Raw != b.Get("/announcements/"+id).Raw {
			t.Errorf("%s: draft and missing answers differ", who)
		}
		// Admin routes are closed.
		if res := b.Get("/admin/announcements"); res.Code != http.StatusForbidden && res.Code != http.StatusUnauthorized {
			t.Errorf("%s admin list: %d", who, res.Code)
		}
	}

	// The admin sees the draft and its file.
	testkit.WantStatus(t, "admin GET draft", app.Admin.Get("/announcements/"+id), http.StatusOK, "")
	testkit.WantStatus(t, "admin draft PDF", app.Admin.Get(pdfURL), http.StatusOK, "")
	if l := app.Admin.Get("/admin/announcements?status=draft").JSON(t); l["total"] != float64(1) {
		t.Errorf("admin draft list = %v", l)
	}
	if l := app.Admin.Get("/admin/announcements").JSON(t); l["total"] != float64(2) {
		t.Errorf("admin full list = %v", l)
	}

	// Publishing shows it; back to draft hides it again.
	testkit.WantStatus(t, "publish", app.Admin.Patch("/admin/announcements/"+id+"/status", map[string]any{"status": "published"}), http.StatusOK, "")
	testkit.WantStatus(t, "guest after publish", app.Guest.Get("/announcements/"+id), http.StatusOK, "")
	testkit.WantStatus(t, "guest PDF after publish", app.Guest.Get(pdfURL), http.StatusOK, "")
	testkit.WantStatus(t, "unpublish", app.Admin.Patch("/admin/announcements/"+id+"/status", map[string]any{"status": "draft"}), http.StatusOK, "")
	testkit.WantStatus(t, "guest after unpublish", app.Guest.Get("/announcements/"+id), http.StatusNotFound, util.CodeNotFound)
	testkit.WantStatus(t, "guest PDF after unpublish", app.Guest.Get(pdfURL), http.StatusNotFound, util.CodeNotFound)

	// A draft made public through PUT works the same way.
	testkit.WantStatus(t, "publish via PUT", app.Admin.Multipart("PUT", "/admin/announcements/"+id, map[string]any{"status": "published"}), http.StatusOK, "")
	testkit.WantStatus(t, "guest after PUT publish", app.Guest.Get("/announcements/"+id), http.StatusOK, "")
}

func TestAnnouncementLifecycle(t *testing.T) {
	app := testkit.NewAnnApp(t)
	created := app.Create(t, "published", testkit.PDFPart(`C:\Users\x\..\নোটিশ "final"`+"\u202e"+`.pdf`, testkit.RealPDF))
	id := created["id"].(string)

	if created["hasPdf"] != true || created["pdfUrl"] != "/files/announcements/"+id+".pdf" ||
		created["pdfSize"] != float64(len(testkit.RealPDF)) || created["pdfName"] != "নোটিশ _final_.pdf" {
		t.Errorf("created = %s", testkit.MustJSON(created))
	}
	if s := created["services"].([]any); len(s) != 2 || s[0] != "passport" || s[1] != "nid" {
		t.Errorf("services = %v (duplicates must be removed)", s)
	}
	if created["updatedBy"] == nil {
		t.Errorf("admin response lacks updatedBy")
	}
	if att, ok := created["attachments"].([]any); !ok || len(att) != 0 {
		t.Errorf("attachments = %v, want []", created["attachments"])
	}
	pub := app.Guest.Get("/announcements/" + id)
	if _, leaked := pub.JSON(t)["updatedBy"]; leaked || strings.Contains(pub.Raw, "storage") {
		t.Errorf("public response leaks admin or internal fields: %s", pub.Raw)
	}

	// The file endpoint.
	f := app.Guest.Get(created["pdfUrl"].(string))
	if f.Code != http.StatusOK || f.Raw != string(testkit.RealPDF) {
		t.Fatalf("PDF: %d %q", f.Code, f.Raw)
	}
	wantHeaders := map[string]string{
		"Content-Type":            "application/pdf",
		"X-Content-Type-Options":  "nosniff",
		"X-Frame-Options":         "SAMEORIGIN",
		"Content-Security-Policy": "frame-ancestors 'self'",
	}
	for k, v := range wantHeaders {
		if got := f.Header.Get(k); got != v {
			t.Errorf("PDF %s = %q, want %q", k, got, v)
		}
	}
	if cd := f.Header.Get("Content-Disposition"); !strings.HasPrefix(cd, `inline; filename="`) || !strings.Contains(cd, "filename*=UTF-8''") || strings.ContainsAny(cd, "\r\n\u202e") {
		t.Errorf("Content-Disposition = %q", cd)
	}
	if json := app.Guest.Get("/announcements"); json.Header.Get("X-Frame-Options") != "DENY" {
		t.Errorf("other endpoints must keep X-Frame-Options DENY, got %q", json.Header.Get("X-Frame-Options"))
	}
	testkit.WantStatus(t, "guest download", app.Guest.Get(created["pdfUrl"].(string)+"?download=1"), http.StatusUnauthorized, util.CodeUnauthenticated)
	if d := app.User.Get(created["pdfUrl"].(string) + "?download=1"); d.Code != http.StatusOK || !strings.HasPrefix(d.Header.Get("Content-Disposition"), "attachment;") {
		t.Errorf("user download: %d %q", d.Code, d.Header.Get("Content-Disposition"))
	}
	rangeReq := httptest.NewRequest("GET", created["pdfUrl"].(string), nil)
	rangeReq.Header.Set("Range", "bytes=0-4")
	if r := app.Guest.Send(rangeReq); r.Code != http.StatusPartialContent || r.Raw != "%PDF-" {
		t.Errorf("Range: %d %q", r.Code, r.Raw)
	}
	testkit.WantStatus(t, "bad file name", app.Guest.Get("/files/announcements/"+id), http.StatusNotFound, util.CodeNotFound)
	testkit.WantStatus(t, "traversal", app.Guest.Get("/files/announcements/..%2f..%2fetc.pdf"), http.StatusNotFound, "")

	// Update only the English title: everything else stays.
	app.FDB.Advance(time.Minute)
	up := app.Admin.Multipart("PUT", "/admin/announcements/"+id, map[string]any{"title": []string{"পাসপোর্ট ফি", "Passport fees 2026"}})
	testkit.WantStatus(t, "update title", up, http.StatusOK, "")
	u := up.JSON(t)
	if u["title"].([]any)[1] != "Passport fees 2026" || u["summary"].([]any)[1] != "New fees\nfrom December" || u["hasPdf"] != true || u["updatedAt"] == created["updatedAt"] {
		t.Errorf("after title update = %s", up.Raw)
	}

	// Replace the PDF: the old file is deleted from disk after the commit.
	before := app.Files(t)
	newPDF := append([]byte("%PDF-1.4 new"), '\n')
	up = app.Admin.Multipart("PUT", "/admin/announcements/"+id, map[string]any{"removePdf": true}, testkit.PDFPart("new.pdf", newPDF))
	testkit.WantStatus(t, "replace pdf", up, http.StatusOK, "")
	if up.JSON(t)["hasPdf"] != true || up.JSON(t)["pdfName"] != "new.pdf" {
		t.Errorf("replace (pdf wins over removePdf) = %s", up.Raw)
	}
	after := app.Files(t)
	if len(before) != 1 || len(after) != 1 || before[0] == after[0] {
		t.Errorf("files before %v after %v: old file must be replaced", before, after)
	}
	if got := app.Guest.Get(created["pdfUrl"].(string)).Raw; got != string(newPDF) {
		t.Errorf("served after replace = %q", got)
	}

	// Remove the PDF.
	up = app.Admin.Multipart("PUT", "/admin/announcements/"+id, map[string]any{"removePdf": true})
	if c := up.JSON(t); c["hasPdf"] != false || c["pdfUrl"] != nil || c["pdfName"] != nil || c["pdfSize"] != nil {
		t.Errorf("after removePdf = %s", up.Raw)
	}
	if files := app.Files(t); len(files) != 0 {
		t.Errorf("files after removePdf = %v", files)
	}
	testkit.WantStatus(t, "PDF after remove", app.Guest.Get(created["pdfUrl"].(string)), http.StatusNotFound, util.CodeNotFound)

	// Delete removes the row and the file.
	second := app.Create(t, "published", testkit.PDFPart("b.pdf", testkit.RealPDF))
	testkit.WantStatus(t, "delete", app.Admin.Del("/admin/announcements/"+second["id"].(string)), http.StatusNoContent, "")
	testkit.WantStatus(t, "delete again", app.Admin.Del("/admin/announcements/"+second["id"].(string)), http.StatusNotFound, util.CodeNotFound)
	testkit.WantStatus(t, "GET deleted", app.Guest.Get("/announcements/"+second["id"].(string)), http.StatusNotFound, util.CodeNotFound)
	if files := app.Files(t); len(files) != 0 {
		t.Errorf("files after delete = %v", files)
	}
	testkit.WantStatus(t, "update missing", app.Admin.Multipart("PUT", "/admin/announcements/00000000-0000-4000-8000-000000000999", map[string]any{}), http.StatusNotFound, util.CodeNotFound)
	testkit.WantStatus(t, "status missing", app.Admin.Patch("/admin/announcements/00000000-0000-4000-8000-000000000999/status", map[string]any{"status": "draft"}), http.StatusNotFound, util.CodeNotFound)
	testkit.WantStatus(t, "status invalid", app.Admin.Patch("/admin/announcements/"+id+"/status", map[string]any{"status": "archived"}), http.StatusUnprocessableEntity, util.CodeValidation)

	// Every change is in the audit log, with the actor and no file contents.
	var actions []string
	for _, e := range app.FDB.AuditLog() {
		actions = append(actions, e.Action)
		if e.ActorEmail != "admin@example.com" || e.ActorID == "" {
			t.Errorf("audit entry without actor: %+v", e)
		}
		if strings.Contains(testkit.MustJSON(e.Details), "%PDF") {
			t.Errorf("audit details contain file contents: %v", e.Details)
		}
	}
	want := "announcement.create,announcement.update,announcement.update,announcement.update,announcement.create,announcement.delete"
	if got := strings.Join(actions, ","); got != want {
		t.Errorf("audit actions =\n %s\nwant\n %s", got, want)
	}
}

func TestAnnouncementListPagingAndFilters(t *testing.T) {
	app := testkit.NewAnnApp(t)
	for i := 1; i <= 12; i++ {
		d := testkit.AnnouncementData("published")
		d["date"] = fmt.Sprintf("2026-10-%02d", i)
		d["title"] = []string{"শিরোনাম", fmt.Sprintf("Notice %d", i)}
		if i%3 == 0 {
			d["services"], d["type"] = []string{"nid"}, "gazette"
		}
		testkit.WantStatus(t, "create", app.Admin.Multipart("POST", "/admin/announcements", d), http.StatusCreated, "")
	}

	l := app.Guest.Get("/announcements").JSON(t)
	items := l["items"].([]any)
	if l["total"] != float64(12) || l["page"] != float64(1) || l["pageSize"] != float64(10) || l["hasMore"] != true || len(items) != 10 {
		t.Fatalf("page 1 = total %v page %v size %v more %v len %d", l["total"], l["page"], l["pageSize"], l["hasMore"], len(items))
	}
	if items[0].(map[string]any)["date"] != "2026-10-12" || items[9].(map[string]any)["date"] != "2026-10-03" {
		t.Errorf("not newest date first: %v ... %v", items[0].(map[string]any)["date"], items[9].(map[string]any)["date"])
	}
	l = app.Guest.Get("/announcements?page=2").JSON(t)
	if len(l["items"].([]any)) != 2 || l["hasMore"] != false {
		t.Errorf("page 2 = %v", l)
	}
	if l = app.Guest.Get("/announcements?pageSize=1000").JSON(t); l["pageSize"] != float64(util.MaxPageSize) {
		t.Errorf("pageSize cap = %v", l["pageSize"])
	}
	if l = app.Guest.Get("/announcements?page=abc&pageSize=-3").JSON(t); l["page"] != float64(1) || l["pageSize"] != float64(10) {
		t.Errorf("bad paging values = page %v size %v, want defaults", l["page"], l["pageSize"])
	}
	// Every item has nid; every third one is a nid-only gazette.
	if l = app.Guest.Get("/announcements?service=nid&type=gazette").JSON(t); l["total"] != float64(4) {
		t.Errorf("service+type filter total = %v, want 4", l["total"])
	}
	if l = app.Guest.Get("/announcements?service=passport").JSON(t); l["total"] != float64(8) {
		t.Errorf("service=passport total = %v, want 8", l["total"])
	}
	if l = app.Guest.Get("/announcements?q=notice+1").JSON(t); l["total"] != float64(4) { // 1, 10, 11, 12
		t.Errorf("q=notice 1 total = %v, want 4", l["total"])
	}
	testkit.WantStatus(t, "bad service", app.Guest.Get("/announcements?service=visa"), http.StatusUnprocessableEntity, util.CodeValidation)
	testkit.WantStatus(t, "bad type", app.Guest.Get("/announcements?type=memo"), http.StatusUnprocessableEntity, util.CodeValidation)
	testkit.WantStatus(t, "bad admin status", app.Admin.Get("/admin/announcements?status=archived"), http.StatusUnprocessableEntity, util.CodeValidation)
}

func TestAnnouncementValidation(t *testing.T) {
	app := testkit.NewAnnApp(t)
	post := func(data any, files ...testkit.FilePart) testkit.Response {
		return app.Admin.Multipart("POST", "/admin/announcements", data, files...)
	}

	res := post(map[string]any{})
	testkit.WantStatus(t, "empty data", res, http.StatusUnprocessableEntity, util.CodeValidation)
	for _, f := range []string{"titleBn", "titleEn", "summaryBn", "issuerEn", "services", "type", "date"} {
		if res.Field(t, f) == "" {
			t.Errorf("empty data: no error for %s in %s", f, res.Raw)
		}
	}
	if res.Field(t, "services") != "min_one" {
		t.Errorf("services code = %q", res.Field(t, "services"))
	}

	bad := func(key string, value any) map[string]any {
		d := testkit.AnnouncementData("published")
		d[key] = value
		return d
	}
	cases := []struct {
		name  string
		data  map[string]any
		field string
		code  string
	}{
		{"javascript url", bad("sourceUrl", "javascript:alert(1)"), "sourceUrl", "scheme"},
		{"ftp url", bad("sourceUrl", "ftp://x.gov.bd"), "sourceUrl", "scheme"},
		{"url without host", bad("sourceUrl", "https://"), "sourceUrl", util.FieldInvalid},
		{"not a date", bad("date", "2026-02-30"), "date", util.FieldInvalid},
		{"short date", bad("date", "2026-1-5"), "date", util.FieldInvalid},
		{"unknown service", bad("services", []string{"visa"}), "services", util.FieldInvalid},
		{"no services", bad("services", []string{}), "services", "min_one"},
		{"unknown type", bad("type", "memo"), "type", util.FieldInvalid},
		{"bad status", bad("status", "archived"), "status", util.FieldInvalid},
		{"title too long", bad("title", []string{"ক", strings.Repeat("t", 201)}), "titleEn", util.FieldTooLong},
		{"summary too long", bad("summary", []string{strings.Repeat("ক", 1001), "x"}), "summaryBn", util.FieldTooLong},
		{"title not a pair", bad("title", []string{"only one"}), "title", util.FieldInvalid},
		{"bidi in issuer", bad("issuer", []string{"ক", "evil\u202etxt"}), "issuerEn", util.FieldInvalid},
	}
	for _, tc := range cases {
		res := post(tc.data)
		if res.Code != http.StatusUnprocessableEntity || res.Field(t, tc.field) != tc.code {
			t.Errorf("%s: %d %s, want 422 %s=%s", tc.name, res.Code, res.Raw, tc.field, tc.code)
		}
	}

	testkit.WantStatus(t, "data not JSON", app.Admin.Multipart("POST", "/admin/announcements", "not an object"), http.StatusUnprocessableEntity, util.CodeValidation)
	testkit.WantStatus(t, "unexpected part", post(testkit.AnnouncementData("draft"), testkit.FilePart{Field: "evil", Name: "x", Data: []byte("x")}), http.StatusUnprocessableEntity, util.CodeValidation)
	testkit.WantStatus(t, "two PDFs", post(testkit.AnnouncementData("draft"), testkit.PDFPart("a.pdf", testkit.RealPDF), testkit.PDFPart("b.pdf", testkit.RealPDF)), http.StatusUnprocessableEntity, util.CodeValidation)
	testkit.WantStatus(t, "JSON instead of multipart", app.Admin.Post("/admin/announcements", testkit.AnnouncementData("draft")), http.StatusUnsupportedMediaType, util.CodeUnsupportedMedia)
	testkit.WantStatus(t, "bad removeAttachmentIds", app.Admin.Multipart("PUT", "/admin/announcements/00000000-0000-4000-8000-000000000999", map[string]any{"removeAttachmentIds": []string{"../x"}}), http.StatusUnprocessableEntity, util.CodeValidation)

	// The admin's cookies alone (no bearer token) do not authorize an upload.
	req := httptest.NewRequest("POST", "/admin/announcements", strings.NewReader(""))
	req.Header.Set("Content-Type", "multipart/form-data; boundary=x")
	for _, c := range app.Admin.Cookies {
		req.AddCookie(c)
	}
	rec := httptest.NewRecorder()
	app.Admin.H.ServeHTTP(rec, req)
	if rec.Code != http.StatusUnauthorized {
		t.Errorf("upload without bearer token: %d", rec.Code)
	}

	if l := app.Admin.Get("/admin/announcements").JSON(t); l["total"] != float64(0) {
		t.Errorf("refused requests stored something: %v", l["total"])
	}
	if files := app.Files(t); len(files) != 0 {
		t.Errorf("refused requests left files: %v", files)
	}
}
