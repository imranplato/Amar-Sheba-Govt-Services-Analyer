package attachments

import (
	_ "golang.org/x/image/webp" // registers the WebP decoder (DecodeConfig and Decode)

	"archive/zip"
	"bytes"
	"image"
	"image/jpeg"
	"image/png"
	"io"
	"net/http"
	"path"
	"path/filepath"
	"strings"

	"amar_sheba/infra/storage"
	"amar_sheba/repo"
	"amar_sheba/util"
)

// Attachment rules (API_CONTRACT_SHOWCASE.md section 4, DECISIONS.md D1, D2).
const (
	// MaxImageSide is the largest width or height accepted.
	MaxImageSide = 6000
	// XLSX zip limits, against zip bombs.
	maxZipEntries      = 1000
	maxZipUncompressed = 50 << 20
	maxZipRatio        = 100 // per entry, uncompressed / compressed
	jpegQuality        = 90
)

const (
	mimeXLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
	mimePNG  = "image/png"
	mimeJPEG = "image/jpeg"
)

// Field codes for refused uploads, shared with the announcements form.
const (
	FieldType     = "type"      // 415: not an allowed type, or the name does not match the content
	FieldDisabled = "disabled"  // 422: ATTACHMENTS_ENABLED=false
	FieldNotPDF   = "not_pdf"   // 415: the pdf part is not a PDF
	FieldTooLarge = "too_large" // 413: over MAX_FILE_BYTES or 6000 pixels
)

// imageSlots limits how many images are decoded at once: a 6000 x 6000
// image needs about 144 MB while it is re-encoded.
var imageSlots = make(chan struct{}, 2)

// detected is what the content really is.
type detected struct {
	kind, mime, storeExt string
	exts                 []string // names it may have
}

var (
	typeXLSX = detected{repo.KindExcel, mimeXLSX, "xlsx", []string{".xlsx"}}
	typePNG  = detected{repo.KindImage, mimePNG, "png", []string{".png"}}
	typeJPEG = detected{repo.KindImage, mimeJPEG, "jpg", []string{".jpg", ".jpeg"}}
	typeWebP = detected{repo.KindImage, mimePNG, "png", []string{".webp"}} // stored as PNG (D1)
)

// sniff looks only at the content, never at the name or the client's
// Content-Type.
func sniff(b []byte) (detected, bool) {
	switch {
	case bytes.HasPrefix(b, []byte("\x89PNG\r\n\x1a\n")):
		return typePNG, true
	case bytes.HasPrefix(b, []byte{0xFF, 0xD8, 0xFF}):
		return typeJPEG, true
	case len(b) >= 12 && string(b[:4]) == "RIFF" && string(b[8:12]) == "WEBP":
		return typeWebP, true
	case bytes.HasPrefix(b, []byte("PK\x03\x04")):
		return typeXLSX, true
	}
	return detected{}, false
}

// FileError is a refused upload, answered with its own status.
type FileError struct {
	status       int
	code, reason string
	msg          string
}

func (e *FileError) Send(w http.ResponseWriter) {
	util.SendErrorFields(w, e.status, e.code, e.msg, util.Fields{"attachments": e.reason})
}

func unsupported(reason, msg string) *FileError {
	return &FileError{http.StatusUnsupportedMediaType, util.CodeUnsupportedMedia, reason, msg}
}

func tooLarge(msg string) *FileError {
	return &FileError{http.StatusRequestEntityTooLarge, util.CodePayloadTooLarge, FieldTooLarge, msg}
}

// CheckAttachment validates one upload by its content and returns the
// bytes to store: the original for XLSX, a fresh re-encoding for images
// (which drops EXIF, location and any other metadata or trailing data).
func CheckAttachment(u Upload, maxBytes int64) (*repo.NewFile, []byte, *FileError) {
	ext := strings.ToLower(filepath.Ext(baseName(u.FileName)))
	t, ok := sniff(u.Data)
	if !ok {
		return nil, nil, unsupported(FieldType, "Only .xlsx, .png, .jpg, .jpeg and .webp files are allowed")
	}
	if !contains(t.exts, ext) {
		return nil, nil, unsupported(FieldType, "The file name does not match its content")
	}

	data := u.Data
	var ferr *FileError
	if t.kind == repo.KindExcel {
		ferr = checkXLSX(u.Data)
	} else {
		data, ferr = reencode(u.Data, t)
	}
	if ferr != nil {
		return nil, nil, ferr
	}
	if int64(len(data)) > maxBytes {
		return nil, nil, tooLarge("The image is larger than the limit after conversion")
	}
	return &repo.NewFile{
		Kind: t.kind, DisplayName: sanitizeFileName(u.FileName, "."+t.storeExt),
		StorageName: storage.NewName(t.storeExt), MimeType: t.mime, SizeBytes: int64(len(data)),
	}, data, nil
}

