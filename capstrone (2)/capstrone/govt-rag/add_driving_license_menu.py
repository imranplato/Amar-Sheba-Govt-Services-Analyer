"""
Adds the 16-item driving-license ambiguous-query menu, mirroring the
education_certificate_correction _FIELD_MENU_ITEMS mechanism:

  1. app/generation/direct.py:
     - _DRIVING_LICENSE_MENU_HEADER / _DRIVING_LICENSE_MENU_ITEMS (bn/en)
     - _format_driving_license_menu(language)
     - _DRIVING_LICENSE_TOPIC_PATTERNS (16 regexes, reused from the
       coverage check run against the live dataset)
     - _is_ambiguous_driving_license_query(query_analysis)
     - a new "2c" block in answer_direct(), inserted right after the
       existing certificate-correction menu block (2b) and before
       "# 3. Prefer intent/entity-specific evidence"

  2. data/processed/kb_chunks_all.json:
     - 3 new chunks for the confirmed gaps: categories/class,
       exam-expediting, and name change -- the only 3 of the 16 menu
       items with no real existing coverage (verified by inspecting
       actual chunk content, not just keyword hits).

Backs up both files first. Every text edit is checked for an exact
match count before being applied; nothing is written otherwise.
"""

import json
import shutil
import hashlib

DIRECT_PY = "app/generation/direct.py"
KB_JSON = "data/processed/kb_chunks_all.json"


def backup(path, marker):
    import os
    folder = os.path.dirname(path)
    backup_path = os.path.join(folder, f".backup_before_{marker}" + os.path.splitext(path)[1])
    shutil.copyfile(path, backup_path)
    print(f"Backed up {path} -> {backup_path}")


def safe_replace(text, old, new, expected_count=1):
    count = text.count(old)
    if count != expected_count:
        raise SystemExit(
            f"ABORT: expected {expected_count} occurrence(s) of anchor text, "
            f"found {count}. Nothing was changed. Anchor was:\n{old[:200]}"
        )
    return text.replace(old, new, expected_count)


# ---------------------------------------------------------------
# 1. Patch app/generation/direct.py
# ---------------------------------------------------------------

backup(DIRECT_PY, "driving_license_menu")

with open(DIRECT_PY, encoding="utf-8") as f:
    direct_src = f.read()

# --- 1a. Insert new constants/functions before _prefer_intent ---

anchor_a_old = (
    "    return len(level_cats) <= 1 and not field_cats\n"
    "\n\n"
    "def _prefer_intent(\n"
)

