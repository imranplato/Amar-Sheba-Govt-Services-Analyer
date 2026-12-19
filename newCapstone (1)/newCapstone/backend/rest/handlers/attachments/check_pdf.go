package attachments

import (
	"bytes"
	"mime"
	"net/http"
	"path/filepath"
	"strings"

	"amar_sheba/infra/storage"
	"amar_sheba/repo"
	"amar_sheba/util"
)

// pdfSignature is how every PDF starts.
var pdfSignature = []byte("%PDF-")

// CheckPDF accepts the upload only if all three hold: the name ends in
// .pdf, the part says it is a PDF, and the content really starts with
// "%PDF-". A renamed program (MZ...) fails the content check. On failure
// it writes 415 UNSUPPORTED_MEDIA with { "pdf": "not_pdf" }.
func CheckPDF(w http.ResponseWriter, u *Upload) (*repo.NewFile, []byte, bool) {
	mt, _, _ := mime.ParseMediaType(u.ContentType)
	switch {
	case strings.ToLower(filepath.Ext(baseName(u.FileName))) != ".pdf",
		mt != "application/pdf" && mt != "application/x-pdf",
		!bytes.HasPrefix(u.Data, pdfSignature):
		util.SendErrorFields(w, http.StatusUnsupportedMediaType, util.CodeUnsupportedMedia,
			"The file must be a PDF", util.Fields{"pdf": FieldNotPDF})
		return nil, nil, false
	}
	return &repo.NewFile{
		Kind: repo.KindPDF, DisplayName: sanitizeFileName(u.FileName, ".pdf"),
		StorageName: storage.NewName("pdf"), MimeType: "application/pdf", SizeBytes: int64(len(u.Data)),
	}, u.Data, true
}
