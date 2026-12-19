"""
Fixes 3 bugs found during testing of the driving-license menu patch:

1. The "fee" sub-topic pattern used \\b right after a Bangla vowel
   sign (ফি\\b), which Python's regex engine doesn't treat as a word
   boundary there (combining marks aren't "word" characters to \\b).
   Result: a plain fee question incorrectly triggered the ambiguous
   menu instead of answering directly.

2. Menu item 13 ("I already applied, want the exam sooner") was the
   one bullet that didn't explicitly say "driving license" in either
   language -- breaking the house rule and breaking routing for that
   topic.

3. Testing showed the shared retrieval/rerank pipeline cross-matches
   the 3 new gap answers (category, expedite, name change) with each
   other or with the generic overview chunk via lexical overlap. To
   guarantee correctness without touching the shared pipeline (used
   by all 9 services), these 3 topics now return their curated answer
   directly -- same technique already used for the certificate-
   correction menu -- instead of going through retrieval.

Backs up direct.py first. Every edit is exact-match-checked; nothing
is written if an anchor doesn't match exactly once.
"""

import shutil

DIRECT_PY = "app/generation/direct.py"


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


backup(DIRECT_PY, "driving_license_menu_fixes")

with open(DIRECT_PY, encoding="utf-8") as f:
    src = f.read()

# --- Fix 1: the fee regex's broken \b-after-Bangla-vowel-sign ---

old_fee = '    "fee": re.compile(r"ফি\\b|fee", re.IGNORECASE),'
new_fee = '    "fee": re.compile(r"(?:^|\\s)ফি(?:\\s|$|[।,.?!])|\\bfee\\b", re.IGNORECASE),'
src = safe_replace(src, old_fee, new_fee)

# --- Fix 2: menu item 13 didn't name driving license ---

old_item13_bn = (
    '        "আমি আগেই আবেদন করেছি, এখন দ্রুত/তাড়াতাড়ি পরীক্ষা দিতে চাই — কী করব জানতে চাই",'
)
new_item13_bn = (
    '        "ড্রাইভিং লাইসেন্সের জন্য আমি আগেই আবেদন করেছি, এখন দ্রুত/তাড়াতাড়ি পরীক্ষা দিতে চাই — কী করব জানতে চাই",'
)
src = safe_replace(src, old_item13_bn, new_item13_bn)

old_item13_en = (
    '        "I have already applied, but I want to take the driving test sooner -- what should I do?",'
)
new_item13_en = (
    '        "I have already applied for a driving license, but I want to take the driving test sooner -- what should I do?",'
)
src = safe_replace(src, old_item13_en, new_item13_en)

# --- Fix 3: add direct-answer bypass for the 3 gap topics ---

anchor_c_old = '''    for pattern in _DRIVING_LICENSE_TOPIC_PATTERNS.values():
        if pattern.search(raw_query):
            return False

    return True


def _prefer_intent('''