new_block = '''    return len(level_cats) <= 1 and not field_cats


_DRIVING_LICENSE_MENU_HEADER = {
    "bn": "আপনি ড্রাইভিং লাইসেন্স সম্পর্কে ঠিক কোন বিষয়ে জানতে চান, তা নির্দিষ্ট করে আবার জিজ্ঞাসা করুন:",
    "en": "Please specify which driving license topic you'd like to know about, and ask again:",
}


_DRIVING_LICENSE_MENU_ITEMS = {
    "bn": [
        "ড্রাইভিং লাইসেন্স করার সম্পূর্ণ প্রক্রিয়া জানতে চাই",
        "ড্রাইভিং লাইসেন্সের লার্নার আবেদন প্রক্রিয়া জানতে চাই",
        "ড্রাইভিং লাইসেন্সের যোগ্যতা ও বয়সের শর্ত জানতে চাই",
        "ড্রাইভিং লাইসেন্সের জন্য কি কি কাগজপত্র লাগবে জানতে চাই",
        "ড্রাইভিং লাইসেন্সের ফি কত জানতে চাই",
        "ড্রাইভিং লাইসেন্স পেতে কতদিন সময় লাগে জানতে চাই",
        "ড্রাইভিং লাইসেন্সের টেস্ট/পরীক্ষা সম্পর্কে জানতে চাই",
        "ড্রাইভিং লাইসেন্স নবায়ন প্রক্রিয়া জানতে চাই",
        "ড্রাইভিং লাইসেন্স হারিয়ে গেলে/ক্ষতিগ্রস্ত হলে কী করব জানতে চাই",
        "ড্রাইভিং লাইসেন্সের আবেদনের অবস্থা/স্ট্যাটাস জানতে চাই",
        "ড্রাইভিং লাইসেন্সের ক্যাটাগরি/ধরন (মোটরসাইকেল, হালকা যান, ভারী যান) সম্পর্কে জানতে চাই",
        "পেশাদার (প্রফেশনাল) ও অপেশাদার ড্রাইভিং লাইসেন্সের পার্থক্য জানতে চাই",
        "আমি আগেই আবেদন করেছি, এখন দ্রুত/তাড়াতাড়ি পরীক্ষা দিতে চাই — কী করব জানতে চাই",
        "ড্রাইভিং লাইসেন্স পরীক্ষার তারিখ কীভাবে পরিবর্তন/রিশিডিউল করা যায় জানতে চাই",
        "ড্রাইভিং লাইসেন্সে নাম পরিবর্তন/সংশোধন কীভাবে করব জানতে চাই",
        "ড্রাইভিং লাইসেন্সের তথ্য/ঠিকানা আপডেট কীভাবে করব জানতে চাই",
    ],
    "en": [
        "I want to know the complete process for getting a driving license",
        "I want to know the driving license learner application process",
        "I want to know the driving license eligibility and age requirements",
        "I want to know what documents are needed for a driving license",
        "I want to know the driving license fee",
        "I want to know how long it takes to get a driving license",
        "I want to know about the driving license test/exam",
        "I want to know the driving license renewal process",
        "I want to know what to do if my driving license is lost or damaged",
        "I want to know how to check my driving license application status",
        "I want to know the driving license categories (motorcycle, light vehicle, heavy vehicle)",
        "I want to know the difference between professional and non-professional driving licenses",
        "I have already applied, but I want to take the driving test sooner -- what should I do?",
        "I want to know how to change or reschedule my driving test exam date",
        "I want to know how to change or correct my name on my driving license",
        "I want to know how to update my information or address on my driving license",
    ],
}


def _format_driving_license_menu(language):
    """
    Build the "which driving-license topic?" menu shown for an
    ambiguous driving-license question. Mirrors _format_field_menu's
    shape but needs no {level} substitution, since driving licenses
    have no PSC/JSC/SSC/HSC-style levels.
    """

    key = "bn" if language == "bn" else "en"

    header = _DRIVING_LICENSE_MENU_HEADER[key]

    bullets = (chr(10) + chr(10)).join(
        f"\\u2022 {item}"
        for item in _DRIVING_LICENSE_MENU_ITEMS[key]
    )

    return header + (chr(10) + chr(10)) + bullets


# v1: one regex per menu sub-topic, reused from the coverage check
# that confirmed real KB content for 13 of these 16 topics (the
# remaining 3 -- category/type, expediting the exam, and name change
# -- were added as new KB records alongside this mechanism). A query
# is only truly ambiguous for driving_license if it matches NONE of
# these -- i.e. names no specific sub-topic at all, same philosophy
# as _is_ambiguous_correction_query for certificates.
_DRIVING_LICENSE_TOPIC_PATTERNS = {
    "process": re.compile(
        r"\\bprocess\\b|\\bprocedure\\b|\\bsteps?\\b|প্রক্রি" + _BN_YYA + r"া|ধাপ|সম্পূর্ণ",
        re.IGNORECASE,
    ),
    "learner": re.compile(r"লার্নার|learner", re.IGNORECASE),
    "eligibility": re.compile(
        r"যোগ্যতা|বয়স|eligib|\\bage\\b", re.IGNORECASE
    ),
    "documents": re.compile(r"কাগজপত্র|document", re.IGNORECASE),
    "fee": re.compile(r"ফি\\b|fee", re.IGNORECASE),
    "time": re.compile(
        r"কতদিন|কত\\s*সময়|how long|processing time", re.IGNORECASE
    ),
    "test": re.compile(
        r"টেস্ট|পরীক্ষা|\\btest\\b|\\bexam\\b", re.IGNORECASE
    ),
    "renewal": re.compile(r"নবায়ন|renew", re.IGNORECASE),
    "lost": re.compile(
        r"হারি|ক্ষতিগ্রস্ত|lost|damaged", re.IGNORECASE
    ),
    "status": re.compile(
        r"স্ট্যাটাস|অবস্থা|status", re.IGNORECASE
    ),
    "category": re.compile(
        r"ক্যাটাগরি|ধরন|category|motorcycle|মোটরসাইকেল|হালকা|ভারী"
        r"|heavy vehicle|light vehicle",
        re.IGNORECASE,
    ),
    "professional": re.compile(
        r"পেশাদার|professional|অপেশাদার|non-professional",
        re.IGNORECASE,
    ),
    "expedite": re.compile(
        r"দ্রুত|তাড়াতাড়ি|sooner|expedite", re.IGNORECASE
    ),
    "reschedule": re.compile(
        r"রিশিডিউল|তারিখ পরিবর্তন|reschedule", re.IGNORECASE
    ),
    "name_change": re.compile(
        r"নাম পরিবর্তন|নাম সংশোধন|name change|correct.{0,10}name",
        re.IGNORECASE,
    ),
    "address_update": re.compile(
        r"ঠিকানা|তথ্য আপডেট|address update|update.{0,10}information",
        re.IGNORECASE,
    ),
}


def _is_ambiguous_driving_license_query(query_analysis):
    """
    True when the query is about driving_license but names no
    specific sub-topic at all (none of _DRIVING_LICENSE_TOPIC_PATTERNS
    match) -- e.g. a bare "driving license korte chai" with no
    further signal. Mirrors _is_ambiguous_correction_query's
    philosophy: only show the menu when we genuinely don't know what
    the user is asking about.
    """

    if query_analysis.likely_services != ["driving_license"]:
        return False

    raw_query = query_analysis.raw_query or ""

    for pattern in _DRIVING_LICENSE_TOPIC_PATTERNS.values():
        if pattern.search(raw_query):
            return False

    return True


def _prefer_intent(
'''

