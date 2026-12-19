package attachments_test

import (
	"bytes"
	"fmt"
	"net/http"
	"strings"
	"testing"

	"archive/zip"
	"encoding/binary"
	"hash/crc32"
	"image"
	"image/color"
	"image/jpeg"
	"image/png"

	"amar_sheba/internal/testkit"
	"amar_sheba/util"
)

func testImage(w, h int) image.Image {
	img := image.NewRGBA(image.Rect(0, 0, w, h))
	for y := 0; y < h; y++ {
		for x := 0; x < w; x++ {
			img.Set(x, y, color.RGBA{uint8(x), uint8(y), 200, 255})
		}
	}
	return img
}

func pngFile(w, h int) []byte {
	var b bytes.Buffer
	png.Encode(&b, testImage(w, h))
	return b.Bytes()
}

// pngWithSecrets adds a tEXt chunk and data after IEND, both of which the
// re-encoding must drop.
func pngWithSecrets() []byte {
	b := pngFile(8, 8)
	iend := bytes.LastIndex(b, []byte("IEND")) - 4
	chunk := func(typ, data string) []byte {
		var c bytes.Buffer
		binary.Write(&c, binary.BigEndian, uint32(len(data)))
		c.WriteString(typ + data)
		binary.Write(&c, binary.BigEndian, crc32.ChecksumIEEE([]byte(typ+data)))
		return c.Bytes()
	}
	out := append([]byte{}, b[:iend]...)
	out = append(out, chunk("tEXt", "Comment\x00GPS-SECRET")...)
	out = append(out, b[iend:]...)
	return append(out, []byte("<script>alert(1)</script>")...)
}

// jpegWithExif puts an EXIF segment with a fake location right after SOI.
func jpegWithExif() []byte {
	var b bytes.Buffer
	jpeg.Encode(&b, testImage(16, 16), nil)
	raw := b.Bytes()
	payload := []byte("Exif\x00\x00GPS-SECRET 23.81N 90.41E")
	seg := []byte{0xFF, 0xE1, byte((len(payload) + 2) >> 8), byte(len(payload) + 2)}
	return append(append(append([]byte{}, raw[:2]...), append(seg, payload...)...), raw[2:]...)
}

// xlsxFile builds a zip with the given entries (name -> content).
func xlsxFile(entries map[string]string) []byte {
	var b bytes.Buffer
	zw := zip.NewWriter(&b)
	for name, content := range entries {
		w, _ := zw.Create(name)
		w.Write([]byte(content))
	}
	zw.Close()
	return b.Bytes()
}

func goodXLSX() []byte {
	return xlsxFile(map[string]string{
		"[Content_Types].xml":      `<Types><Override ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/></Types>`,
		"xl/workbook.xml":          `<workbook/>`,
		"xl/worksheets/sheet1.xml": `<worksheet/>`,
	})
}

func attPart(name string, data []byte) testkit.FilePart {
	return testkit.FilePart{Field: "attachments", Name: name, ContentType: "application/octet-stream", Data: data}
}

func TestRenamedExeAsImageIsRefused(t *testing.T) {
	app := testkit.NewAnnApp(t)
	for _, name := range []string{"chart.png", "photo.jpg", "photo.jpeg", "pic.webp", "fees.xlsx", "CHART.PNG"} {
		res := app.Admin.Multipart("POST", "/admin/announcements", testkit.AnnouncementData("published"), attPart(name, testkit.RenamedExe))
		if res.Code != http.StatusUnsupportedMediaType || res.ErrorCode(t) != util.CodeUnsupportedMedia || res.Field(t, "attachments") != "type" {
			t.Errorf("renamed exe as %s: %d %s, want 415 attachments=type", name, res.Code, res.Raw)
		}
	}
	// The client's Content-Type does not help either.
	lie := testkit.FilePart{Field: "attachments", Name: "chart.png", ContentType: "image/png", Data: testkit.RenamedExe}
	testkit.WantStatus(t, "exe with image/png type", app.Admin.Multipart("POST", "/admin/announcements", testkit.AnnouncementData("published"), lie), http.StatusUnsupportedMediaType, util.CodeUnsupportedMedia)
	// An exe hidden behind a PNG signature still fails: it does not decode.
	fake := append([]byte("\x89PNG\r\n\x1a\n"), testkit.RenamedExe...)
	testkit.WantStatus(t, "exe behind PNG signature", app.Admin.Multipart("POST", "/admin/announcements", testkit.AnnouncementData("published"), attPart("chart.png", fake)), http.StatusUnsupportedMediaType, util.CodeUnsupportedMedia)

	if l := app.Admin.Get("/admin/announcements").JSON(t); l["total"] != float64(0) {
		t.Errorf("refused uploads stored an announcement: %v", l["total"])
	}
	if files := app.Files(t); len(files) != 0 {
		t.Errorf("refused uploads left files: %v", files)
	}
}