anchor_c_new = '''    for pattern in _DRIVING_LICENSE_TOPIC_PATTERNS.values():
        if pattern.search(raw_query):
            return False

    return True


# v1: these 3 sub-topics had no reliable existing KB coverage
# (confirmed by direct content audit) and, during testing, the
# shared retrieval/rerank pipeline cross-matched the new curated
# chunks with each other and with the generic overview chunk via
# lexical overlap. Returning the curated text directly here --
# the same technique already used for the certificate-correction
# menu -- sidesteps that ranking issue for just these 3 items
# without touching the shared retrieval/rerank code used by all
# 9 services.
_DRIVING_LICENSE_GAP_ANSWERS = {
    "category": {
        "bn": (
            "বাংলাদেশে ড্রাইভিং লাইসেন্স সাধারণত যানবাহনের ধরন ও ওজন অনুযায়ী বিভিন্ন "
            "ক্যাটাগরিতে ভাগ করা হয়। সাধারণভাবে রয়েছে: মোটরসাইকেল (আলাদা ক্যাটাগরি), "
            "হালকা যান (সাধারণত প্রায় ২৫০০ কেজি পর্যন্ত ওজনের গাড়ি/জিপ/মাইক্রোবাস), "
            "মাঝারি যান (প্রায় ২৫০০ থেকে ৬৫০০ কেজি) এবং ভারী যান (৬৫০০ কেজির বেশি "
            "ওজনের বাস/ট্রাক)। এছাড়া লাইসেন্স অপেশাদার (ব্যক্তিগত গাড়ি/মোটরসাইকেলের জন্য) "
            "ও পেশাদার (ভাড়ায়/বাণিজ্যিকভাবে গাড়ি চালানোর জন্য) -- এই দুই ধরনেও ভাগ করা হয়। "
            "আপনার গাড়ির ধরন ও ওজন অনুযায়ী ঠিক কোন ক্যাটাগরি প্রযোজ্য তা নিশ্চিত হতে "
            "নিকটস্থ BRTA সার্কেল অফিসে যোগাযোগ করুন, কারণ নির্দিষ্ট সীমা পরিবর্তন হতে পারে।"
        ),
        "en": (
            "In Bangladesh, driving licenses are generally divided into categories "
            "based on vehicle type and weight: Motorcycle (its own category), Light "
            "vehicle (roughly up to 2,500 kg -- car/jeep/microbus), Medium vehicle "
            "(roughly 2,500-6,500 kg), and Heavy vehicle (over 6,500 kg -- bus/truck). "
            "Licenses are also split into Non-professional (private car/motorcycle) "
            "and Professional (hired/commercial driving). To confirm exactly which "
            "category applies to your vehicle, please contact your nearest BRTA "
            "circle office, as exact limits can change."
        ),
    },
    "expedite": {
        "bn": (
            "ড্রাইভিং লাইসেন্স পরীক্ষার তারিখ সাধারণত BRTA-এর সিস্টেম অনুযায়ী "
            "স্বয়ংক্রিয়ভাবে নির্ধারিত হয়, এবং নির্দিষ্টভাবে পরীক্ষা আরও আগে/দ্রুত নেওয়ার "
            "জন্য কোনো নিশ্চিত সাধারণ প্রক্রিয়া পাওয়া যায়নি। আবেদন প্রক্রিয়ায় একটি "
            "'Exam Date Reschedule (Optional)' ধাপ আছে, যা দিয়ে তারিখ পরিবর্তন করা "
            "যায়, তবে এটি দ্রুত পরীক্ষার নিশ্চয়তা দেয় না। আগে পরীক্ষা দিতে চাইলে "
            "সরাসরি আপনার সংশ্লিষ্ট BRTA সার্কেল অফিসে যোগাযোগ করে জেনে নিন এটি "
            "সম্ভব কিনা।"
        ),
        "en": (
            "The driving test date is generally set automatically by BRTA's "
            "system, and we couldn't find a confirmed standard process "
            "specifically for getting an earlier exam date. The application "
            "process does include an 'Exam Date Reschedule (Optional)' step "
            "that lets you change the date, but it doesn't guarantee an "
            "earlier slot. If you'd like the exam sooner, please contact your "
            "relevant BRTA circle office directly to ask whether this is "
            "possible."
        ),
    },
    "name_change": {
        "bn": (
            "ড্রাইভিং লাইসেন্সে নাম পরিবর্তন বা সংশোধন করতে হলে:\\n"
            "১. আপনার ড্রাইভিং লাইসেন্স এবং পরিচয় যাচাইয়ের জন্য প্রয়োজনীয় কাগজপত্র "
            "নিয়ে সংশ্লিষ্ট BRTA সার্কেল অফিসে যোগাযোগ করুন।\\n"
            "২. নাম সংশোধন বা পরিবর্তনের জন্য আবেদন প্রক্রিয়া, প্রয়োজনীয় দলিল এবং "
            "প্রযোজ্য ফি সম্পর্কে BRTA অফিস থেকে নিশ্চিত হোন।\\n"
            "৩. BRTA-এর নির্দেশনা অনুযায়ী প্রয়োজনীয় কাগজপত্র ও আবেদন জমা দিন।\\n"
            "নাম পরিবর্তন ও বানান সংশোধনের ক্ষেত্রে প্রয়োজনীয় কাগজপত্র ভিন্ন হতে পারে। "
            "তাই আবেদন করার আগে সংশ্লিষ্ট BRTA অফিস থেকে সর্বশেষ নিয়ম জেনে নিন।"
        ),
        "en": (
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
    },
}


def _is_driving_license_gap_query(query_analysis):
    """
    Returns the gap key ("category" / "expedite" / "name_change")
    when the query clearly asks about one of the 3 menu sub-topics
    that had no reliable existing KB coverage. Returns None otherwise.
    """

    if query_analysis.likely_services != ["driving_license"]:
        return None

    raw_query = query_analysis.raw_query or ""

    for key in ("category", "expedite", "name_change"):
        if _DRIVING_LICENSE_TOPIC_PATTERNS[key].search(raw_query):
            return key

    return None


def _prefer_intent('''

src = safe_replace(src, anchor_c_old, anchor_c_new)

# --- Fix 3b: wire the new bypass into answer_direct(), as "2d" ---

anchor_d_old = '''    if _is_ambiguous_driving_license_query(query_analysis):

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

anchor_d_new = '''    if _is_ambiguous_driving_license_query(query_analysis):

        return {
            "answer": _format_driving_license_menu(language),
            "grounded": True,
            "confidence": assessment.confidence,
            "citations": [],
            "citation_validation": None,
            "abstained": False,
        }

    # ---------------------------------------------------------------
    # 2d. Driving-license gap topics (category, exam-expediting, name
    # change) -- answered directly from a curated record instead of
    # going through retrieval/rerank (see _is_driving_license_gap_query)
    # ---------------------------------------------------------------

    _dl_gap_key = _is_driving_license_gap_query(query_analysis)

    if _dl_gap_key:

        _dl_gap_lang = "bn" if language == "bn" else "en"

        return {
            "answer": _DRIVING_LICENSE_GAP_ANSWERS[_dl_gap_key][_dl_gap_lang],
            "grounded": True,
            "confidence": assessment.confidence,
            "citations": [],
            "citation_validation": None,
            "abstained": False,
        }

    # ---------------------------------------------------------------
    # 3. Prefer intent/entity-specific evidence'''

src = safe_replace(src, anchor_d_old, anchor_d_new)

with open(DIRECT_PY, "w", encoding="utf-8") as f:
    f.write(src)

print("Patched", DIRECT_PY)
print("Done.")