direct_src = safe_replace(direct_src, anchor_a_old, new_block)

# --- 1b. Insert the "2c" call site after the certificate menu block ---

anchor_b_old = '''            "abstained": False,
        }

    # ---------------------------------------------------------------
    # 3. Prefer intent/entity-specific evidence'''

anchor_b_new = '''            "abstained": False,
        }

    # ---------------------------------------------------------------
    # 2c. Ambiguous driving-license query (no specific sub-topic
    # named -- see _is_ambiguous_driving_license_query)
    # ---------------------------------------------------------------

    if _is_ambiguous_driving_license_query(query_analysis):

        return {
            "answer": _format_driving_license_menu(language),
            "grounded": True,
            "confidence": assessment.confidence,
            "citations": [],
            "citation_validation": None,
            "abstained": False,
        }

    # ---------------------------------------------------------------
    # 3. Prefer intent/entity-specific evidence'''

direct_src = safe_replace(direct_src, anchor_b_old, anchor_b_new)

with open(DIRECT_PY, "w", encoding="utf-8") as f:
    f.write(direct_src)

print("Patched", DIRECT_PY)


# ---------------------------------------------------------------
# 2. Add 3 new KB chunks for the confirmed gaps
# ---------------------------------------------------------------

backup(KB_JSON, "driving_license_gap_records")

with open(KB_JSON, encoding="utf-8") as f:
    kb_data = json.load(f)

is_list = isinstance(kb_data, list)
chunks = kb_data if is_list else kb_data.get("chunks", kb_data)

now = "2026-11-07T00:00:00+00:00"


def make_chunk(chunk_id, subtopic, q_bn, q_en, content_bn, content_en,
               summary_bn, summary_en, source_title, source_url,
               authority_level, confidence_notes):
    h = hashlib.sha256((content_bn + content_en).encode("utf-8")).hexdigest()[:16]
    return {
        "chunk_id": chunk_id,
        "parent_document_id": "manual_addition::driving_license_menu_gap_fill",
        "version": 1,
        "content_hash": f"sha256:{h}",
        "service_id": "driving_license",
        "service_name_en": "Driving License",
        "agency": "BRTA",
        "topic": "faq",
        "subtopic": subtopic,
        "content_bn": content_bn,
        "content_en": content_en,
        "language": "mixed",
        "source_title": source_title,
        "source_url": source_url,
        "source_type": "other",
        "authority_level": authority_level,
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
        "extracted_by": "rule",
        "_orig_question_bn": q_bn,
        "_orig_question_en": q_en,
        "created_at": now,
        "updated_at": now,
        "summary_bn": summary_bn,
        "summary_en": summary_en,
    }


