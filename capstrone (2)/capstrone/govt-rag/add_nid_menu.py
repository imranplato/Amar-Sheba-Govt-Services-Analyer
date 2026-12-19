# -*- coding: utf-8 -*-
"""
Patch 1 of 2 for the Voter ID Card / NID menu feature.

Adds:
1. SERVICE_KEYWORDS["nid_registration"] gets bare "voter" terms added
   (ভোটার, ভোটার আইডি, ভোটার কার্ড, ভোটার নিবন্ধন, voter id, voter card) --
   without these, half the 23-item menu's own wording would never even
   route to the nid_registration/nid_correction services at all.
2. A 23-item ambiguous-query menu for Voter ID Card / NID topics in
   app/generation/direct.py, built the SAME way as the driving_license
   menu, but with the priority-ordering lesson baked in from the start
   (narrow/distinctive topics checked before broad/generic ones) --
   this avoided a real bug we had to fix after the fact for
   driving_license (where "test" stole matches from "expedite").
3. _is_ambiguous_nid_query() -- unlike driving_license's single-service
   gate, this checks for EITHER likely_services == ["nid_registration"]
   OR == ["nid_correction"], because query_understanding.py's own logic
   reclassifies correction-signal queries (e.g. "নাম ভুল") from
   nid_registration to nid_correction, and the user wants both grouped
   into one merged menu.

This patch does NOT yet add the 23 actual gap-answers (that's patch 2,
_NID_GAP_ANSWERS + _is_nid_gap_query) -- this patch only adds the menu
display + the pattern/priority scaffolding, so it can be tested on its
own first, same staged approach used for driving_license.
"""

import shutil

QU_PY = "app/retrieval/query_understanding.py"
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
            f"found {count}. Nothing was changed. Anchor was:\n{old[:300]}"
        )
    return text.replace(old, new, expected_count)


# ---------------------------------------------------------------------------
# Step 1: add "ভোটার" / "voter id" / "voter card" keywords to nid_registration
# ---------------------------------------------------------------------------

backup(QU_PY, "nid_voter_keywords")

with open(QU_PY, encoding="utf-8") as f:
    qu_src = f.read()

old_kw = '''    "nid_registration": [
        "nid", "national id", "এনআইডি", "জাতীয় পরিচয়পত্র", "new nid", "nid card",
        "voter registration", "nid korte", "nid banate",
    ],'''

new_kw = '''    "nid_registration": [
        "nid", "national id", "এনআইডি", "জাতীয় পরিচয়পত্র", "new nid", "nid card",
        "voter registration", "nid korte", "nid banate",
        "ভোটার", "ভোটার আইডি", "ভোটার কার্ড", "ভোটার নিবন্ধন", "voter id", "voter card",
    ],'''

qu_src = safe_replace(qu_src, old_kw, new_kw)

with open(QU_PY, "w", encoding="utf-8") as f:
    f.write(qu_src)

print("Patched", QU_PY, "-- added voter-id keywords to nid_registration")

# ---------------------------------------------------------------------------
# Step 2: add the 23-item NID menu + topic patterns + priority + gate
# ---------------------------------------------------------------------------

backup(DIRECT_PY, "nid_menu")

with open(DIRECT_PY, encoding="utf-8") as f:
    src = f.read()

anchor = "def _prefer_intent("
count = src.count(anchor)
if count != 1:
    raise SystemExit(
        f"ABORT: expected exactly 1 occurrence of 'def _prefer_intent(' as the "
        f"insertion anchor, found {count}. Nothing was changed."
    )

