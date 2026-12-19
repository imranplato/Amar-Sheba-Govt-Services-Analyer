# -*- coding: utf-8 -*-
"""
Quick diagnostic for NID menu Patch 1 -- run this BEFORE testing in the
live UI. It calls the pipeline functions directly (no server needed),
so it's faster to spot routing bugs with.
"""

import sys
sys.path.insert(0, ".")

from app.retrieval.query_understanding import analyze_query
from app.generation import direct as D

VAGUE_QUERIES = [
    ("ভোটার আইডি কার্ড", "bn"),
    ("NID", "en"),
    ("ভোটার", "bn"),
    ("voter id card", "en"),
]

SPECIFIC_QUERIES = [
    ("বাবার নাম ভুল থাকলে কীভাবে সংশোধন করব", "father_name_correction"),
    ("মায়ের নাম ভুল থাকলে কীভাবে সংশোধন করব", "mother_name_correction"),
    ("নিজের নাম ভুল থাকলে কীভাবে সংশোধন করব", "name_correction"),
    ("জন্মতারিখ ভুল থাকলে কীভাবে সংশোধন করব", "dob_correction"),
    ("স্থায়ী ঠিকানা পরিবর্তন কীভাবে করব", "permanent_address_correction"),
    ("বর্তমান ঠিকানা পরিবর্তন কীভাবে করব", "present_address_correction"),
    ("ভোটার এলাকা বা কেন্দ্র স্থানান্তর কীভাবে করব", "area_transfer"),
    ("ভোটার আইডি কার্ড এবং NID একই কি না", "voter_vs_nid"),
    ("স্মার্ট কার্ড বনাম সাধারণ লেমিনেটেড কার্ডের পার্থক্য", "smart_vs_regular"),
    ("আমার নাম ভোটার তালিকায় আছে কি না", "voter_list"),
    ("প্রবাসী হলে কীভাবে ভোটার নিবন্ধন করব", "expat"),
    ("ভোটার আইডি কার্ড হারিয়ে গেলে কী করব", "lost_damaged"),
    ("NID অ্যাকাউন্টের পাসওয়ার্ড ভুলে গেলে কী করব", "forgot_password"),
    ("NID কার্ড ডাউনলোড কীভাবে করব", "download"),
    ("আমার আবেদনের বর্তমান অবস্থা কীভাবে যাচাই করব", "status"),
    ("অনলাইনে আবেদন কীভাবে করব", "online_apply"),
    ("ভোটার আইডি কার্ড করতে কোনো ফি লাগে কি না", "fee"),
    ("ভোটার হওয়ার জন্য ন্যূনতম বয়স কত", "eligibility"),
    ("নতুন ভোটার নিবন্ধনের জন্য কী কী কাগজপত্র লাগবে", "documents"),
    ("ভোটার আইডি কার্ড পেতে কতদিন সময় লাগে", "time"),
    ("নতুন ভোটার নিবন্ধনের সম্পূর্ণ প্রক্রিয়া", "process"),
    ("ভোটার আইডি কার্ড কী", "overview"),
    ("অন্য কোনো তথ্য ভুল থাকলে কীভাবে সংশোধন করব", "other_info_correction"),
    # English versions of a few tricky ones
    ("father's name is wrong, how do I correct it", "father_name_correction"),
    ("what is a voter id card", "overview"),
    ("how to apply online for nid", "online_apply"),
]

print("=" * 70)
print("PART 1: vague queries -- should ALL be detected as ambiguous")
print("=" * 70)
for q, lang in VAGUE_QUERIES:
    qa = analyze_query(q)
    is_ambiguous = D._is_ambiguous_nid_query(qa)
    status = "OK (menu will show)" if is_ambiguous else "FAIL (menu will NOT show)"
    print(f"[{status}] query={q!r} likely_services={list(qa.likely_services)}")

print()
print("=" * 70)
print("PART 2: specific queries -- should ALL be NOT ambiguous (pattern matched)")
print("=" * 70)
fail_count = 0
for q, expected_topic in SPECIFIC_QUERIES:
    qa = analyze_query(q)
    is_ambiguous = D._is_ambiguous_nid_query(qa)
    matched_topics = [
        key for key in D._NID_PATTERN_PRIORITY
        if D._NID_TOPIC_PATTERNS[key].search(qa.raw_query or "")
    ]
    winner = matched_topics[0] if matched_topics else None
    ok = (not is_ambiguous) and (winner == expected_topic)
    if not ok:
        fail_count += 1
    status = "OK" if ok else "FAIL"
    print(
        f"[{status}] query={q!r}\n"
        f"    likely_services={list(qa.likely_services)} "
        f"expected_topic={expected_topic!r} winner={winner!r} "
        f"all_matches={matched_topics} is_ambiguous={is_ambiguous}"
    )

print()
print("=" * 70)
print(f"DONE. {fail_count} failing specific-query case(s) out of {len(SPECIFIC_QUERIES)}.")
print("=" * 70)