func TestAttachmentTypeRules(t *testing.T) {
	app := testkit.NewAnnApp(t)
	cases := []struct {
		name   string
		part   testkit.FilePart
		status int
		reason string
	}{
		{"png named .jpg", attPart("chart.jpg", pngFile(4, 4)), 415, "type"},
		{"jpeg named .png", attPart("chart.png", jpegWithExif()), 415, "type"},
		{"webp named .png", attPart("chart.png", testkit.WebP(t)), 415, "type"},
		{"xlsx named .xls", attPart("fees.xls", goodXLSX()), 415, "type"},
		{"xlsx named .xlsm", attPart("fees.xlsm", goodXLSX()), 415, "type"},
		{"xlsx named .csv", attPart("fees.csv", goodXLSX()), 415, "type"},
		{"gif", attPart("anim.gif", []byte("GIF89a\x01\x00\x01\x00\x00\x00\x00;")), 415, "type"},
		{"svg", attPart("logo.png", []byte(`<svg xmlns="http://www.w3.org/2000/svg"><script>alert(1)</script></svg>`)), 415, "type"},
		{"old .xls (OLE)", attPart("fees.xls", []byte("\xD0\xCF\x11\xE0\xA1\xB1\x1A\xE1rest")), 415, "type"},
		{"csv", attPart("fees.csv", []byte("a,b\n1,2\n")), 415, "type"},
		{"pdf as attachment", attPart("notice.pdf", testkit.RealPDF), 415, "type"},
		{"broken png", attPart("chart.png", []byte("\x89PNG\r\n\x1a\nbroken")), 415, "invalid"},
		{"7000 px wide", attPart("wide.png", pngFile(7000, 1)), 413, "too_large"},
		{"file over 5 MB", attPart("big.png", append(pngFile(2, 2), bytes.Repeat([]byte{0}, 5<<20)...)), 413, "too_large"},
		{"zip that is not a workbook", attPart("fees.xlsx", xlsxFile(map[string]string{"readme.txt": "hi"})), 415, "invalid"},
		{"workbook with macros", attPart("fees.xlsx", xlsxFile(map[string]string{
			"[Content_Types].xml": "<Types/>", "xl/workbook.xml": "<workbook/>", "xl/vbaProject.bin": "macro",
		})), 415, "type"},
		{"macro-enabled content type", attPart("fees.xlsx", xlsxFile(map[string]string{
			"[Content_Types].xml": `<Types><Override ContentType="application/vnd.ms-excel.sheet.macroEnabled.main+xml"/></Types>`, "xl/workbook.xml": "<workbook/>",
		})), 415, "type"},
		{"zip bomb (60 MB inside)", attPart("fees.xlsx", xlsxFile(map[string]string{
			"[Content_Types].xml": "<Types/>", "xl/workbook.xml": "<workbook/>", "xl/big.xml": strings.Repeat("0", 60<<20),
		})), 415, "invalid"},
		{"compression ratio", attPart("fees.xlsx", xlsxFile(map[string]string{
			"[Content_Types].xml": "<Types/>", "xl/workbook.xml": "<workbook/>", "xl/zeros.xml": strings.Repeat("0", 4<<20),
		})), 415, "invalid"},
	}
	many := map[string]string{"[Content_Types].xml": "<Types/>", "xl/workbook.xml": "<workbook/>"}
	for i := 0; i < 1001; i++ {
		many[fmt.Sprintf("xl/e%d.xml", i)] = "x"
	}
	cases = append(cases, struct {
		name   string
		part   testkit.FilePart
		status int
		reason string
	}{"1001 zip entries", attPart("fees.xlsx", xlsxFile(many)), 415, "invalid"})

	for _, tc := range cases {
		res := app.Admin.Multipart("POST", "/admin/announcements", testkit.AnnouncementData("published"), tc.part)
		if res.Code != tc.status || res.Field(t, "attachments") != tc.reason {
			t.Errorf("%s: %d %s, want %d attachments=%s", tc.name, res.Code, res.Raw, tc.status, tc.reason)
		}
	}
	if files := app.Files(t); len(files) != 0 {
		t.Errorf("refused uploads left files: %v", files)
	}
}

