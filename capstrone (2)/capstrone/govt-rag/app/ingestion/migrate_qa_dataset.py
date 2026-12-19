# -*- coding: utf-8 -*-
"""Phase 4 migration (A): 338-record Q&A dataset -> canonical chunks.
Every chunk is marked verification_status='provider_asserted',
authority_level=6 -- never 'verified' -- per the audit finding that
these trace to compiled spreadsheets, not primary government
documents. Nothing here invents a source_url, date, or authority
level not actually derivable from the input.

v2 changes (post-audit, see PHASE_1-3_AUDIT_AND_ARCHITECTURE.md and the
follow-up technical audit):
 - reads the REAL raw dataset (data/raw/.../00_master_all_qa_combined.json),
   not a path specific to one review sandbox.
 - chunk_id is hashed from the FULL question text (both languages), not a
   60-char prefix of the English question alone -- the old scheme produced
   one collided chunk_id (two distinct Online GD records overwrote each
   other on merge).
 - `fees.json`-derived records (category="fees") are about mutation/
   Khatian/mouza-map fees, NOT Land Development Tax -- they are retagged
   to a separate service_id `land_mutation_records` so they stop
   surfacing as LDT fee answers.
 - the 74 Driving License FAQ answers were English-translated by an
   earlier AI session with no government source (disclosed in the raw
   dataset's own README) -- flagged with a distinct confidence_notes
   string so this is visible in the data, not just in this docstring.
 - normalize_document_text() is now actually applied (it existed before
   but no ingestion script called it).
"""
import json, hashlib, os, sys
from pathlib import Path
from datetime import datetime, timezone

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from app.config import settings, DATA_DIR
from app.ingestion.normalize import normalize_document_text

IN_QA_PATH = settings.raw_qa_path
OUT_DIR = str(DATA_DIR / "processed")
os.makedirs(OUT_DIR, exist_ok=True)

# category="fees" in the raw dataset is entirely mutation/Khatian/mouza-map
# fees (verified by inspection: fees.txt -> fees.json, all 8 records), which
# is a different service from Land Development Tax even though both sit
# under the Ministry of Land. See Section 4 of the technical audit.
FEES_JSON_IS_MUTATION_NOT_LDT = True


def chunk_id(prefix, *parts):
    raw = "|".join(str(p) for p in parts)
    return f"{prefix}_" + hashlib.sha1(raw.encode("utf-8")).hexdigest()[:12]


def content_hash(text_bn, text_en):
    return "sha256:" + hashlib.sha256(((text_bn or "") + "||" + (text_en or "")).encode("utf-8")).hexdigest()[:16]


def now_iso():
    return datetime.now(timezone.utc).isoformat()


CATEGORY_MAP = {
    "general_faq": ("land_development_tax", "Land Development Tax", "Ministry of Land", "faq"),
    "after_login_faq": ("land_development_tax", "Land Development Tax", "Ministry of Land", "faq"),
    # RETAGGED (was land_development_tax): every fees.json record is about
    # mutation/Khatian/mouza-map fees, not Land Development Tax itself.
    "fees": ("land_mutation_records", "Land Mutation & Records (Namjari, Khatian, Mouza Map)",
             "Ministry of Land", "fees"),
    "registration_steps": ("land_development_tax", "Land Development Tax", "Ministry of Land", "procedure"),
    "citizen_benefits": ("land_development_tax", "Land Development Tax", "Ministry of Land", "overview"),
    "terms_policy": ("land_development_tax", "Land Development Tax", "Ministry of Land", "policy"),
    "lsg_citizen_registration": ("land_development_tax", "Land Development Tax", "Ministry of Land", "procedure"),
    "ldtax_citizen_manual": ("land_development_tax", "Land Development Tax", "Ministry of Land", "procedure"),
    "ldtax_organization_manual": ("land_development_tax", "Land Development Tax", "Ministry of Land", "procedure"),
    "complaint_guidelines": ("land_development_tax", "Land Development Tax", "Ministry of Land", "complaint"),
    "complaint_flowchart": ("land_development_tax", "Land Development Tax", "Ministry of Land", "complaint"),
    # RETAGGED (was land_development_tax): mouza/JL-number lookups are land
    # records, not tax. A proper lookup table (56k rows) exists separately
    # -- see scripts/build_mouza_lookup.py -- these 6 sample Q&A records
    # stay only as illustrative fallback text.
    "mouza_reference_sample": ("land_mutation_records", "Land Mutation & Records (Namjari, Khatian, Mouza Map)",
                                "Ministry of Land", "reference"),
    "driving_license_process": ("driving_license", "Driving License", "BRTA", "procedure"),
    "driving_license_faq": ("driving_license", "Driving License", "BRTA", "faq"),
    "nid_registration_process": ("nid_registration", "NID Registration", "Election Commission (NIDW)", "procedure"),
    "nid_correction_process": ("nid_correction", "NID Correction", "Election Commission (NIDW)", "procedure"),
    "epassport_process": ("epassport", "e-Passport", "DIP", "procedure"),
    "epassport_overview": ("epassport", "e-Passport", "DIP", "overview"),
    "online_gd_process": ("online_gd", "Online GD", "Bangladesh Police", "procedure"),
    "online_gd_faq": ("online_gd", "Online GD", "Bangladesh Police", "faq"),
    "online_gd_overview": ("online_gd", "Online GD", "Bangladesh Police", "overview"),
    "ereturn_process": ("ereturn", "e-Return (Income Tax)", "NBR", "procedure"),
    "ereturn_overview": ("ereturn", "e-Return (Income Tax)", "NBR", "overview"),
    "education_name_correction_process": ("education_certificate_correction", "Education Certificate Correction", "Education Board", "procedure"),
    "education_name_correction_overview": ("education_certificate_correction", "Education Certificate Correction", "Education Board", "overview"),
    "nid_registration_overview": ("nid_registration", "NID Registration", "Election Commission (NIDW)", "overview"),
    "nid_correction_overview": ("nid_correction", "NID Correction", "Election Commission (NIDW)", "overview"),
    "driving_license_overview": ("driving_license", "Driving License", "BRTA", "overview"),
    "land_tax_overview": ("land_development_tax", "Land Development Tax", "Ministry of Land", "overview"),
    "service_directory": ("platform", "Service Directory", "Platform", "overview"),
}