NEW_BLOCK = '''_NID_MENU_HEADER = {
    "bn": "আপনি ভোটার আইডি কার্ড/NID সম্পর্কে ঠিক কোন বিষয়ে জানতে চান, তা নির্দিষ্ট করে আবার জিজ্ঞাসা করুন:",
    "en": "Please specify which Voter ID Card/NID topic you'd like to know about, and ask again:",
}

_NID_MENU_ITEMS = {
    "bn": [
        "ভোটার আইডি কার্ড বা জাতীয় পরিচয়পত্র (NID) কী, তা জানতে চাই",
        "নতুন ভোটার/NID নিবন্ধনের সম্পূর্ণ প্রক্রিয়া জানতে চাই",
        "ভোটার হওয়ার জন্য ন্যূনতম বয়স ও যোগ্যতা জানতে চাই",
        "নতুন ভোটার/NID নিবন্ধনের জন্য কী কী কাগজপত্র লাগবে জানতে চাই",
        "ভোটার আইডি/NID কার্ড করতে কোনো ফি লাগে কি না জানতে চাই",
        "ভোটার আইডি/NID কার্ড পেতে কতদিন সময় লাগে জানতে চাই",
        "অনলাইনে (services.nidw.gov.bd) আবেদন কীভাবে করব জানতে চাই",
        "আমার ভোটার/NID নিবন্ধনের আবেদনের বর্তমান অবস্থা (স্ট্যাটাস) কীভাবে যাচাই করব জানতে চাই",
        "NID অ্যাকাউন্টের পাসওয়ার্ড ভুলে গেলে কী করব জানতে চাই",
        "ভোটার আইডি/NID কার্ড হারিয়ে গেলে বা ক্ষতিগ্রস্ত হলে কী করব (রিইস্যু/ডুপ্লিকেট) জানতে চাই",
        "অনলাইনে NID কার্ড ডাউনলোড বা প্রিন্ট কীভাবে করব জানতে চাই",
        "স্মার্ট কার্ড বনাম সাধারণ (লেমিনেটেড) NID কার্ডের মধ্যে পার্থক্য জানতে চাই",
        "আমার নাম ভোটার তালিকায় আছে কি না কীভাবে যাচাই করব জানতে চাই",
        "প্রবাসী/বিদেশে অবস্থানরত ব্যক্তিরা কীভাবে ভোটার/NID নিবন্ধন করতে পারবেন জানতে চাই",
        "ভোটার এলাকা বা কেন্দ্র স্থানান্তর (ঠিকানা বদলে ভোট দেওয়ার জায়গা পরিবর্তন) কীভাবে করব জানতে চাই",
        "ভোটার আইডি কার্ড এবং জাতীয় পরিচয়পত্র (NID) একই কি না, তা জানতে চাই",
        "ভোটার আইডি/NID কার্ডে নিজের নাম ভুল থাকলে কীভাবে সংশোধন করব জানতে চাই",
        "ভোটার আইডি/NID কার্ডে বাবার নাম ভুল থাকলে কীভাবে সংশোধন করব জানতে চাই",
        "ভোটার আইডি/NID কার্ডে মায়ের নাম ভুল থাকলে কীভাবে সংশোধন করব জানতে চাই",
        "ভোটার আইডি/NID কার্ডে জন্মতারিখ ভুল থাকলে কীভাবে সংশোধন করব জানতে চাই",
        "ভোটার আইডি/NID কার্ডে স্থায়ী ঠিকানা পরিবর্তন বা সংশোধন কীভাবে করব জানতে চাই",
        "ভোটার আইডি/NID কার্ডে বর্তমান ঠিকানা পরিবর্তন বা সংশোধন কীভাবে করব জানতে চাই",
        "ভোটার আইডি/NID কার্ডে অন্য কোনো তথ্য ভুল থাকলে বা পরিবর্তন করতে চাইলে কীভাবে করব জানতে চাই",
    ],
    "en": [
        "I want to know what a Voter ID Card or National ID (NID) is",
        "I want to know the complete process for new voter/NID registration",
        "I want to know the minimum age and eligibility to become a voter",
        "I want to know what documents are needed for new voter/NID registration",
        "I want to know if there's a fee for getting a Voter ID/NID card",
        "I want to know how long it takes to get a Voter ID/NID card",
        "I want to know how to apply online (services.nidw.gov.bd)",
        "I want to know how to check my voter/NID registration application status",
        "I want to know what to do if I forgot my NID account password",
        "I want to know what to do if my Voter ID/NID card is lost or damaged (reissue/duplicate)",
        "I want to know how to download or print my NID card online",
        "I want to know the difference between a Smart Card and a regular (laminated) NID card",
        "I want to know how to check if my name is on the voter list",
        "I want to know how expatriates/people living abroad can register as voters/NID holders",
        "I want to know how to transfer my voting area or center (when my address changes)",
        "I want to know if a Voter ID Card and an NID are the same thing",
        "I want to know how to correct my own name if it's wrong on my Voter ID/NID card",
        "I want to know how to correct my father's name if it's wrong on my Voter ID/NID card",
        "I want to know how to correct my mother's name if it's wrong on my Voter ID/NID card",
        "I want to know how to correct my date of birth if it's wrong on my Voter ID/NID card",
        "I want to know how to change or correct my permanent address on my Voter ID/NID card",
        "I want to know how to change or correct my present address on my Voter ID/NID card",
        "I want to know how to correct or update any other information on my Voter ID/NID card",
    ],
}


def _format_nid_menu(language):
    lang_key = "bn" if language == "bn" else "en"
    header = _NID_MENU_HEADER[lang_key]
    items = _NID_MENU_ITEMS[lang_key]
    bullets = "\\n\\n".join(f"\\u2022 {item}" for item in items)
    return f"{header}\\n\\n{bullets}"


_NID_TOPIC_PATTERNS = {
    "father_name_correction": re.compile(r"বাবার নাম|father's name|father name", re.IGNORECASE),
    "mother_name_correction": re.compile(r"মায়ের নাম|mother's name|mother name", re.IGNORECASE),
    "name_correction": re.compile(r"নিজের নাম|own name", re.IGNORECASE),
    "dob_correction": re.compile(r"জন্মতারিখ|date of birth|\\bdob\\b", re.IGNORECASE),
    "permanent_address_correction": re.compile(r"স্থায়ী ঠিকানা|permanent address", re.IGNORECASE),
    "present_address_correction": re.compile(r"বর্তমান ঠিকানা|present address", re.IGNORECASE),
    "area_transfer": re.compile(r"স্থানান্তর|voter area|voting area|area transfer|center transfer", re.IGNORECASE),
    "voter_vs_nid": re.compile(r"একই কি না|একই কিনা|same thing", re.IGNORECASE),
    "smart_vs_regular": re.compile(r"বনাম|লেমিনেটেড|laminated|smart card.{0,20}difference|difference.{0,20}smart card", re.IGNORECASE),
    "voter_list": re.compile(r"ভোটার তালিকা|voter list", re.IGNORECASE),
    "expat": re.compile(r"প্রবাসী|বিদেশে অবস্থানরত|expatriate|living abroad", re.IGNORECASE),
    "lost_damaged": re.compile(r"হারিয়ে|ক্ষতিগ্রস্ত|lost or damaged|reissue|duplicate", re.IGNORECASE),
    "forgot_password": re.compile(r"পাসওয়ার্ড ভুলে|forgot.{0,15}password|password.{0,15}forgot", re.IGNORECASE),
    "download": re.compile(r"ডাউনলোড|প্রিন্ট|download|print", re.IGNORECASE),
    "status": re.compile(r"আবেদনের.{0,20}অবস্থা|স্ট্যাটাস|application status", re.IGNORECASE),
    "online_apply": re.compile(r"nidw\\.gov\\.bd|services\\.nidw|অনলাইনে.{0,15}আবেদন|apply online|online.{0,15}apply", re.IGNORECASE),
    "fee": re.compile(r"(?:^|\\s)ফি(?:\\s|$|[।,.?!])|কোনো ফি|\\bfee\\b", re.IGNORECASE),
    "eligibility": re.compile(r"ন্যূনতম বয়স|minimum age", re.IGNORECASE),
    "documents": re.compile(r"নতুন.{0,25}কাগজপত্র|কাগজপত্র.{0,25}নতুন|documents.{0,30}new|new.{0,30}documents", re.IGNORECASE),
    "time": re.compile(r"কতদিন সময়|how long.{0,15}takes|how long.{0,15}get", re.IGNORECASE),
    "process": re.compile(r"সম্পূর্ণ প্রক্রিয়া|complete process", re.IGNORECASE),
    "overview": re.compile(r"(ভোটার আইডি কার্ড|জাতীয় পরিচয়পত্র|\\bnid\\b).{0,15}কী(?!ভাবে)|what is.{0,20}(voter id|nid|national id)", re.IGNORECASE),
    "other_info_correction": re.compile(r"অন্য কোনো তথ্য|other information", re.IGNORECASE),
}

# Narrow/distinctive topics first, broad/generic ones last -- same lesson
# learned from the driving_license pattern-priority bug (where "test"
# stole matches from "expedite" because it was defined earlier in the
# dict and dict-iteration order was used instead of an explicit priority).
_NID_PATTERN_PRIORITY = [
    "father_name_correction",
    "mother_name_correction",
    "name_correction",
    "dob_correction",
    "permanent_address_correction",
    "present_address_correction",
    "area_transfer",
    "voter_vs_nid",
    "smart_vs_regular",
    "voter_list",
    "expat",
    "lost_damaged",
    "forgot_password",
    "download",
    "status",
    "online_apply",
    "fee",
    "eligibility",
    "documents",
    "time",
    "process",
    "overview",
    "other_info_correction",
]

assert set(_NID_PATTERN_PRIORITY) == set(_NID_TOPIC_PATTERNS), (
    "_NID_PATTERN_PRIORITY must list exactly the same keys as _NID_TOPIC_PATTERNS."
)

# The merged NID menu covers topics that query_understanding.py resolves to
# EITHER ["nid_registration"] OR ["nid_correction"] (correction-signal
# queries like "নাম ভুল" get reclassified to nid_correction by that
# module's own disambiguation logic), so this gate accepts both.
_NID_RELEVANT_SERVICE_SETS = (["nid_registration"], ["nid_correction"])


def _is_ambiguous_nid_query(query_analysis):
    if list(query_analysis.likely_services) not in _NID_RELEVANT_SERVICE_SETS:
        return False
    raw_query = query_analysis.raw_query or ""
    for key in _NID_PATTERN_PRIORITY:
        if _NID_TOPIC_PATTERNS[key].search(raw_query):
            return False
    return True


def _prefer_intent('''