func TestAttachmentsAreCleanedAndServed(t *testing.T) {
	app := testkit.NewAnnApp(t)
	created := app.Create(t, "published",
		testkit.PDFPart("notice.pdf", testkit.RealPDF),
		attPart("fees.xlsx", goodXLSX()),
		attPart("map.png", pngWithSecrets()),
		attPart("photo.JPEG", jpegWithExif()),
		attPart("chart.webp", testkit.WebP(t)),
	)
	atts := created["attachments"].([]any)
	if len(atts) != 4 || created["hasPdf"] != true {
		t.Fatalf("created = %s", testkit.MustJSON(created))
	}
	byName := map[string]map[string]any{}
	for _, a := range atts {
		m := a.(map[string]any)
		byName[m["name"].(string)] = m
		if !strings.HasPrefix(m["url"].(string), "/files/announcements/attachments/") || m["url"] != "/files/announcements/attachments/"+m["id"].(string) {
			t.Errorf("url = %v", m["url"])
		}
	}
	want := map[string][2]string{
		"fees.xlsx": {"excel", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"},
		"map.png":   {"image", "image/png"},
		"photo.jpg": {"image", "image/jpeg"},
		"chart.png": {"image", "image/png"}, // WebP is stored as PNG (D1)
	}
	for name, kv := range want {
		m := byName[name]
		if m == nil || m["kind"] != kv[0] || m["mime"] != kv[1] {
			t.Errorf("%s = %v, want kind %s mime %s (got names %v)", name, m, kv[0], kv[1], keys(byName))
		}
	}

	get := func(name string) testkit.Response {
		t.Helper()
		res := app.Guest.Get(byName[name]["url"].(string))
		if res.Code != http.StatusOK {
			t.Fatalf("GET %s: %d %s", name, res.Code, res.Raw)
		}
		if res.Header.Get("X-Content-Type-Options") != "nosniff" || res.Header.Get("Content-Type") != byName[name]["mime"] {
			t.Errorf("%s headers = %v", name, res.Header)
		}
		if size := byName[name]["size"].(float64); int(size) != len(res.Raw) {
			t.Errorf("%s size %v, served %d bytes", name, size, len(res.Raw))
		}
		return res
	}

	// Excel: original bytes, always a download, never framed.
	x := get("fees.xlsx")
	if x.Raw != string(goodXLSX()) && !bytes.HasPrefix([]byte(x.Raw), []byte("PK\x03\x04")) {
		t.Errorf("xlsx body changed")
	}
	if !strings.HasPrefix(x.Header.Get("Content-Disposition"), "attachment;") || x.Header.Get("X-Frame-Options") != "DENY" {
		t.Errorf("xlsx: disposition %q frame %q", x.Header.Get("Content-Disposition"), x.Header.Get("X-Frame-Options"))
	}

	// Images: re-encoded, inline, metadata and trailing data gone.
	for _, name := range []string{"map.png", "photo.jpg", "chart.png"} {
		res := get(name)
		body := []byte(res.Raw)
		if bytes.Contains(body, []byte("GPS-SECRET")) || bytes.Contains(body, []byte("Exif")) || bytes.Contains(body, []byte("<script>")) {
			t.Errorf("%s still has metadata or trailing data", name)
		}
		if _, format, err := image.Decode(bytes.NewReader(body)); err != nil || (format != "png" && format != "jpeg") {
			t.Errorf("%s does not decode: %v %s", name, err, format)
		}
		if !strings.HasPrefix(res.Header.Get("Content-Disposition"), "inline;") || !strings.Contains(res.Header.Get("Content-Security-Policy"), "default-src 'none'") {
			t.Errorf("%s: disposition %q csp %q", name, res.Header.Get("Content-Disposition"), res.Header.Get("Content-Security-Policy"))
		}
	}
	if !bytes.HasPrefix([]byte(get("chart.png").Raw), []byte("\x89PNG")) {
		t.Error("WebP was not stored as PNG")
	}

	// Download needs a session; the PDF id is not an attachment id.
	url := byName["map.png"]["url"].(string)
	testkit.WantStatus(t, "guest download", app.Guest.Get(url+"?download=1"), http.StatusUnauthorized, util.CodeUnauthenticated)
	if d := app.User.Get(url + "?download=1"); d.Code != http.StatusOK || !strings.HasPrefix(d.Header.Get("Content-Disposition"), "attachment;") {
		t.Errorf("user download: %d %q", d.Code, d.Header.Get("Content-Disposition"))
	}
	testkit.WantStatus(t, "unknown attachment", app.Guest.Get("/files/announcements/attachments/00000000-0000-4000-8000-000000000999"), http.StatusNotFound, util.CodeNotFound)
	testkit.WantStatus(t, "bad attachment id", app.Guest.Get("/files/announcements/attachments/..%2f..%2fx"), http.StatusNotFound, "")

	// A draft's attachments are hidden from everyone but admins.
	id := created["id"].(string)
	app.Admin.Patch("/admin/announcements/"+id+"/status", map[string]any{"status": "draft"})
	for _, b := range []*testkit.Browser{app.Guest, app.User} {
		testkit.WantStatus(t, "draft attachment", b.Get(url), http.StatusNotFound, util.CodeNotFound)
	}
	testkit.WantStatus(t, "admin draft attachment", app.Admin.Get(url), http.StatusOK, "")

	// Removing an attachment deletes its file; delete removes the rest.
	if n := len(app.Files(t)); n != 5 {
		t.Fatalf("files on disk = %d, want 5", n)
	}
	up := app.Admin.Multipart("PUT", "/admin/announcements/"+id, map[string]any{"removeAttachmentIds": []string{byName["map.png"]["id"].(string)}})
	if up.Code != http.StatusOK || len(up.JSON(t)["attachments"].([]any)) != 3 {
		t.Fatalf("remove attachment: %d %s", up.Code, up.Raw)
	}
	if n := len(app.Files(t)); n != 4 {
		t.Errorf("files after removal = %d, want 4", n)
	}
	testkit.WantStatus(t, "removed attachment", app.Admin.Get(url), http.StatusNotFound, util.CodeNotFound)
	testkit.WantStatus(t, "delete", app.Admin.Del("/admin/announcements/"+id), http.StatusNoContent, "")
	if files := app.Files(t); len(files) != 0 {
		t.Errorf("files after delete = %v", files)
	}

	for _, e := range app.FDB.AuditLog() {
		if s := testkit.MustJSON(e.Details); strings.Contains(s, "GPS-SECRET") || strings.Contains(s, "PK") {
			t.Errorf("audit details contain file contents: %s", s)
		}
	}
}

func TestAtMostFiveAttachments(t *testing.T) {
	app := testkit.NewAnnApp(t)
	six := []testkit.FilePart{}
	for i := 0; i < 6; i++ {
		six = append(six, attPart(fmt.Sprintf("p%d.png", i), pngFile(2, 2)))
	}
	res := app.Admin.Multipart("POST", "/admin/announcements", testkit.AnnouncementData("draft"), six...)
	if res.Code != http.StatusUnprocessableEntity || res.ErrorCode(t) != util.CodeValidation || res.Field(t, "attachments") != "too_many" {
		t.Errorf("6 attachments: %d %s", res.Code, res.Raw)
	}

	a := app.Create(t, "draft", six[:4]...)
	id := a["id"].(string)
	path := "/admin/announcements/" + id
	// 4 + 2 = 6: refused, and nothing changed or left on disk.
	res = app.Admin.Multipart("PUT", path, map[string]any{"title": []string{"ক", "Changed"}}, six[4], six[5])
	if res.Code != http.StatusUnprocessableEntity || res.Field(t, "attachments") != "too_many" {
		t.Errorf("4 + 2: %d %s", res.Code, res.Raw)
	}
	if got := app.Admin.Get("/announcements/" + id).JSON(t); got["title"].([]any)[1] != "Passport fee" || len(got["attachments"].([]any)) != 4 {
		t.Errorf("refused update changed the announcement: %v", got)
	}
	if n := len(app.Files(t)); n != 4 {
		t.Errorf("files after refused update = %d, want 4", n)
	}
	// Removing one first makes room: 4 - 1 + 2 = 5.
	first := a["attachments"].([]any)[0].(map[string]any)["id"].(string)
	res = app.Admin.Multipart("PUT", path, map[string]any{"removeAttachmentIds": []string{first}}, six[4], six[5])
	if res.Code != http.StatusOK || len(res.JSON(t)["attachments"].([]any)) != 5 {
		t.Errorf("4 - 1 + 2: %d %s", res.Code, res.Raw)
	}
	if n := len(app.Files(t)); n != 5 {
		t.Errorf("files = %d, want 5", n)
	}
}

// TestAttachmentsSwitchOff: ATTACHMENTS_ENABLED=false refuses uploads,
// hides existing attachments and their files, and leaves the PDF working.
func TestAttachmentsSwitchOff(t *testing.T) {
	app := testkit.NewAnnApp(t)
	a := app.Create(t, "published", testkit.PDFPart("notice.pdf", testkit.RealPDF), attPart("map.png", pngFile(4, 4)))
	attURL := a["attachments"].([]any)[0].(map[string]any)["url"].(string)

	off := testkit.AnnServer(app.FDB, app.Dir, false)
	admin, guest := testkit.NewBrowser(t, off), testkit.NewBrowser(t, off)
	admin.Cookies, guest.Cookies = app.Admin.Cookies, app.Guest.Cookies
	admin.Token, guest.Token = app.Admin.Token, app.Guest.Token

	res := admin.Multipart("POST", "/admin/announcements", testkit.AnnouncementData("published"), attPart("map.png", pngFile(4, 4)))
	if res.Code != http.StatusUnprocessableEntity || res.ErrorCode(t) != util.CodeAttachmentsOff || res.Field(t, "attachments") != "disabled" {
		t.Errorf("upload while off: %d %s", res.Code, res.Raw)
	}
	testkit.WantStatus(t, "PDF-only create while off", admin.Multipart("POST", "/admin/announcements", testkit.AnnouncementData("published"), testkit.PDFPart("n.pdf", testkit.RealPDF)), http.StatusCreated, "")

	got := guest.Get("/announcements/" + a["id"].(string)).JSON(t)
	if len(got["attachments"].([]any)) != 0 || got["hasPdf"] != true {
		t.Errorf("while off = %v, want no attachments but the PDF", got)
	}
	testkit.WantStatus(t, "attachment URL while off", guest.Get(attURL), http.StatusNotFound, util.CodeNotFound)
	testkit.WantStatus(t, "PDF while off", guest.Get(a["pdfUrl"].(string)), http.StatusOK, "")

	// Switching back on shows it again: nothing was deleted.
	testkit.WantStatus(t, "attachment after switching on", app.Guest.Get(attURL), http.StatusOK, "")
}

func keys(m map[string]map[string]any) []string {
	var out []string
	for k := range m {
		out = append(out, k)
	}
	return out
}