def resolve_category(cat):
    if cat in CATEGORY_MAP:
        return CATEGORY_MAP[cat]
    if cat.startswith("ereturn_faq"):
        return ("ereturn", "e-Return (Income Tax)", "NBR", "faq")
    return (cat, cat.replace("_", " ").title(), None, "other")


def migrate_qa_dataset():
    with open(IN_QA_PATH, encoding="utf-8") as f:
        qa = json.load(f)

    chunks, skipped = [], []
    for rec in qa:
        q_bn, a_bn = rec.get("question_bn", ""), rec.get("answer_bn", "")
        q_en, a_en = rec.get("question_en", ""), rec.get("answer_en", "")
        if not (a_bn or a_en):
            skipped.append(rec)
            continue

        service_id, service_name_en, agency, mapped_topic = resolve_category(rec["category"])
        topic = mapped_topic if rec.get("level") != "faq" else "faq"
        if rec.get("level") == "overview":
            topic = "overview"

        # Hash the FULL question text (both languages), not a 60-char
        # prefix of the English question alone -- the old scheme collided
        # on two distinct Online GD step questions that happened to share
        # their first 60 English characters.
        cid = chunk_id("qa", rec["category"], q_en, q_bn)

        a_bn = normalize_document_text(a_bn)
        a_en = normalize_document_text(a_en)
        q_bn = normalize_document_text(q_bn)
        q_en = normalize_document_text(q_en)

        confidence_notes = (
            "Content accuracy asserted by data provider (project team); source file is a "
            "compiled spreadsheet/text file, not an independently verifiable primary government "
            "document. No source_url or published_date could be derived."
        )
        # Disclosed by the raw dataset's own README: these 74 English
        # answers were machine-translated by an earlier AI session from
        # Bangla-only source text, and never checked against BRTA
        # documentation in either language. This is a materially weaker
        # provenance than "team-compiled from a spreadsheet" and must stay
        # visible in the data, not just in a docstring.
        if rec["category"] == "driving_license_faq":
            confidence_notes += (
                " ADDITIONALLY: the English answer text was machine-translated from a Bangla-only "
                "source column by an earlier AI assistant session, not sourced from BRTA "
                "documentation, and has not been verified by a Bangla-fluent human against the "
                "original spreadsheet or against BRTA's own materials. Treat English wording "
                "(technical terms, office names) as provisional until reviewed."
            )

        chunks.append({
            "chunk_id": cid,
            "parent_document_id": f"qa_dataset::{rec['source']}",
            "version": 1,
            "content_hash": content_hash(a_bn, a_en),
            "service_id": service_id,
            "service_name_en": service_name_en,
            "agency": agency,
            "topic": topic,
            "subtopic": rec["category"],
            "content_bn": a_bn or None,
            "content_en": a_en or None,
            "language": "bn" if a_bn and not a_en else ("en" if a_en and not a_bn else "mixed"),
            "source_title": rec["source"],
            "source_url": None,
            "source_type": "other",
            "authority_level": 6,
            "jurisdiction": "national",
            "published_date": None,
            "effective_from": None,
            "effective_to": None,
            "last_verified": None,
            "is_stale": False,
            "superseded_by": None,
            "eligibility": [],
            "required_documents": [],
            "fees": [],
            "processing_time": None,
            "steps": [],
            "exceptions": [],
            "verification_status": "provider_asserted",
            "confidence_notes": confidence_notes,
            "extracted_by": "rule" if rec["category"] != "driving_license_faq" else "llm_assisted",
            "_orig_question_bn": q_bn,
            "_orig_question_en": q_en,
            "created_at": now_iso(),
            "updated_at": now_iso(),
        })
    return chunks, skipped


if __name__ == "__main__":
    chunks, skipped = migrate_qa_dataset()
    print(f"Migrated {len(chunks)} chunks from Q&A dataset ({len(skipped)} skipped as empty).")
    with open(os.path.join(OUT_DIR, "kb_chunks_from_qa.json"), "w", encoding="utf-8") as f:
        json.dump(chunks, f, ensure_ascii=False, indent=2)
    print("Wrote", os.path.join(OUT_DIR, "kb_chunks_from_qa.json"))
