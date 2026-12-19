# -*- coding: utf-8 -*-
"""Canonical knowledge-base chunk model (production, pydantic-based).
Requires pydantic>=2 -- not importable in this sandbox (no network to
install it); see scripts/demo_offline.py for the dependency-free
mirror actually used to prove the pipeline logic here."""
from __future__ import annotations
from datetime import date, datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class SourceType(str, Enum):
    LAW_GAZETTE = "law_gazette"
    CIRCULAR_NOTIFICATION = "circular_notification"
    OFFICIAL_PORTAL = "official_portal"
    AGENCY_MANUAL = "agency_manual"
    AGENCY_FAQ = "agency_faq"
    OTHER = "other"


class VerificationStatus(str, Enum):
    VERIFIED = "verified"
    PROVIDER_ASSERTED = "provider_asserted"
    UNVERIFIED = "unverified"
    NEEDS_REVIEW = "needs_review"
    CONFLICTING = "conflicting"


class FeeItem(BaseModel):
    item: str
    amount: Optional[float] = None
    currency: str = "BDT"
    unit: Optional[str] = None
    effective_from: Optional[date] = None
    source_url: Optional[str] = None


class StepItem(BaseModel):
    order: int
    instruction_bn: Optional[str] = None
    instruction_en: Optional[str] = None


class KnowledgeChunk(BaseModel):
    chunk_id: str
    parent_document_id: str
    version: int = 1
    content_hash: str

    service_id: str
    service_name_bn: Optional[str] = None
    service_name_en: Optional[str] = None
    agency: Optional[str] = None
    agency_name_bn: Optional[str] = None
    topic: str
    subtopic: Optional[str] = None

    content_bn: Optional[str] = None
    content_en: Optional[str] = None
    language: str = "bn"

    source_title: str
    source_url: Optional[str] = None
    source_type: SourceType
    authority_level: int = Field(ge=1, le=8)
    jurisdiction: str = "national"

    published_date: Optional[date] = None
    effective_from: Optional[date] = None
    effective_to: Optional[date] = None
    last_verified: Optional[date] = None
    is_stale: bool = False
    superseded_by: Optional[str] = None

    eligibility: list[str] = Field(default_factory=list)
    required_documents: list[str] = Field(default_factory=list)
    fees: list[FeeItem] = Field(default_factory=list)
    processing_time: Optional[str] = None
    steps: list[StepItem] = Field(default_factory=list)
    exceptions: list[str] = Field(default_factory=list)

    verification_status: VerificationStatus
    confidence_notes: Optional[str] = None
    extracted_by: str = "rule"

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