// checkXLSX opens the workbook as a zip in memory (nothing is extracted to
// disk) and requires a real Excel workbook without macros, within the
// entry, size and ratio limits. Every entry is read to the end, so a
// header that lies about its size cannot get past the limits.
func checkXLSX(b []byte) *FileError {
	bad := unsupported(util.FieldInvalid, "The Excel file is damaged or not allowed")
	zr, err := zip.NewReader(bytes.NewReader(b), int64(len(b)))
	if err != nil {
		return bad
	}
	if len(zr.File) > maxZipEntries {
		return bad
	}
	var hasTypes, hasWorkbook bool
	var total int64
	for _, f := range zr.File {
		name := strings.ToLower(strings.ReplaceAll(f.Name, `\`, "/"))
		switch {
		case name == "[content_types].xml":
			hasTypes = true
		case name == "xl/workbook.xml":
			hasWorkbook = true
		case path.Base(name) == "vbaproject.bin":
			return unsupported(FieldType, "Excel files with macros are not allowed")
		}
		if f.Flags&0x1 != 0 { // encrypted entry
			return bad
		}
		rc, err := f.Open()
		if err != nil {
			return bad
		}
		n, err := io.Copy(io.Discard, io.LimitReader(rc, maxZipUncompressed-total+1))
		rc.Close()
		if err != nil {
			return bad
		}
		total += n
		if total > maxZipUncompressed {
			return bad
		}
		if n > 1<<20 && n/max(int64(f.CompressedSize64), 1) > maxZipRatio {
			return bad
		}
		if name == "[content_types].xml" && f.UncompressedSize64 < 1<<20 {
			rc, err := f.Open()
			if err != nil {
				return bad
			}
			ct, _ := io.ReadAll(io.LimitReader(rc, 1<<20))
			rc.Close()
			if bytes.Contains(bytes.ToLower(ct), []byte("macroenabled")) {
				return unsupported(FieldType, "Excel files with macros are not allowed")
			}
		}
	}
	if !hasTypes || !hasWorkbook {
		return bad
	}
	return nil
}

// reencode checks the pixel size BEFORE decoding (a tiny file can claim a
// huge image), then decodes and writes a new PNG or JPEG.
func reencode(b []byte, t detected) ([]byte, *FileError) {
	bad := unsupported(util.FieldInvalid, "The image is damaged")
	cfg, format, err := image.DecodeConfig(bytes.NewReader(b))
	if err != nil || !formatMatches(format, t) {
		return nil, bad
	}
	if cfg.Width < 1 || cfg.Height < 1 || cfg.Width > MaxImageSide || cfg.Height > MaxImageSide {
		return nil, tooLarge("The image is larger than 6000 by 6000 pixels")
	}

	imageSlots <- struct{}{}
	defer func() { <-imageSlots }()
	img, _, err := image.Decode(bytes.NewReader(b))
	if err != nil {
		return nil, bad
	}
	var out bytes.Buffer
	if t.mime == mimeJPEG {
		err = jpeg.Encode(&out, img, &jpeg.Options{Quality: jpegQuality})
	} else {
		err = (&png.Encoder{CompressionLevel: png.BestCompression}).Encode(&out, img)
	}
	if err != nil {
		return nil, bad
	}
	return out.Bytes(), nil
}

func formatMatches(format string, t detected) bool {
	switch format {
	case "png":
		return t.exts[0] == ".png"
	case "jpeg":
		return t.mime == mimeJPEG
	case "webp":
		return t.exts[0] == ".webp"
	}
	return false
}

func contains(list []string, s string) bool {
	for _, x := range list {
		if x == s {
			return true
		}
	}
	return false
}
