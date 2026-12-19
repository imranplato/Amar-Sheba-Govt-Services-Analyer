# -*- coding: utf-8 -*-
"""
Diagnostic for NID Patch 2 (_NID_GAP_ANSWERS). Checks:
1. All 23 topics have both bn and en answers, non-empty.
2. A representative query for each topic resolves to the correct
   gap-answer via _is_nid_gap_query (not falling through to the menu).
3. No answer text has leftover raw table formatting (tabs) that should
   have been converted to bullets.
"""

import sys
sys.path.insert(0, ".")

from app.retrieval.query_understanding import analyze_query
from app.generation import direct as D

print("=" * 70)
print("PART 1: structural check -- all 23 topics present, bn/en non-empty")
print("=" * 70)
missing = set(D._NID_PATTERN_PRIORITY) - set(D._NID_GAP_ANSWERS)
extra = set(D._NID_GAP_ANSWERS) - set(D._NID_PATTERN_PRIORITY)
print(f"Missing topics in _NID_GAP_ANSWERS: {missing or 'none'}")
print(f"Extra topics in _NID_GAP_ANSWERS: {extra or 'none'}")

tab_issues = []
for key, langs in D._NID_GAP_ANSWERS.items():
    for lang_key in ("bn", "en"):
        text = langs.get(lang_key, "")
        if not text.strip():
            print(f"[FAIL] {key}/{lang_key} is empty!")
        if "\t" in text:
            tab_issues.append(f"{key}/{lang_key}")
if tab_issues:
    print(f"[WARN] raw tab characters (possible un-converted table) found in: {tab_issues}")
else:
    print("No raw tab characters found -- tables were converted cleanly.")

print()
print("=" * 70)
print("PART 2: representative query per topic -> correct gap-answer returned")
print("=" * 70)

REP_QUERIES = {
    "overview": "ভোটার আইডি কার্ড কী",
    "process": "নতুন ভোটার নিবন্ধনের সম্পূর্ণ প্রক্রিয়া",
    "eligibility": "ভোটার হওয়ার জন্য ন্যূনতম বয়স কত",
    "documents": "নতুন ভোটার নিবন্ধনের জন্য কী কী কাগজপত্র লাগবে",
    "fee": "ভোটার আইডি কার্ড করতে কোনো ফি লাগে কি না",
    "time": "ভোটার আইডি কার্ড পেতে কতদিন সময় লাগে",
    "online_apply": "অনলাইনে আবেদন কীভাবে করব",
    "status": "আমার আবেদনের বর্তমান অবস্থা কীভাবে যাচাই করব",
    "forgot_password": "NID অ্যাকাউন্টের পাসওয়ার্ড ভুলে গেলে কী করব",
    "lost_damaged": "ভোটার আইডি কার্ড হারিয়ে গেলে কী করব",
    "download": "NID কার্ড ডাউনলোড কীভাবে করব",
    "smart_vs_regular": "স্মার্ট কার্ড বনাম সাধারণ লেমিনেটেড কার্ডের পার্থক্য",
    "voter_list": "আমার নাম ভোটার তালিকায় আছে কি না",
    "expat": "প্রবাসী হলে কীভাবে ভোটার নিবন্ধন করব",
    "area_transfer": "ভোটার এলাকা বা কেন্দ্র স্থানান্তর কীভাবে করব",
    "voter_vs_nid": "ভোটার আইডি কার্ড এবং NID একই কি না",
    "name_correction": "নিজের নাম ভুল থাকলে কীভাবে সংশোধন করব",
    "father_name_correction": "বাবার নাম ভুল থাকলে কীভাবে সংশোধন করব",
    "mother_name_correction": "মায়ের নাম ভুল থাকলে কীভাবে সংশোধন করব",
    "dob_correction": "জন্মতারিখ ভুল থাকলে কীভাবে সংশোধন করব",
    "permanent_address_correction": "স্থায়ী ঠিকানা পরিবর্তন কীভাবে করব",
    "present_address_correction": "বর্তমান ঠিকানা পরিবর্তন কীভাবে করব",
    "other_info_correction": "অন্য কোনো তথ্য ভুল থাকলে কীভাবে সংশোধন করব",
}

fail_count = 0
for lang in ("bn", "en"):
    for expected_topic, q in REP_QUERIES.items():
        qa = analyze_query(q)
        topic = D._is_nid_gap_query(qa)
        ok = topic == expected_topic
        if not ok:
            fail_count += 1
            print(f"[FAIL] query={q!r} expected={expected_topic!r} got={topic!r}")
    break  # bn queries already cover all 23; no need to duplicate in en for this pass

print()
print("=" * 70)
print(f"DONE. {fail_count} failing topic-resolution case(s) out of {len(REP_QUERIES)}.")
print("=" * 70)