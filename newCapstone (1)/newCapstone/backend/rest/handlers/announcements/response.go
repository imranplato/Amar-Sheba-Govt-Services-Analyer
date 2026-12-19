package announcements

import (
	"amar_sheba/rest/handlers/attachments"
	"time"

	"amar_sheba/repo"
)

type pair [2]string

// Announcement is the contract's public Announcement.
type Announcement struct {
	ID          string       `json:"id"`
	Title       pair         `json:"title"`
	Summary     pair         `json:"summary"`
	Issuer      pair         `json:"issuer"`
	Services    []string     `json:"services"`
	Type        string       `json:"type"`
	Date        string       `json:"date"`
	SourceURL   string       `json:"sourceUrl"`
	Sample      bool         `json:"sample"`
	Status      string       `json:"status"`
	CreatedAt   time.Time    `json:"createdAt"`
	UpdatedAt   time.Time    `json:"updatedAt"`
	HasPDF      bool         `json:"hasPdf"`
	PDFURL      *string      `json:"pdfUrl"`
	PDFName     *string      `json:"pdfName"`
	PDFSize     *int64       `json:"pdfSize"`
	Attachments []Attachment `json:"attachments"`
}

// AdminAnnouncement adds updatedBy, which only admin responses carry.
type AdminAnnouncement struct {
	Announcement
	UpdatedBy *string `json:"updatedBy"`
}

// Attachment is an extra file (Excel or image), never the PDF.
type Attachment struct {
	ID   string `json:"id"`
	Name string `json:"name"`
	Size int64  `json:"size"`
	Kind string `json:"kind"`
	Mime string `json:"mime"`
	URL  string `json:"url"`
}

// toPublic builds the public shape. Attachments are listed only while
// they are switched on.
func (h *Handler) toPublic(a *repo.Announcement) Announcement {
	services := a.Services
	if services == nil {
		services = []string{}
	}
	out := Announcement{
		ID: a.ID, Title: pair{a.TitleBn, a.TitleEn}, Summary: pair{a.SummaryBn, a.SummaryEn},
		Issuer: pair{a.IssuerBn, a.IssuerEn}, Services: services, Type: a.Type, Date: a.Date,
		SourceURL: a.SourceURL, Sample: a.IsSample, Status: a.Status,
		CreatedAt: a.CreatedAt.UTC(), UpdatedAt: a.UpdatedAt.UTC(), Attachments: []Attachment{},
	}
	if a.PDF != nil {
		url := attachments.FileURLPrefix + a.ID + ".pdf"
		name, size := a.PDF.DisplayName, a.PDF.SizeBytes
		out.HasPDF, out.PDFURL, out.PDFName, out.PDFSize = true, &url, &name, &size
	}
	for _, f := range a.Attachments {
		if !h.cnf.AttachmentsEnabled {
			break
		}
		out.Attachments = append(out.Attachments, Attachment{
			ID: f.ID, Name: f.DisplayName, Size: f.SizeBytes, Kind: f.Kind, Mime: f.MimeType,
			URL: attachments.FileURLPrefix + "attachments/" + f.ID,
		})
	}
	return out
}

func (h *Handler) toAdmin(a *repo.Announcement) AdminAnnouncement {
	return AdminAnnouncement{Announcement: h.toPublic(a), UpdatedBy: a.UpdatedBy}
}