src = safe_replace(src, anchor, NEW_BLOCK)

# ---------------------------------------------------------------------------
# Step 3: call site -- new "2e" block, right after the driving_license "2d"
# block, before "# 3. Prefer intent/entity-specific evidence"
# ---------------------------------------------------------------------------

call_anchor = "    # 3. Prefer intent/entity-specific evidence"
call_count = src.count(call_anchor)
if call_count != 1:
    raise SystemExit(
        f"ABORT: expected exactly 1 occurrence of the '# 3. Prefer intent...' "
        f"call-site anchor, found {call_count}. Nothing was changed."
    )

NEW_CALL = '''    if _is_ambiguous_nid_query(query_analysis):
        return {
            "answer": _format_nid_menu(language),
            "grounded": True,
            "confidence": assessment.confidence,
            "citations": [],
            "citation_validation": None,
            "abstained": False,
        }

    # 3. Prefer intent/entity-specific evidence'''

src = safe_replace(src, call_anchor, NEW_CALL)

with open(DIRECT_PY, "w", encoding="utf-8") as f:
    f.write(src)

print("Patched", DIRECT_PY)
print("Done. 23-item NID/Voter ID menu is now live (ambiguous-query display only).")
print("Gap-answers for the 23 topics come in patch 2 -- for now, a matched")
print("topic falls through to the existing retrieval pipeline, same as")
print("driving_license's patch 1 stage.")