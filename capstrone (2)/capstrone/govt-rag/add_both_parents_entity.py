# -*- coding: utf-8 -*-
import io
import json
import hashlib
import shutil
from datetime import datetime, timezone

QU_PATH = "app/retrieval/query_understanding.py"
DIRECT_PATH = "app/generation/direct.py"
KB_PATH = "data/processed/kb_chunks_all.json"


def load_text(path):
    with io.open(path, "r", encoding="utf-8") as f:
        return f.read()


def save_text(path, text):
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def apply_edit(text, old, new, label):
    count = text.count(old)
    if count != 1:
        raise SystemExit(
            "FAILED edit '%s': expected exactly 1 match, found %d. "
            "Stopping here so nothing is half-patched -- no file was "
            "written by this run." % (label, count)
        )
    return text.replace(old, new, 1)


def make_chunk(chunk_id, level_code, orig_q_bn, orig_q_en, content_bn, content_en):
    h = hashlib.sha256(content_en.encode("utf-8")).hexdigest()[:16]
    now = datetime.now(timezone.utc).isoformat()
    return {
        "chunk_id": chunk_id,
        "parent_document_id": "education_cert_qa_300::both_parents_" + level_code,
        "version": 1,
        "content_hash": "sha256:" + h,
        "service_id": "education_certificate_correction",
        "service_name_en": "Education Certificate (PSC/JSC/SSC/HSC)",
        "agency": "Education Boards / DPE",
        "agency_name_bn": "শিক্ষা বোর্ড / প্রাথমিক শিক্ষা অধিদপ্তর",
        "topic": "overview",
        "subtopic": "both_parents_name",
        "content_bn": content_bn,
        "content_en": content_en,
        "language": "bn",
        "_orig_question_bn": orig_q_bn,
        "_orig_question_en": orig_q_en,
        "source_title": "User-supplied Education Certificate Q&A set (300 questions: PSC/JSC/SSC/HSC)",
        "source_url": None,
        "source_type": "provider_supplied",
        "authority_level": 3,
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
        "confidence_notes": (
            "Added to fill a gap: the original 300-question PSC/JSC/SSC/HSC "
            "set had no dedicated answer for correcting both parents' names "
            "together, so such questions were only ever resolved to a "
            "single parent's entity. Written by the project owner in the "
            "same style and confidence level as the rest of this source "
            "set -- provider_asserted, not independently re-verified "
            "against a primary source."
        ),
        "extracted_by": "human",
        "created_at": now,
        "updated_at": now,
    }


