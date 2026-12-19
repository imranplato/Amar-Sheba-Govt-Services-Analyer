# -*- coding: utf-8 -*-
"""Phase 4 migration (B): the 5 documents actually read and confirmed
genuine in this conversation. Every date/authority_level/source_url
below was either read off the real document or explicitly marked
unresolved -- nothing invented.

v2: the two NBR circular chunks are retagged from service_id
`driving_license` to a new `vehicle_ownership_tax` -- they are NBR
income-tax rules on owning multiple vehicles / operating a bus, not
BRTA driving-licence fees, and were previously ranking above real
BRTA fee answers under the (now-removed) trust-score re-sort."""
import sys, json, hashlib, os
from pathlib import Path
from datetime import datetime, timezone

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from app.config import DATA_DIR as _DATA_DIR_PATH

OUT_DIR = str(_DATA_DIR_PATH / "processed")


def cid(prefix, *parts):
    raw = "|".join(str(p) for p in parts)
    return f"{prefix}_" + hashlib.sha1(raw.encode()).hexdigest()[:10]


def chash(bn, en):
    return "sha256:" + hashlib.sha256(((bn or "") + "||" + (en or "")).encode()).hexdigest()[:16]


def now():
    return datetime.now(timezone.utc).isoformat()


VERIFIED_CHUNKS = [
    {
        "chunk_id": cid("nbr_circular_2025", "environment_surcharge"),
        "parent_document_id": "nbr_circular_08.01.0000.030.07.028.2025-224",
        "version": 1,
        "content_hash": chash("পরিবেশ সারচার্জ", "environment surcharge"),
        "service_id": "vehicle_ownership_tax", "service_name_en": "Vehicle Ownership Tax (NBR)",
        "agency": "NBR", "agency_name_bn": "জাতীয় রাজস্ব বোর্ড",
        "topic": "fees", "subtopic": "environment_surcharge",
        "content_bn": (
            "১ জুলাই ২০২৫ তারিখ হতে কোনো স্বাভাবিক ব্যক্তি (Individual Taxpayer) যার নামে একাধিক মোটরযান "
            "রয়েছে, তার একের অধিক প্রত্যেকটি গাড়ির জন্য নিম্নবর্ণিত হারে পরিবেশ সারচার্জ সংগ্রহ করতে হবে: "
            "১৫০০ সিসি পর্যন্ত প্রতিটি মোটরযানের জন্য ২৫,০০০ টাকা; ১৫০০-২০০০ সিসি ৫০,০০০ টাকা; "
            "২০০০-২৫০০ সিসি ৭৫,০০০ টাকা; ২৫০০-৩০০০ সিসি ১,৫০,০০০ টাকা; ৩০০০-৩৫০০ সিসি ২,০০,০০০ টাকা; "
            "৩৫০০ সিসির অধিক ৩,৫০,০০০ টাকা। ১ জুলাই ২০২৫ তারিখ হতে ইলেকট্রিক গাড়ি (EV)-এর ক্ষেত্রে "
            "পরিবেশ সারচার্জ সংগ্রহ করার প্রযোজ্যতা নাই।"
        ),
        "content_en": (
            "From 1 July 2025, an individual taxpayer who owns more than one motor vehicle must pay an "
            "environment surcharge for each additional vehicle beyond the first, at rates ranging from "
            "BDT 25,000 (up to 1500cc) to BDT 3,50,000 (above 3500cc). Electric vehicles (EVs) are exempt "
            "from this surcharge from 1 July 2025."
        ),
        "language": "bn",
        "source_title": "NBR Circular: Clarification on BRTA-related provisions following Income Tax (Amendment) Ordinance 2025",
        "source_url": "https://nbr.gov.bd/information-library/publicnotice-details/income-tax/ban",
        "source_type": "circular_notification", "authority_level": 3, "jurisdiction": "national",
        "published_date": "2025-09-04", "effective_from": "2025-07-01", "effective_to": None,
        "last_verified": "2026-08-14", "is_stale": False, "superseded_by": None,
        "eligibility": ["Individual taxpayer owning more than one motor vehicle"],
        "required_documents": [],
        "fees": [
            {"item": "Environment surcharge, up to 1500cc", "amount": 25000, "currency": "BDT", "effective_from": "2025-07-01"},
            {"item": "Environment surcharge, 1500-2000cc", "amount": 50000, "currency": "BDT", "effective_from": "2025-07-01"},
            {"item": "Environment surcharge, 2000-2500cc", "amount": 75000, "currency": "BDT", "effective_from": "2025-07-01"},
            {"item": "Environment surcharge, 2500-3000cc", "amount": 150000, "currency": "BDT", "effective_from": "2025-07-01"},
            {"item": "Environment surcharge, 3000-3500cc", "amount": 200000, "currency": "BDT", "effective_from": "2025-07-01"},
            {"item": "Environment surcharge, above 3500cc", "amount": 350000, "currency": "BDT", "effective_from": "2025-07-01"},
        ],
        "processing_time": None, "steps": [], "exceptions": ["Electric vehicles (EV) are exempt"],
        "verification_status": "verified",
        "confidence_notes": "Read directly from the circular text; reference number, date, and signatory (H M Shahriar Hasan, 2nd Secretary, Tax Law-1) confirmed. source_url provided by user; automated fetch was robots-blocked so the live page was not independently re-fetched.",
        "extracted_by": "human",
    },
    {
        "chunk_id": cid("nbr_circular_2025", "advance_tax_bus"),
        "parent_document_id": "nbr_circular_08.01.0000.030.07.028.2025-224",
        "version": 1,
        "content_hash": chash("অগ্রিম কর ৫২ সিট বাস", "advance tax 52-seat bus"),
        "service_id": "vehicle_ownership_tax", "service_name_en": "Vehicle Ownership Tax (NBR)",
        "agency": "NBR", "agency_name_bn": "জাতীয় রাজস্ব বোর্ড",
        "topic": "fees", "subtopic": "advance_tax",
        "content_bn": "ধারা ১৩৮ অনুসারে ৫২ সিট বিশিষ্ট বাসের অগ্রিম করের হার ১ জুলাই ২০২৫ তারিখ হতে ২০,০০০/- (বিশ হাজার টাকা)।",
        "content_en": "Under Section 138, the advance tax rate for a 52-seat bus is BDT 20,000 from 1 July 2025.",
        "language": "bn",
        "source_title": "NBR Circular: Clarification on BRTA-related provisions following Income Tax (Amendment) Ordinance 2025",
        "source_url": "https://nbr.gov.bd/information-library/publicnotice-details/income-tax/ban",
        "source_type": "circular_notification", "authority_level": 3, "jurisdiction": "national",
        "published_date": "2025-09-04", "effective_from": "2025-07-01", "effective_to": None,
        "last_verified": "2026-08-14", "is_stale": False, "superseded_by": None,
        "eligibility": [], "required_documents": [],
        "fees": [{"item": "Advance tax, 52-seat bus", "amount": 20000, "currency": "BDT", "effective_from": "2025-07-01"}],
        "processing_time": None, "steps": [], "exceptions": [],
        "verification_status": "verified",
        "confidence_notes": "Read directly from the circular text.",
        "extracted_by": "human",
    },
    {
        "chunk_id": cid("brta_fee_sheet", "learner_license"),
        "parent_document_id": "brta_hq_license_fee_notice",
        "version": 1,
        "content_hash": chash("শিক্ষানবিশ লাইসেন্স ফি", "learner license fee"),
        "service_id": "driving_license", "service_name_en": "Driving License",
        "agency": "BRTA", "agency_name_bn": "বাংলাদেশ সড়ক পরিবহন কর্তৃপক্ষ",
        "topic": "fees", "subtopic": "learner_license",
        "content_bn": (
            "এক শ্রেণির মোটরযানের জন্য শিক্ষানবিশ ড্রাইভিং লাইসেন্স ফি (মেয়াদ ০৬ মাস) = ২৫০ টাকা; দক্ষতা "
            "যাচাই ফি = ২০০ টাকা; ভ্যাট (১৫%) = ৬৮ টাকা; সর্বমোট = ৫১৮ টাকা। দুই শ্রেণির জন্য: সর্বমোট = ৭৪৮ "
            "টাকা। পুনঃপরীক্ষার ফি (২০০+১৫% ভ্যাট) = ২৩০ টাকা। লার্নার লাইসেন্স নবায়ন ফি (২৫০+১৫% ভ্যাট) = "
            "২৮৮ টাকা।"
        ),
        "content_en": (
            "For one vehicle category: learner license fee (6-month validity) = BDT 250; skill test fee = "
            "BDT 200; 15% VAT = BDT 68; total = BDT 518. For two categories: total BDT 748. Retest fee per "
            "category if failed: BDT 230. Renewal fee if the learner license has expired: BDT 288."
        ),
        "language": "bn",
        "source_title": "ড্রাইভিং দক্ষতা যাচাই পরীক্ষার পূর্বে/পরে ফি (Driving Licence Fee Notice), BRTA সদর কার্যালয়, লাইসেন্স শাখা",
        "source_url": "https://brta.gov.bd/sites/default/files/files/brta.portal.gov.bd/office_citizen_charter/5be83778_f2f9_416e_a241_3d065de9f7d9/2024-10-06-05-39-63f583f6b55be25fcc4072e62fed5272.pdf",
        "source_type": "agency_manual", "authority_level": 4, "jurisdiction": "national",
        "published_date": None, "effective_from": None, "effective_to": None,
        "last_verified": "2026-08-14", "is_stale": False, "superseded_by": None,
        "eligibility": [], "required_documents": [],
        "fees": [
            {"item": "Learner license (1 category)", "amount": 518, "currency": "BDT"},
            {"item": "Learner license (2 categories)", "amount": 748, "currency": "BDT"},
            {"item": "Retest fee per category", "amount": 230, "currency": "BDT"},
            {"item": "Learner license renewal after expiry", "amount": 288, "currency": "BDT"},
        ],
        "processing_time": None, "steps": [], "exceptions": [],
        "verification_status": "needs_review",
        "confidence_notes": "Genuine BRTA HQ fee notice, signed by named officials, but exact publication date not fully legible in the scanned copy. source_url is user-supplied; could not be independently re-fetched (robots-blocked).",
        "extracted_by": "human",
    },
    {
        "chunk_id": cid("brta_fee_sheet", "smart_card_and_renewal"),
        "parent_document_id": "brta_hq_license_fee_notice",
        "version": 1,
        "content_hash": chash("স্মার্ট কার্ড ইস্যু ফি নবায়ন", "smart card issuance renewal fee"),
        "service_id": "driving_license", "service_name_en": "Driving License",
        "agency": "BRTA", "agency_name_bn": "বাংলাদেশ সড়ক পরিবহন কর্তৃপক্ষ",
        "topic": "fees", "subtopic": "smart_card_issuance_renewal",
        "content_bn": (
            "স্মার্ট কার্ড ইস্যু ফি: অপেশাদার (১০ বছর) সর্বমোট ৪,৪৫৭ টাকা; পেশাদার (৫ বছর) সর্বমোট ২,৮৩২ "
            "টাকা। নবায়ন: অপেশাদার (১০ বছর) সর্বমোট ৪,২১২ টাকা; পেশাদার (৫ বছর) সর্বমোট ২,৮৪৭ টাকা। "
            "মেয়াদোত্তীর্ণ হলে প্রতি বছর বিলম্ব ফিসহ (৪৫০+১৫% ভ্যাট) = মোট ৫১৮ টাকা।"
        ),
        "content_en": (
            "Smart card issuance: Non-professional (10-year) total BDT 4,457; Professional (5-year) total "
            "BDT 2,832. Renewal: Non-professional (10-year) total BDT 4,212; Professional (5-year) total "
            "BDT 2,847. If already expired, an annual late fee applies: BDT 518 total per year of delay."
        ),
        "language": "bn",
        "source_title": "ড্রাইভিং দক্ষতা যাচাই পরীক্ষার পূর্বে/পরে ফি (Driving Licence Fee Notice), BRTA সদর কার্যালয়, লাইসেন্স শাখা",
        "source_url": "https://brta.gov.bd/sites/default/files/files/brta.portal.gov.bd/office_citizen_charter/5be83778_f2f9_416e_a241_3d065de9f7d9/2024-10-06-05-39-63f583f6b55be25fcc4072e62fed5272.pdf",
        "source_type": "agency_manual", "authority_level": 4, "jurisdiction": "national",
        "published_date": None, "effective_from": None, "effective_to": None,
        "last_verified": "2026-08-14", "is_stale": False, "superseded_by": None,
        "eligibility": [], "required_documents": [],
        "fees": [
            {"item": "Smart card issuance, non-professional (10yr)", "amount": 4457, "currency": "BDT"},
            {"item": "Smart card issuance, professional (5yr)", "amount": 2832, "currency": "BDT"},
            {"item": "Renewal, non-professional (10yr)", "amount": 4212, "currency": "BDT"},
            {"item": "Renewal, professional (5yr)", "amount": 2847, "currency": "BDT"},
            {"item": "Late renewal fee, per year", "amount": 518, "currency": "BDT"},
        ],
        "processing_time": None, "steps": [], "exceptions": [],
        "verification_status": "needs_review",
        "confidence_notes": "Same source as learner_license chunk. Note: independently corroborates the '518 taka' figure already present in the pre-existing DL_Process_Dataset fee phase.",
        "extracted_by": "human",
    },
    {
        "chunk_id": cid("passport_gazette_2010", "mrp_fees"),
        "parent_document_id": "bd_gazette_extraordinary_2010-05-02_p2609",
        "version": 1,
        "content_hash": chash("", "MRP passport fee Schedule IV 2010 Gazette"),
        "service_id": "epassport", "service_name_en": "Passport (MRP -- legacy system)",
        "agency": "DIP", "agency_name_bn": "অভিবাসন ও পাসপোর্ট অধিদপ্তর",
        "topic": "fees", "subtopic": "mrp_fees_legacy",
        "content_bn": None,
        "content_en": (
            "Schedule IV (Bangladesh Gazette Extraordinary, 2 May 2010, page 2609): Machine Readable "
            "Passport (MRP) fees. Within Bangladesh: General Passport Tk 3,000 (normal) / Tk 6,000 "
            "(urgent). Outside Bangladesh: General Passport US$100 (normal) / US$200 (urgent). Reduced "
            "rates apply for students/ordinary workers in GCC countries and several named countries. "
            "Signed under the President's order by Mohammad Iftekhar Hossain, Senior Assistant Secretary."
        ),
        "language": "en",
        "source_title": "Bangladesh Gazette, Extraordinary, 2 May 2010 -- Schedule IV (passport fees)",
        "source_url": None,
        "source_type": "law_gazette", "authority_level": 1, "jurisdiction": "national",
        "published_date": "2010-05-02", "effective_from": "2010-05-02", "effective_to": None,
        "last_verified": "2026-08-14", "is_stale": True, "superseded_by": "epassport_fee_page_2020",
        "eligibility": [], "required_documents": [],
        "fees": [
            {"item": "General MRP passport, within Bangladesh, normal", "amount": 3000, "currency": "BDT", "effective_from": "2010-05-02"},
            {"item": "General MRP passport, within Bangladesh, urgent", "amount": 6000, "currency": "BDT", "effective_from": "2010-05-02"},
        ],
        "processing_time": None, "steps": [], "exceptions": [],
        "verification_status": "verified",
        "confidence_notes": (
            "HIGHEST authority level in the dataset (an actual Gazette) but almost certainly practically "
            "obsolete: Bangladesh has since moved to e-Passport for most applicants. This is the exact "
            "authority-vs-relevance conflict case the retrieval policy exists to catch -- authority alone "
            "would wrongly rank this above the e-Passport fee chunk."
        ),
        "extracted_by": "human",
    },
    {
        "chunk_id": cid("epassport_fee_page_2020", "current_fees"),
        "parent_document_id": "epassport_fee_page_2020",
        "version": 1,
        "content_hash": chash("ই-পাসপোর্ট ফি ২০২০", "e-Passport fee schedule 2020"),
        "service_id": "epassport", "service_name_en": "e-Passport",
        "agency": "DIP", "agency_name_bn": "অভিবাসন ও পাসপোর্ট অধিদপ্তর",
        "topic": "fees", "subtopic": "epassport_current_fees",
        "content_bn": "ই-পাসপোর্ট আবেদন অনলাইনে দাখিল করার সময়ে পাসপোর্ট ফি পরিশোধ করা যাবে। ৪৮ পাতা, ৫ বছর মেয়াদ: নিয়মিত (২১ দিন) ৪,০২৫ টাকা; এক্সপ্রেস (১০ দিন) ৬,৩২৫ টাকা; সুপার এক্সপ্রেস (২ দিন) ৮,৬২৫ টাকা।",
        "content_en": (
            "e-Passport fee schedule (source page states 'Last updated: 19 January 2020'). 48 pages / "
            "5-year: Regular (21 days) Tk 4,025; Express (10 days) Tk 6,325; Super Express (2 days) Tk "
            "8,625. 48 pages / 10-year: Regular Tk 5,750; Express Tk 8,050; Super Express Tk 10,350. 64 "
            "pages / 5-year: Regular Tk 6,325; Express Tk 8,625; Super Express Tk 12,075. 64 pages / "
            "10-year: Regular Tk 8,050; Express Tk 10,350; Super Express Tk 13,800."
        ),
        "language": "bn",
        "source_title": "ই-পাসপোর্ট ফি (e-Passport fee page, 'Last updated: 19 জানুয়ারী 2020')",
        "source_url": None,
        "source_type": "official_portal", "authority_level": 7, "jurisdiction": "national",
        "published_date": "2020-01-19", "effective_from": "2020-01-19", "effective_to": None,
        "last_verified": "2026-08-14", "is_stale": True, "superseded_by": None,
        "eligibility": [], "required_documents": [],
        "fees": [
            {"item": "48pg/5yr Regular", "amount": 4025, "currency": "BDT", "effective_from": "2020-01-19"},
            {"item": "48pg/5yr Express", "amount": 6325, "currency": "BDT", "effective_from": "2020-01-19"},
            {"item": "48pg/5yr Super Express", "amount": 8625, "currency": "BDT", "effective_from": "2020-01-19"},
            {"item": "48pg/10yr Regular", "amount": 5750, "currency": "BDT", "effective_from": "2020-01-19"},
            {"item": "48pg/10yr Express", "amount": 8050, "currency": "BDT", "effective_from": "2020-01-19"},
            {"item": "48pg/10yr Super Express", "amount": 10350, "currency": "BDT", "effective_from": "2020-01-19"},
            {"item": "64pg/5yr Regular", "amount": 6325, "currency": "BDT", "effective_from": "2020-01-19"},
            {"item": "64pg/5yr Express", "amount": 8625, "currency": "BDT", "effective_from": "2020-01-19"},
            {"item": "64pg/5yr Super Express", "amount": 12075, "currency": "BDT", "effective_from": "2020-01-19"},
            {"item": "64pg/10yr Regular", "amount": 8050, "currency": "BDT", "effective_from": "2020-01-19"},
            {"item": "64pg/10yr Express", "amount": 10350, "currency": "BDT", "effective_from": "2020-01-19"},
            {"item": "64pg/10yr Super Express", "amount": 13800, "currency": "BDT", "effective_from": "2020-01-19"},
        ],
        "processing_time": None, "steps": [], "exceptions": [],
        "verification_status": "unverified",
        "confidence_notes": (
            "Content is plausible and internally consistent with the pre-existing ePassport process "
            "dataset, but received as a browser printout with no traceable source_url. Its own claimed "
            "date (19 Jan 2020) is now 6+ years stale for a fee-sensitive topic -- must be re-verified "
            "against epassport.gov.bd or dip.gov.bd before being treated as current."
        ),
        "extracted_by": "human",
    },
    {
        "chunk_id": cid("dhaka_board_doc_withdrawal", "required_papers"),
        "parent_document_id": "dhaka_board_document_withdrawal_manual",
        "version": 1,
        "content_hash": chash("ডকুমেন্ট উত্তোলন প্রয়োজনীয় কাগজ", "document withdrawal required papers"),
        "service_id": "education_certificate_correction", "service_name_en": "Education Document Withdrawal / Duplicate Certificate",
        "agency": "Dhaka Education Board", "agency_name_bn": "মাধ্যমিক ও উচ্চমাধ্যমিক শিক্ষা বোর্ড, ঢাকা",
        "topic": "documents", "subtopic": "required_papers_by_document_type",
        "content_bn": (
            "ডুপ্লিকেট সনদ/ট্রান্সক্রিপ্ট/প্রবেশ পত্রের যেকোনো ধরনের (চৌ-নকল, ত্রি-নকল, দ্বি-নকল) ক্ষেত্রে: থানার "
            "জিডি কপি (আবশ্যক), দৈনিক সংবাদপত্রে বিজ্ঞপ্তি (আবশ্যক)। মূল সনদ ফ্রেশ কপি/নম্বর পত্র পরিবর্তনের "
            "ক্ষেত্রে: নাম সংশোধন কমিটির চিঠি (আবশ্যক)। আবেদন প্রতিষ্ঠানের মাধ্যমে (EIIN ও Password দিয়ে) "
            "করতে হয়, শিক্ষার্থী সরাসরি আবেদন করতে পারে না।"
        ),
        "content_en": (
            "Required documents (Dhaka Education Board Online Application & e-Filing System): a DUPLICATE "
            "certificate/transcript/admit card of ANY kind requires a police station GD copy (MANDATORY) "
            "and a newspaper notice (MANDATORY). A fresh copy of the original certificate or a mark-sheet "
            "change requires a letter from the Name Correction Committee (MANDATORY). All applications "
            "must go through the student's own institution using its EIIN and password login -- students "
            "cannot apply directly."
        ),
        "language": "bn",
        "source_title": "সকল প্রকার ডকুমেন্ট উত্তোলন এপ্লিকেশন -- Board of Intermediate and Secondary Education, Dhaka, Online Application & e-Filing System",
        "source_url": None,
        "source_type": "agency_manual", "authority_level": 4, "jurisdiction": "Dhaka Education Board",
        "published_date": None, "effective_from": None, "effective_to": None,
        "last_verified": "2026-08-14", "is_stale": False, "superseded_by": None,
        "eligibility": ["Must apply through the student's educational institution (EIIN login), not directly"],
        "required_documents": ["Police station GD copy (for any duplicate document)",
                                "Newspaper notice (for any duplicate document)",
                                "Name Correction Committee letter (for fresh copy / mark-sheet change)"],
        "fees": [], "processing_time": None,
        "steps": [
            {"order": 1, "instruction_bn": "প্রতিষ্ঠানের 'On-line Application' বাটনে ক্লিক করুন।", "instruction_en": "Click 'On-line Application'."},
            {"order": 2, "instruction_bn": "'ডকুমেন্ট উত্তোলনের আবেদন' বাটনে ক্লিক করুন।", "instruction_en": "Click 'Document Withdrawal Application'."},
            {"order": 3, "instruction_bn": "EIIN ও Password দিয়ে Sign in করুন।", "instruction_en": "Sign in using the institution's EIIN and Password."},
            {"order": 4, "instruction_bn": "আবেদনের বিষয় নির্বাচন করে পরীক্ষার তথ্য দিয়ে Find ক্লিক করুন।", "instruction_en": "Select the application subject, enter exam details, and click Find."},
            {"order": 5, "instruction_bn": "সংযুক্তি PDF আকারে আপলোড করে Submit করুন।", "instruction_en": "Upload attachments as PDF and Submit."},
            {"order": 6, "instruction_bn": "Sonali Slip প্রিন্ট করে সোনালী ব্যাংকে পেমেন্ট করুন।", "instruction_en": "Print the Sonali Slip and pay at Sonali Bank -- the application is not valid until this payment is made."},
        ],
        "exceptions": [],
        "verification_status": "needs_review",
        "confidence_notes": "Genuine live-system screenshots from Dhaka Education Board's real portal -- fee visible directly in the UI. No visible publish/version date on the manual, hence needs_review.",
        "extracted_by": "human",
    },
    {
        "chunk_id": cid("dhaka_board_doc_withdrawal", "application_fee"),
        "parent_document_id": "dhaka_board_document_withdrawal_manual",
        "version": 1,
        "content_hash": chash("আবেদন ফি ৫০০ টাকা", "application fee 500 taka"),
        "service_id": "education_certificate_correction", "service_name_en": "Education Document Withdrawal / Duplicate Certificate",
        "agency": "Dhaka Education Board", "agency_name_bn": "মাধ্যমিক ও উচ্চমাধ্যমিক শিক্ষা বোর্ড, ঢাকা",
        "topic": "fees", "subtopic": "application_fee",
        "content_bn": "ডকুমেন্ট উত্তোলনের আবেদন ফি ৫০০ টাকা, যা Sonali Slip প্রিন্ট করে সোনালী ব্যাংকে জমা দিতে হয়।",
        "content_en": "The document withdrawal application fee is BDT 500, paid at Sonali Bank via a printed Sonali Slip. The application is not accepted until payment is complete.",
        "language": "bn",
        "source_title": "সকল প্রকার ডকুমেন্ট উত্তোলন এপ্লিকেশন -- Board of Intermediate and Secondary Education, Dhaka",
        "source_url": None,
        "source_type": "agency_manual", "authority_level": 4, "jurisdiction": "Dhaka Education Board",
        "published_date": None, "effective_from": None, "effective_to": None,
        "last_verified": "2026-08-14", "is_stale": False, "superseded_by": None,
        "eligibility": [], "required_documents": [],
        "fees": [{"item": "Document withdrawal application fee", "amount": 500, "currency": "BDT"}],
        "processing_time": None, "steps": [], "exceptions": [],
        "verification_status": "needs_review",
        "confidence_notes": "Fee visible directly in a live-system screenshot (sample application, fee field = 500). No publish date on the manual itself.",
        "extracted_by": "human",
    },
]


def main():
    out_path = os.path.join(OUT_DIR, "kb_chunks_verified_sources.json")
    for c in VERIFIED_CHUNKS:
        c["created_at"] = now()
        c["updated_at"] = now()
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(VERIFIED_CHUNKS, f, ensure_ascii=False, indent=2)
    print(f"Wrote {len(VERIFIED_CHUNKS)} verified-source chunks -> {out_path}")
    from collections import Counter
    print("\nBy verification_status:", dict(Counter(c["verification_status"] for c in VERIFIED_CHUNKS)))
    print("By authority_level:", dict(sorted(Counter(c["authority_level"] for c in VERIFIED_CHUNKS).items())))


if __name__ == "__main__":
    main()
