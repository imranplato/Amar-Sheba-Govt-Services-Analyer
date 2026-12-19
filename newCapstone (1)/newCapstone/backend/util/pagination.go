package util

import (
	"net/http"
	"strconv"
)

// MaxPageSize is the hard maximum for every list (API_CONTRACT_SHOWCASE.md
// section 4, used for all lists).
const MaxPageSize = 50

// Page is a validated ?page=&pageSize= pair. Page starts at 1.
type Page struct {
	Page, PageSize int
}

// Offset is the number of rows to skip.
func (p Page) Offset() int { return (p.Page - 1) * p.PageSize }

// ParsePage reads ?page= and ?pageSize=. Missing or bad values fall back
// to page 1 and defaultSize; pageSize is capped at MaxPageSize.
func ParsePage(r *http.Request, defaultSize int) Page {
	q := r.URL.Query()
	p := Page{Page: 1, PageSize: defaultSize}
	if n, err := strconv.Atoi(q.Get("page")); err == nil && n >= 1 && n <= 1_000_000 {
		p.Page = n
	}
	if n, err := strconv.Atoi(q.Get("pageSize")); err == nil && n >= 1 {
		p.PageSize = min(n, MaxPageSize)
	}
	return p
}

// List is the contract's list shape.
type List[T any] struct {
	Items    []T  `json:"items"`
	Total    int  `json:"total"`
	Page     int  `json:"page"`
	PageSize int  `json:"pageSize"`
	HasMore  bool `json:"hasMore"`
}

// NewList builds a List; items is never null.
func NewList[T any](items []T, total int, p Page) List[T] {
	if items == nil {
		items = []T{}
	}
	return List[T]{Items: items, Total: total, Page: p.Page, PageSize: p.PageSize, HasMore: p.Offset()+len(items) < total}
}