NEW_CHUNKS = [
    make_chunk(
        "eduqa_both_parents_psc",
        "psc",
        "আমার PSC সার্টিফিকেটে বাবা ও মা দুজনের নামই ভুল আছে, কী করব?",
        "I want to correct both my father's and mother's names on my PSC certificate. What should I do?",
        "আপনার PSC সার্টিফিকেটে বাবা ও মা দুজনের নামই ভুল থাকলে প্রথমে আপনার PSC সার্টিফিকেট ও অন্যান্য প্রাসঙ্গিক একাডেমিক কাগজপত্র সংগ্রহ করতে হবে।\n"
        "সংশোধন প্রক্রিয়া জানতে প্রাথমিক বিদ্যালয় বা আপনার PSC রেকর্ডের দায়িত্বে থাকা কর্তৃপক্ষের সঙ্গে যোগাযোগ করতে হবে।\n"
        "দায়িত্বশীল কর্তৃপক্ষের নিয়ম অনুযায়ী দুজনের নাম সংশোধনের জন্য একটি আবেদন তৈরি করতে হবে এবং প্রয়োজনে জন্ম নিবন্ধন সনদ ও বাবা-মায়ের জাতীয় পরিচয়পত্রের মতো সহায়ক কাগজপত্র দিতে হবে।\n"
        "প্রয়োজনীয় কাগজপত্রসহ আবেদন জমা দিয়ে কর্তৃপক্ষের পর্যালোচনার জন্য অপেক্ষা করুন।\n"
        "আবেদনের অবস্থা পরীক্ষা করুন এবং দায়িত্বশীল কর্তৃপক্ষের পক্ষ থেকে জানানো পরবর্তী নির্দেশনা অনুসরণ করুন, প্রয়োজনে SMS-এর মাধ্যমেও।\n"
        "মনে রাখবেন: দায়িত্বশীল কর্তৃপক্ষ, প্রয়োজনীয় কাগজপত্র এবং সংশোধন প্রক্রিয়া সংশ্লিষ্ট অফিসের কাছ থেকে নিশ্চিত করে নিতে হবে।",
        "If both your father's and mother's names are incorrect on your PSC certificate, first collect your PSC certificate and other relevant academic documents.\n"
        "Contact the primary school or the authority responsible for your PSC records to learn about the correction procedure.\n"
        "Prepare an application to correct both names according to the responsible authority's rules, and provide supporting documents such as your birth registration certificate and your parents' NID cards, if required.\n"
        "Submit the application with the necessary documents and wait for the authority to review it.\n"
        "Check your application status and follow any further instructions communicated by the responsible authority, including through SMS if applicable.\n"
        "Note: the responsible authority, required documents, and correction procedure should be confirmed with the relevant office.",
    ),
    make_chunk(
        "eduqa_both_parents_jsc",
        "jsc",
        "আমার JSC সার্টিফিকেটে বাবা ও মা দুজনের নামই ভুল আছে, কী করব?",
        "I want to correct both my father's and mother's names on my JSC certificate. What should I do?",
        "আপনার JSC সার্টিফিকেটে বাবা ও মা দুজনের নামই ভুল থাকলে প্রথমে আপনার JSC সার্টিফিকেট, মার্কশিট, রেজিস্ট্রেশন কার্ড এবং অন্যান্য প্রাসঙ্গিক একাডেমিক কাগজপত্র (যদি থাকে) সংগ্রহ করতে হবে।\n"
        "সার্টিফিকেট সংশোধন প্রক্রিয়া জানতে আপনার স্কুল বা সংশ্লিষ্ট শিক্ষা বোর্ডের সঙ্গে যোগাযোগ করতে হবে।\n"
        "বোর্ডের নিয়ম অনুযায়ী দুজনের নাম সংশোধনের জন্য একটি আবেদন তৈরি করতে হবে এবং বোর্ডের চাহিদা অনুযায়ী জন্ম নিবন্ধন সনদ ও বাবা-মায়ের জাতীয় পরিচয়পত্রের মতো সহায়ক কাগজপত্র দিতে হবে।\n"
        "আবেদন জমা দিয়ে বোর্ডের পর্যালোচনার জন্য অপেক্ষা করুন।\n"
        "আবেদনের অবস্থা পরীক্ষা করুন এবং বোর্ডের পক্ষ থেকে জানানো পরবর্তী নির্দেশনা অনুসরণ করুন, প্রয়োজনে SMS-এর মাধ্যমেও।\n"
        "মনে রাখবেন: প্রয়োজনীয় কাগজপত্র ও প্রক্রিয়া শিক্ষা বোর্ড ভেদে ভিন্ন হতে পারে -- বিদ্যমান JSC রেকর্ডের জন্য বর্তমান প্রক্রিয়া সংশ্লিষ্ট বোর্ডের কাছ থেকে নিশ্চিত করে নিন।",
        "If both your father's and mother's names are incorrect on your JSC certificate, first collect your JSC certificate, marksheet, registration card, and other relevant academic documents, if available.\n"
        "Contact your school or the relevant education board to learn about the certificate correction procedure.\n"
        "Prepare an application to correct both names according to the board's rules, and provide supporting documents such as your birth registration certificate and your parents' NID cards, as required by the board.\n"
        "Submit the application and wait for the board to review it.\n"
        "Check your application status and follow any further instructions communicated by the board, including through SMS if applicable.\n"
        "Note: required documents and procedures may vary by education board -- confirm the current procedure for existing JSC records with the relevant board.",
    ),
    make_chunk(
        "eduqa_both_parents_ssc",
        "ssc",
        "আমার SSC সার্টিফিকেটে বাবা ও মা দুজনের নামই ভুল আছে, কী করব?",
        "I want to correct both my father's and mother's names on my SSC certificate. What should I do?",
        "আপনার SSC সার্টিফিকেটে বাবা ও মা দুজনের নামই ভুল থাকলে প্রথমে আপনার SSC সার্টিফিকেট, মার্কশিট, রেজিস্ট্রেশন কার্ড এবং অন্যান্য প্রাসঙ্গিক একাডেমিক কাগজপত্র সংগ্রহ করতে হবে।\n"
        "সার্টিফিকেট সংশোধন প্রক্রিয়া জানতে আপনার স্কুলের সঙ্গে যোগাযোগ করতে হবে।\n"
        "সংশ্লিষ্ট শিক্ষা বোর্ডের নিয়ম অনুযায়ী দুজনের নাম সংশোধনের জন্য একটি আবেদন তৈরি করতে হবে এবং বোর্ডের চাহিদা অনুযায়ী জন্ম নিবন্ধন সনদ ও বাবা-মায়ের জাতীয় পরিচয়পত্রের মতো সহায়ক কাগজপত্র দিতে হবে।\n"
        "আবেদন জমা দিয়ে বোর্ডের পর্যালোচনার জন্য অপেক্ষা করুন।\n"
        "আবেদনের অবস্থা পরীক্ষা করুন এবং বোর্ডের পক্ষ থেকে জানানো পরবর্তী নির্দেশনা অনুসরণ করুন, প্রয়োজনে SMS-এর মাধ্যমেও।\n"
        "মনে রাখবেন: প্রয়োজনীয় কাগজপত্র ও প্রক্রিয়া শিক্ষা বোর্ড ভেদে ভিন্ন হতে পারে।",
        "If both your father's and mother's names are incorrect on your SSC certificate, first collect your SSC certificate, marksheet, registration card, and other relevant academic documents.\n"
        "Contact your school to learn about the certificate correction procedure.\n"
        "Prepare an application to correct both names according to the relevant education board's rules, and provide supporting documents such as your birth registration certificate and your parents' NID cards, as required by the board.\n"
        "Submit the application and wait for the board to review it.\n"
        "Check your application status and follow any further instructions communicated by the board, including through SMS if applicable.\n"
        "Note: required documents and procedures may vary by education board.",
    ),
    make_chunk(
        "eduqa_both_parents_hsc",
        "hsc",
        "আমার HSC সার্টিফিকেটে বাবা ও মা দুজনের নামই ভুল আছে, কী করব?",
        "I want to correct both my father's and mother's names on my HSC certificate. What should I do?",
        "আপনার HSC সার্টিফিকেটে বাবা ও মা দুজনের নামই ভুল থাকলে প্রথমে আপনার HSC সার্টিফিকেট, মার্কশিট, রেজিস্ট্রেশন কার্ড এবং অন্যান্য প্রাসঙ্গিক একাডেমিক কাগজপত্র সংগ্রহ করতে হবে।\n"
        "সার্টিফিকেট সংশোধন প্রক্রিয়া জানতে আপনার কলেজের সঙ্গে যোগাযোগ করতে হবে।\n"
        "সংশ্লিষ্ট শিক্ষা বোর্ডের নিয়ম অনুযায়ী দুজনের নাম সংশোধনের জন্য একটি আবেদন তৈরি করতে হবে এবং বোর্ডের চাহিদা অনুযায়ী জন্ম নিবন্ধন সনদ ও বাবা-মায়ের জাতীয় পরিচয়পত্রের মতো সহায়ক কাগজপত্র দিতে হবে।\n"
        "আবেদন জমা দিয়ে বোর্ডের পর্যালোচনার জন্য অপেক্ষা করুন।\n"
        "আবেদনের অবস্থা পরীক্ষা করুন এবং বোর্ডের পক্ষ থেকে জানানো পরবর্তী নির্দেশনা অনুসরণ করুন, প্রয়োজনে SMS-এর মাধ্যমেও।\n"
        "মনে রাখবেন: প্রয়োজনীয় কাগজপত্র ও প্রক্রিয়া শিক্ষা বোর্ড ভেদে ভিন্ন হতে পারে।",
        "If both your father's and mother's names are incorrect on your HSC certificate, first collect your HSC certificate, marksheet, registration card, and other relevant academic documents.\n"
        "Contact your college to learn about the certificate correction procedure.\n"
        "Prepare an application to correct both names according to the relevant education board's rules, and provide supporting documents such as your birth registration certificate and your parents' NID cards, as required by the board.\n"
        "Submit the application and wait for the board to review it.\n"
        "Check your application status and follow any further instructions communicated by the board, including through SMS if applicable.\n"
        "Note: required documents and procedures may vary by education board.",
    ),
]


