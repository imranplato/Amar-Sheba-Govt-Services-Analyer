# -*- coding: utf-8 -*-
"""
Diagnoses why 4 specific English queries got "I couldn't tell which
government service" (service=none, abstained=true) in the live UI,
even though they're clearly NID topics. Prints likely_services for
each, to check whether another service's keyword is also matching
(causing an upstream multi-service ambiguity abstain before our NID
code even runs).
"""

import sys
sys.path.insert(0, ".")

from app.retrieval.query_understanding import analyze_query
from app.generation import direct as D

FAILING_QUERIES = [
    "I want to know how to transfer my voting area or center (when my address changes)",
    "I want to know how to check if my name is on the voter list",
    "I want to know how to apply online (services.nidw.gov.bd)",
    "I want to know the minimum age and eligibility to become a voter",
]

for q in FAILING_QUERIES:
    qa = analyze_query(q)
    gap_topic = D._is_nid_gap_query(qa)
    ambiguous = D._is_ambiguous_nid_query(qa)
    matched_patterns = [
        key for key in D._NID_PATTERN_PRIORITY
        if D._NID_TOPIC_PATTERNS[key].search(qa.raw_query or "")
    ]
    print("=" * 70)
    print(f"QUERY: {q!r}")
    print(f"  likely_services = {list(qa.likely_services)}")
    print(f"  intent          = {getattr(qa, 'intent', 'N/A')}")
    print(f"  matched NID topic patterns = {matched_patterns}")
    print(f"  _is_nid_gap_query()        = {gap_topic!r}")
    print(f"  _is_ambiguous_nid_query()  = {ambiguous}")
print("=" * 70)
print("If likely_services shows MORE than just nid_registration/nid_correction")
print("(e.g. includes online_gd, education_certificate_correction, etc.),")
print("that confirms an upstream multi-service keyword collision is the cause.")