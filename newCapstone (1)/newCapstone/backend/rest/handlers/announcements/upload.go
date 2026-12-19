package announcements

import (
	"amar_sheba/rest/handlers/attachments"
	"errors"
	"io"
	"mime"
	"net/http"

	"amar_sheba/repo"
	"amar_sheba/util"
)

// maxDataBytes limits the "data" JSON part.
const maxDataBytes = 64 << 10

// form is the parsed multipart body:
//
//	data         JSON with the announcement fields   (one part)
//	pdf          optional PDF                        (at most one)
//	attachments  optional Excel/image files, repeated   (at most 5)
type form struct {
	data        []byte
	pdf         *attachments.Upload
	attachments []attachments.Upload
}

// readForm reads the body part by part and enforces each limit while
// reading, so a huge "PDF" is cut off after the limit instead of being
// loaded first. It writes the error response and returns false on failure.
func (h *Handler) readForm(w http.ResponseWriter, r *http.Request) (*form, bool) {
	mediaType, _, err := mime.ParseMediaType(r.Header.Get("Content-Type"))
	if err != nil || mediaType != "multipart/form-data" {
		util.SendError(w, http.StatusUnsupportedMediaType, util.CodeUnsupportedMedia, "Content-Type must be multipart/form-data")
		return nil, false
	}
	mr, err := r.MultipartReader()
	if err != nil {
		util.SendError(w, http.StatusBadRequest, util.CodeBadRequest, "Invalid multipart body")
		return nil, false
	}

	f := &form{}
	seenData := false
	for {
		part, err := mr.NextPart()
		if errors.Is(err, io.EOF) {
			break
		}
		if err != nil {
			bodyError(w, err)
			return nil, false
		}
		switch part.FormName() {
		case "data":
			if seenData {
				util.SendValidationError(w, "Only one data part", util.Fields{"data": fieldTooMany})
				return nil, false
			}
			seenData = true
			b, tooBig, err := readLimited(part, maxDataBytes)
			if err != nil {
				bodyError(w, err)
				return nil, false
			}
			if tooBig {
				util.SendErrorFields(w, http.StatusRequestEntityTooLarge, util.CodePayloadTooLarge, "The data part is too large", util.Fields{"data": attachments.FieldTooLarge})
				return nil, false
			}
			f.data = b

		case "pdf":
			if f.pdf != nil {
				util.SendValidationError(w, "Only one PDF per announcement", util.Fields{"pdf": fieldTooMany})
				return nil, false
			}
			b, tooBig, err := readLimited(part, h.cnf.MaxFileBytes)
			if err != nil {
				bodyError(w, err)
				return nil, false
			}
			if tooBig {
				util.SendErrorFields(w, http.StatusRequestEntityTooLarge, util.CodePayloadTooLarge, "The PDF is larger than the limit", util.Fields{"pdf": attachments.FieldTooLarge})
				return nil, false
			}
			f.pdf = &attachments.Upload{FileName: part.FileName(), ContentType: part.Header.Get("Content-Type"), Data: b}

		case "attachments":
			if !h.cnf.AttachmentsEnabled {
				util.SendErrorFields(w, http.StatusUnprocessableEntity, util.CodeAttachmentsOff,
					"Attachments are switched off on this server", util.Fields{"attachments": attachments.FieldDisabled})
				return nil, false
			}
			if len(f.attachments) >= repo.MaxAttachments {
				util.SendValidationError(w, "At most 5 attachments", util.Fields{"attachments": fieldTooMany})
				return nil, false
			}
			b, tooBig, err := readLimited(part, h.cnf.MaxFileBytes)
			if err != nil {
				bodyError(w, err)
				return nil, false
			}
			if tooBig {
				util.SendErrorFields(w, http.StatusRequestEntityTooLarge, util.CodePayloadTooLarge, "An attachment is larger than the limit", util.Fields{"attachments": attachments.FieldTooLarge})
				return nil, false
			}
			f.attachments = append(f.attachments, attachments.Upload{FileName: part.FileName(), ContentType: part.Header.Get("Content-Type"), Data: b})

		default:
			util.SendValidationError(w, "Unexpected form field", util.Fields{"form": fieldUnexpected})
			return nil, false
		}
		part.Close()
	}
	return f, true
}

func readLimited(r io.Reader, limit int64) ([]byte, bool, error) {
	b, err := io.ReadAll(io.LimitReader(r, limit+1))
	if err != nil {
		return nil, false, err
	}
	if int64(len(b)) > limit {
		return nil, true, nil
	}
	return b, false, nil
}

func bodyError(w http.ResponseWriter, err error) {
	var tooBig *http.MaxBytesError
	if errors.As(err, &tooBig) {
		util.SendError(w, http.StatusRequestEntityTooLarge, util.CodePayloadTooLarge, "Request body is too large")
		return
	}
	util.SendError(w, http.StatusBadRequest, util.CodeBadRequest, "Invalid multipart body")
}

// uploads are checked files, ready to write.
type uploads struct {
	pdf         *repo.NewFile
	attachments []repo.NewFile
	data        map[string][]byte // storage name -> bytes
	names       []string          // storage names, in write order
}

// checkFiles validates the PDF and every attachment, writing the error
// response on the first refusal. Nothing is stored yet.
func (h *Handler) checkFiles(w http.ResponseWriter, f *form) (*uploads, bool) {
	up := &uploads{data: map[string][]byte{}}
	if f.pdf != nil {
		file, data, ok := attachments.CheckPDF(w, f.pdf)
		if !ok {
			return nil, false
		}
		up.pdf = file
		up.add(file.StorageName, data)
	}
	for _, a := range f.attachments {
		file, data, ferr := attachments.CheckAttachment(a, h.cnf.MaxFileBytes)
		if ferr != nil {
			ferr.Send(w)
			return nil, false
		}
		up.attachments = append(up.attachments, *file)
		up.add(file.StorageName, data)
	}
	return up, true
}

func (u *uploads) add(name string, data []byte) {
	u.data[name] = data
	u.names = append(u.names, name)
}

// storeFiles writes every file; if one fails, those already written are
// removed again.
func (h *Handler) storeFiles(w http.ResponseWriter, up *uploads) bool {
	for i, name := range up.names {
		if err := h.store.Save(name, up.data[name]); err != nil {
			h.removeFiles(up.names[:i])
			util.SendServerError(w, "announcement: store file", err)
			return false
		}
	}
	return true
}

func (h *Handler) sendSaveError(w http.ResponseWriter, where string, err error) {
	switch {
	case errors.Is(err, repo.ErrNotFound):
		notFound(w)
	case errors.Is(err, repo.ErrTooManyAttachments):
		util.SendValidationError(w, "At most 5 attachments", util.Fields{"attachments": fieldTooMany})
	default:
		util.SendServerError(w, where, err)
	}
}
