package testkit

import (
	"bytes"
	_ "embed"
	"net/http"
	"os"
	"testing"

	"amar_sheba/repo"
	"amar_sheba/rest"
)

var RealPDF = []byte("%PDF-1.7\n1 0 obj << /Type /Catalog >> endobj\n%%EOF\n")

// RenamedExe is a Windows program (MZ header) uploaded as "notice.pdf".
var RenamedExe = append([]byte("MZ\x90\x00\x03\x00\x00\x00\x04\x00\x00\x00\xff\xff"), bytes.Repeat([]byte{0}, 64)...)

func PDFPart(name string, data []byte) FilePart {
	return FilePart{Field: "pdf", Name: name, ContentType: "application/pdf", Data: data}
}

func AnnouncementData(status string) map[string]any {
	return map[string]any{
		"title":     []string{"পাসপোর্ট ফি", "Passport fee"},
		"summary":   []string{"নতুন ফি", "New fees\nfrom December"},
		"issuer":    []string{"অধিদপ্তর", "Department of Immigration"},
		"services":  []string{"passport", "passport", "nid"},
		"type":      "notice",
		"date":      "2026-11-10",
		"sourceUrl": "https://dip.gov.bd/notice",
		"status":    status,
	}
}

type AnnApp struct {
	FDB          *FakeDB
	Admin, Guest *Browser
	User         *Browser
	Dir          string
}

// NewAnnApp starts a server with attachments on (the production default),
// an admin, a normal user and a guest.
func NewAnnApp(t *testing.T) *AnnApp {
	t.Helper()
	fdb, dir := NewFakeDB(), t.TempDir()
	h := AnnServer(fdb, dir, true)
	app := &AnnApp{FDB: fdb, Admin: NewBrowser(t, h), Guest: NewBrowser(t, h), User: NewBrowser(t, h), Dir: dir}
	MakeAdmin(t, fdb, app.Admin)
	SignIn(t, fdb, app.User, "user@example.com", repo.RoleUser)
	return app
}

// AnnServer builds a server on an existing fake database and upload
// directory, so a test can restart it with ATTACHMENTS_ENABLED changed.
func AnnServer(fdb *FakeDB, dir string, attachments bool) http.Handler {
	cnf := TestConfig()
	cnf.UploadDir, cnf.AttachmentsEnabled = dir, attachments
	return rest.NewServer(cnf, FakePinger{}, fdb.Repos()).Handler()
}

func (a *AnnApp) Files(t *testing.T) []string {
	t.Helper()
	entries, err := os.ReadDir(a.Dir)
	if err != nil && !os.IsNotExist(err) {
		t.Fatal(err)
	}
	var names []string
	for _, e := range entries {
		names = append(names, e.Name())
	}
	return names
}

func (a *AnnApp) Create(t *testing.T, status string, files ...FilePart) map[string]any {
	t.Helper()
	res := a.Admin.Multipart("POST", "/admin/announcements", AnnouncementData(status), files...)
	if res.Code != http.StatusCreated {
		t.Fatalf("create: %d %s", res.Code, res.Raw)
	}
	return res.JSON(t)
}

// WebP returns a small real WebP image (from golang.org/x/image's test
// data), for the WebP-to-PNG tests.
func WebP(t *testing.T) []byte {
	t.Helper()
	return webpData
}

//go:embed testdata/blue-purple-pink.lossless.webp
var webpData []byte