new_chunks = [
    make_chunk(
        chunk_id="dlqa_category_class",
        subtopic="driving_license_faq",
        q_bn="ড্রাইভিং লাইসেন্সের ক্যাটাগরি/ধরন (মোটরসাইকেল, হালকা যান, ভারী যান) সম্পর্কে জানতে চাই",
        q_en="I want to know the driving license categories (motorcycle, light vehicle, heavy vehicle)",
        content_bn=(
            "বাংলাদেশে ড্রাইভিং লাইসেন্স সাধারণত যানবাহনের ধরন ও ওজন অনুযায়ী বিভিন্ন "
            "ক্যাটাগরিতে ভাগ করা হয়। সাধারণভাবে রয়েছে: মোটরসাইকেল (আলাদা ক্যাটাগরি), "
            "হালকা যান (সাধারণত প্রায় ২৫০০ কেজি পর্যন্ত ওজনের গাড়ি/জিপ/মাইক্রোবাস), "
            "মাঝারি যান (প্রায় ২৫০০ থেকে ৬৫০০ কেজি) এবং ভারী যান (৬৫০০ কেজির বেশি "
            "ওজনের বাস/ট্রাক)। এছাড়া লাইসেন্স অপেশাদার (ব্যক্তিগত গাড়ি/মোটরসাইকেলের জন্য) "
            "ও পেশাদার (ভাড়ায়/বাণিজ্যিকভাবে গাড়ি চালানোর জন্য) -- এই দুই ধরনেও ভাগ করা হয়। "
            "আপনার গাড়ির ধরন ও ওজন অনুযায়ী ঠিক কোন ক্যাটাগরি প্রযোজ্য তা নিশ্চিত হতে "
            "নিকটস্থ BRTA সার্কেল অফিসে যোগাযোগ করুন, কারণ নির্দিষ্ট সীমা পরিবর্তন হতে পারে।"
        ),
        content_en=(
            "In Bangladesh, driving licenses are generally divided into categories "
            "based on vehicle type and weight: Motorcycle (its own category), Light "
            "vehicle (roughly up to 2,500 kg -- car/jeep/microbus), Medium vehicle "
            "(roughly 2,500-6,500 kg), and Heavy vehicle (over 6,500 kg -- bus/truck). "
            "Licenses are also split into Non-professional (private car/motorcycle) "
            "and Professional (hired/commercial driving). To confirm exactly which "
            "category applies to your vehicle, please contact your nearest BRTA "
            "circle office, as exact limits can change."
        ),
        summary_bn="ড্রাইভিং লাইসেন্সের ক্যাটাগরি: মোটরসাইকেল, হালকা/মাঝারি/ভারী যান এবং পেশাদার/অপেশাদার ভাগ।",
        summary_en="Driving license categories: motorcycle, light/medium/heavy vehicle, and professional/non-professional.",
        source_title=(
            "Driving licence in Bangladesh (Wikipedia); cross-checked with "
            "deshibiker.com and the BRTA driving license guide (bddti.com)"
        ),
        source_url="https://en.wikipedia.org/wiki/Driving_licence_in_Bangladesh",
        authority_level=4,
        confidence_notes=(
            "Synthesized from multiple secondary web sources (Wikipedia, "
            "deshibiker.com, bddti.com), not an official BRTA document; weight "
            "thresholds and category rules are cross-checked across sources but "
            "may change over time -- recommend confirming with a BRTA circle "
            "office for a specific vehicle."
        ),
    ),
    make_chunk(
        chunk_id="dlqa_exam_expedite_sooner",
        subtopic="driving_license_faq",
        q_bn="আমি আগেই আবেদন করেছি, এখন দ্রুত/তাড়াতাড়ি পরীক্ষা দিতে চাই — কী করব জানতে চাই",
        q_en="I have already applied, but I want to take the driving test sooner -- what should I do?",
        content_bn=(
            "ড্রাইভিং লাইসেন্স পরীক্ষার তারিখ সাধারণত BRTA-এর সিস্টেম অনুযায়ী "
            "স্বয়ংক্রিয়ভাবে নির্ধারিত হয়, এবং নির্দিষ্টভাবে পরীক্ষা আরও আগে/দ্রুত নেওয়ার "
            "জন্য কোনো নিশ্চিত সাধারণ প্রক্রিয়া পাওয়া যায়নি। আবেদন প্রক্রিয়ায় একটি "
            "'Exam Date Reschedule (Optional)' ধাপ আছে, যা দিয়ে তারিখ পরিবর্তন করা "
            "যায়, তবে এটি দ্রুত পরীক্ষার নিশ্চয়তা দেয় না। আগে পরীক্ষা দিতে চাইলে "
            "সরাসরি আপনার সংশ্লিষ্ট BRTA সার্কেল অফিসে যোগাযোগ করে জেনে নিন এটি "
            "সম্ভব কিনা।"
        ),
        content_en=(
            "The driving test date is generally set automatically by BRTA's "
            "system, and we couldn't find a confirmed standard process "
            "specifically for getting an earlier exam date. The application "
            "process does include an 'Exam Date Reschedule (Optional)' step "
            "that lets you change the date, but it doesn't guarantee an "
            "earlier slot. If you'd like the exam sooner, please contact your "
            "relevant BRTA circle office directly to ask whether this is "
            "possible."
        ),
        summary_bn="পরীক্ষার তারিখ আগে করার নিশ্চিত প্রক্রিয়া নেই; BRTA সার্কেল অফিসে যোগাযোগ করতে বলা হয়েছে।",
        summary_en="No confirmed process exists for getting an earlier exam date; directs to the BRTA circle office.",
        source_title=None,
        source_url=None,
        authority_level=3,
        confidence_notes=(
            "No official published process was found for expediting an "
            "already-scheduled exam date. This is a conservative, honest "
            "answer cross-referenced against the existing in-dataset "
            "'Exam Date Reschedule (Optional)' process step (qa_420cc2ae9491), "
            "which covers changing the date but not guaranteeing an earlier "
            "one. Not independently verified with BRTA."
        ),
    ),
    make_chunk(
        chunk_id="dlqa_name_change_correction",
        subtopic="driving_license_faq",
        q_bn="ড্রাইভিং লাইসেন্সে নাম পরিবর্তন/সংশোধন কীভাবে করব জানতে চাই",
        q_en="I want to know how to change or correct my name on my driving license",
        content_bn=(
            "ড্রাইভিং লাইসেন্সে নাম পরিবর্তন বা সংশোধন করতে হলে:\\n"
            "১. আপনার ড্রাইভিং লাইসেন্স এবং পরিচয় যাচাইয়ের জন্য প্রয়োজনীয় কাগজপত্র "
            "নিয়ে সংশ্লিষ্ট BRTA সার্কেল অফিসে যোগাযোগ করুন।\\n"
            "২. নাম সংশোধন বা পরিবর্তনের জন্য আবেদন প্রক্রিয়া, প্রয়োজনীয় দলিল এবং "
            "প্রযোজ্য ফি সম্পর্কে BRTA অফিস থেকে নিশ্চিত হোন।\\n"
            "৩. BRTA-এর নির্দেশনা অনুযায়ী প্রয়োজনীয় কাগজপত্র ও আবেদন জমা দিন।\\n"
            "নাম পরিবর্তন ও বানান সংশোধনের ক্ষেত্রে প্রয়োজনীয় কাগজপত্র ভিন্ন হতে পারে। "
            "তাই আবেদন করার আগে সংশ্লিষ্ট BRTA অফিস থেকে সর্বশেষ নিয়ম জেনে নিন।"
        ),
        content_en=(
            "To change or correct the name on a driving license in Bangladesh:\\n"
            "1. Contact your relevant BRTA circle office with your driving "
            "license and identification documents.\\n"
            "2. Confirm the application procedure, required supporting "
            "documents, and applicable fees for name correction or change.\\n"
            "3. Submit the application and required documents according to "
            "BRTA instructions.\\n"
            "The required documents may differ depending on whether you are "
            "correcting a spelling mistake or making a legal name change. "
            "Contact your relevant BRTA office for the latest requirements "
            "before applying."
        ),
        summary_bn="ড্রাইভিং লাইসেন্সে নাম পরিবর্তন/সংশোধনের জন্য BRTA সার্কেল অফিসে যোগাযোগ করার ধাপসমূহ।",
        summary_en="Steps to contact the BRTA circle office for a driving license name change or correction.",
        source_title=None,
        source_url=None,
        authority_level=3,
        confidence_notes=(
            "Conservative KB draft. BRTA's specific process, required "
            "documents, and fees for name correction have not been "
            "independently verified -- treat as general guidance only, not "
            "a confirmed official procedure. User should confirm with the "
            "relevant BRTA circle office before applying."
        ),
    ),
]

existing_ids = {c.get("chunk_id") for c in chunks}
for c in new_chunks:
    if c["chunk_id"] in existing_ids:
        raise SystemExit(f"ABORT: chunk_id {c['chunk_id']} already exists -- not re-adding.")

chunks.extend(new_chunks)

if not is_list:
    kb_data["chunks"] = chunks

with open(KB_JSON, "w", encoding="utf-8") as f:
    json.dump(kb_data, f, ensure_ascii=False, indent=4)

print(f"Added {len(new_chunks)} new driving_license chunks to {KB_JSON}")
print("Done.")