def main():
    shutil.copyfile(QU_PATH, QU_PATH + ".backup_before_both_parents_fix.py")
    shutil.copyfile(DIRECT_PATH, DIRECT_PATH + ".backup_before_both_parents_fix.py")
    shutil.copyfile(KB_PATH, KB_PATH + ".backup_before_both_parents_records.json")

    # =================================================================
    # 1. query_understanding.py -- detect the "both parents" entity
    # =================================================================
    qu = load_text(QU_PATH)

    qu = apply_edit(
        qu,
        '_ENTITY_PATTERNS = [\n'
        '    ("father_name", re.compile(r"বাবা(র)?|পিতা(র)?|\\bbaba(r)?\\b|\\bfather\'?s?\\b", re.IGNORECASE)),\n'
        '    ("mother_name", re.compile(r"মা(য়ের|র)?|মাতা(র)?|\\bma+(yer|r)?\\b|\\bmother\'?s?\\b", re.IGNORECASE)),\n'
        '    ("date_of_birth", re.compile(r"জন্ম\\s*তারিখ|জন্মতারিখ|\\bdob\\b|\\bdate\\s+of\\s+birth\\b"\n'
        '                                 r"|\\bbirth\\s*date\\b|\\bjonmo\\s*tarikh\\b", re.IGNORECASE)),\n'
        '    ("address", re.compile(r"ঠিকানা|\\baddress\\b|\\bthikana\\b", re.IGNORECASE)),\n'
        '    # "own name" is deliberately checked LAST and only matches generic name\n'
        '    # words -- father_name/mother_name above already claimed anything that also\n'
        '    # mentions a parent, so this only fires for a name question with no parent\n'
        '    # mentioned (e.g. "নিজের নাম", "NID-এর নাম পরিবর্তন করতে...").\n'
        '    ("name", re.compile(r"নাম|\\bname\\b|\\bnaam\\b", re.IGNORECASE)),\n'
        ']\n'
        '\n'
        '\n'
        'def detect_correction_entity(text_lower: str) -> str | None:\n'
        '    """WHO the correction concerns (father/mother/self-name/DOB/address), or\n'
        '    None if the question does not mention a correctable field at all."""\n'
        '    for entity, pattern in _ENTITY_PATTERNS:\n'
        '        if pattern.search(text_lower):\n'
        '            return entity\n'
        '    return None',
        '_ENTITY_PATTERNS = [\n'
        '    ("father_name", re.compile(r"বাবা(র)?|পিতা(র)?|\\bbaba(r)?\\b|\\bfather\'?s?\\b", re.IGNORECASE)),\n'
        '    ("mother_name", re.compile(r"মা(য়ের|র)?|মাতা(র)?|\\bma+(yer|r)?\\b|\\bmother\'?s?\\b", re.IGNORECASE)),\n'
        '    ("date_of_birth", re.compile(r"জন্ম\\s*তারিখ|জন্মতারিখ|\\bdob\\b|\\bdate\\s+of\\s+birth\\b"\n'
        '                                 r"|\\bbirth\\s*date\\b|\\bjonmo\\s*tarikh\\b", re.IGNORECASE)),\n'
        '    ("address", re.compile(r"ঠিকানা|\\baddress\\b|\\bthikana\\b", re.IGNORECASE)),\n'
        '    # "own name" is deliberately checked LAST and only matches generic name\n'
        '    # words -- father_name/mother_name above already claimed anything that also\n'
        '    # mentions a parent, so this only fires for a name question with no parent\n'
        '    # mentioned (e.g. "নিজের নাম", "NID-এর নাম পরিবর্তন করতে...").\n'
        '    ("name", re.compile(r"নাম|\\bname\\b|\\bnaam\\b", re.IGNORECASE)),\n'
        ']\n'
        '\n'
        '_ENTITY_PATTERN_MAP = dict(_ENTITY_PATTERNS)\n'
        '\n'
        '# v10 fix (found in real testing): a question can ask to correct BOTH\n'
        '# parents\' names at once -- "আমার বাবা ও মায়ের নাম ভুল", "correct both my\n'
        '# father\'s and mother\'s name", or simply "parents\' name" / "পিতামাতার নাম".\n'
        '# Fires either on an explicit "parents" word, or when the father_name AND\n'
        '# mother_name patterns above both match the same question -- covering any\n'
        '# order/wording ("father and mother", "mother and father", "বাবা ও মা",\n'
        '# "মা ও বাবা") without duplicating those patterns here.\n'
        '_BOTH_PARENTS_RE = re.compile(\n'
        '    r"পিতামাতা|বাবা[-\\s]?মা|মা[-\\s]?বাবা|\\bparents?\\b|\\bparent\'?s\\b",\n'
        '    re.IGNORECASE,\n'
        ')\n'
        '\n'
        '\n'
        'def detect_correction_entity(text_lower: str) -> str | None:\n'
        '    """WHO the correction concerns (father/mother/both parents/self-name/\n'
        '    DOB/address), or None if the question does not mention a correctable\n'
        '    field at all."""\n'
        '    if _BOTH_PARENTS_RE.search(text_lower) or (\n'
        '        _ENTITY_PATTERN_MAP["father_name"].search(text_lower)\n'
        '        and _ENTITY_PATTERN_MAP["mother_name"].search(text_lower)\n'
        '    ):\n'
        '        return "both_parents_name"\n'
        '\n'
        '    for entity, pattern in _ENTITY_PATTERNS:\n'
        '        if pattern.search(text_lower):\n'
        '            return entity\n'
        '    return None',
        "1: both-parents entity detection",
    )

    save_text(QU_PATH, qu)
    print("Patched", QU_PATH, "-- 1 edit applied.")

    # =================================================================
    # 2. direct.py -- wire the new entity into subtopic routing
    # =================================================================
    direct = load_text(DIRECT_PATH)

    direct = apply_edit(
        direct,
        '_ENTITY_TO_DOC_SUBTOPIC = {\n'
        '    "father_name": "father_name",\n'
        '    "mother_name": "mother_name",\n'
        '    "name": "name",\n'
        '    "date_of_birth": "date_of_birth",\n'
        '    "address": "address",\n'
        '}\n'
        '\n'
        '\n'
        '_ENTITY_TO_FEE_SUBTOPIC = {\n'
        '    "father_name": "name_dob",\n'
        '    "mother_name": "name_dob",\n'
        '    "name": "name_dob",\n'
        '    "date_of_birth": "name_dob",\n'
        '    "address": "address_other",\n'
        '}',
        '_ENTITY_TO_DOC_SUBTOPIC = {\n'
        '    "father_name": "father_name",\n'
        '    "mother_name": "mother_name",\n'
        '    "both_parents_name": "both_parents_name",\n'
        '    "name": "name",\n'
        '    "date_of_birth": "date_of_birth",\n'
        '    "address": "address",\n'
        '}\n'
        '\n'
        '\n'
        '_ENTITY_TO_FEE_SUBTOPIC = {\n'
        '    "father_name": "name_dob",\n'
        '    "mother_name": "name_dob",\n'
        '    "both_parents_name": "name_dob",\n'
        '    "name": "name_dob",\n'
        '    "date_of_birth": "name_dob",\n'
        '    "address": "address_other",\n'
        '}',
        "2: wire both_parents_name into subtopic maps",
    )

    save_text(DIRECT_PATH, direct)
    print("Patched", DIRECT_PATH, "-- 1 edit applied.")

    # =================================================================
    # 3. kb_chunks_all.json -- add the 4 new answer records
    # =================================================================
    with io.open(KB_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    chunks = data if isinstance(data, list) else data.get("chunks")
    if chunks is None:
        raise SystemExit(
            "Could not find the chunk list in the JSON file's top-level "
            "structure. Stopping without writing anything."
        )

    existing_ids = {c.get("chunk_id") for c in chunks}
    added = 0
    for new_chunk in NEW_CHUNKS:
        if new_chunk["chunk_id"] in existing_ids:
            print("Skipping", new_chunk["chunk_id"], "-- already exists.")
            continue
        chunks.append(new_chunk)
        added += 1

    with io.open(KB_PATH, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

    print("Added", added, "new both-parents records to", KB_PATH)
    print("\nBackups saved as:")
    print(" ", QU_PATH + ".backup_before_both_parents_fix.py")
    print(" ", DIRECT_PATH + ".backup_before_both_parents_fix.py")
    print(" ", KB_PATH + ".backup_before_both_parents_records.json")


if __name__ == "__main__":
    main()