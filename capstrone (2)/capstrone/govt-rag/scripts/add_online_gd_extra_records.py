# -*- coding: utf-8 -*-
"""One-time data migration: adds 2 extra Online GD records to
data/processed/kb_chunks_all.json, filling a gap found in real testing --
"my own car/bike/motorcycle is lost" (distinct from the existing "rented
vehicle lost" and "motorcycle stolen" records) and a general "any item not
specifically listed" fallback covering the universal GD-filing process.

Same sourcing convention as the original 500-question set: tagged
verification_status="provider_asserted", never "verified" -- written in the
same style as the rest of that set, not independently re-verified against a
primary government document for this specific wording.

Safe to run more than once, and purely ADDITIVE: chunks are added by
chunk_id, and the script never modifies or removes anything already in your
dataset.

Usage (from the govt-rag folder):
    python3 scripts/add_online_gd_extra_records.py
"""
import json
from pathlib import Path

KB_PATH = Path(__file__).resolve().parents[1] / "data" / "processed" / "kb_chunks_all.json"

NEW_CHUNKS_JSON = r'''
[
  {
    "chunk_id": "gdqa_extra_4583851e6bb4",
    "parent_document_id": "online_gd_qa_extra::gdqa_extra_4583851e6bb4",
    "version": 1,
    "content_hash": "sha256:133901b3f864f106",
    "service_id": "online_gd",
    "service_name_en": "Online General Diary (GD)",
    "agency": "Bangladesh Police",
    "agency_name_bn": "বাংলাদেশ পুলিশ",
    "topic": "overview",
    "subtopic": "vehicle_lost_or_stolen",
    "content_bn": "প্রথমে নিকটস্থ থানায় সরাসরি গিয়ে বা Online GD অ্যাপ/gd.police.gov.bd-এর মাধ্যমে জিডি করুন। গাড়ি/বাইকের রেজিস্ট্রেশন নম্বর, চেসিস ও ইঞ্জিন নম্বর, রং ও মডেল উল্লেখ করুন -- এই তথ্য ছাড়া GD-র উপযোগিতা কমে যায়। চুরি হলে এটি গুরুতর অপরাধ হিসেবে বিবেচিত হয়, তাই সরাসরি থানায় গিয়ে মামলা করাই ভালো; জরুরি প্রয়োজনে ৯৯৯-এ কল করুন। সম্ভব হলে রেজিস্ট্রেশন সার্টিফিকেট বা ক্রয়ের কাগজপত্রের কপি সঙ্গে রাখুন।",
    "content_en": "First, either go directly to the nearest police station or file a GD through the Online GD app or gd.police.gov.bd. Include the vehicle's registration number, chassis and engine number, color and model -- without these details the GD is far less useful. If it was stolen, this is treated as a serious offence, so going to the station in person to file a case is better; call 999 if it's urgent. Keep a copy of the registration certificate or purchase papers if possible.",
    "language": "bn",
    "_orig_question_bn": "আমার নিজের গাড়ি, বাইক বা মোটরসাইকেল হারিয়ে গেলে বা চুরি হলে কী করব?",
    "_orig_question_en": "My own car, bike or motorcycle is lost or stolen -- what should I do?",
    "source_title": "Extension of the user-supplied Online GD Q&A set, citing gd.police.gov.bd and emergency 999",
    "source_url": "https://gd.police.gov.bd",
    "source_type": "provider_supplied",
    "authority_level": 3,
    "jurisdiction": "national",
    "published_date": null,
    "effective_from": null,
    "effective_to": null,
    "last_verified": null,
    "is_stale": false,
    "superseded_by": null,
    "eligibility": [],
    "required_documents": [],
    "fees": [],
    "processing_time": null,
    "steps": [],
    "exceptions": [],
    "verification_status": "provider_asserted",
    "confidence_notes": "Written to fill a gap found in real testing: the existing 500-question set had 'rented vehicle lost' and 'motorcycle stolen' but not the general case of one's own vehicle being lost. Same style and sourcing convention as the original 500 -- not independently verified against a primary government document for this specific wording, consistent with the rest of that set.",
    "extracted_by": "human",
    "created_at": "2026-10-03T09:51:35.338489+00:00",
    "updated_at": "2026-10-03T09:51:35.338489+00:00"
  },
  {
    "chunk_id": "gdqa_extra_c81fed3a9a1f",
    "parent_document_id": "online_gd_qa_extra::gdqa_extra_c81fed3a9a1f",
    "version": 1,
    "content_hash": "sha256:11d2973614d87e18",
    "service_id": "online_gd",
    "service_name_en": "Online General Diary (GD)",
    "agency": "Bangladesh Police",
    "agency_name_bn": "বাংলাদেশ পুলিশ",
    "topic": "overview",
    "subtopic": "general_lost_item_fallback",
    "content_bn": "যেকোনো হারানো বা চুরি হওয়া জিনিসের জন্যই একই মূল প্রক্রিয়া প্রযোজ্য: Online GD অ্যাপ বা gd.police.gov.bd পোর্টালে গিয়ে নিবন্ধন করুন (NID, সক্রিয় মোবাইল নম্বর ও লাইভ ছবি লাগবে), তারপর নতুন জিডি শুরু করে জিনিসটির বিবরণ (ধরন, ব্র্যান্ড/মডেল, অনুমানিক মূল্য, শনাক্তকারী চিহ্ন বা নম্বর থাকলে), ঘটনার সময় ও স্থান, এবং ঘটনার সংক্ষিপ্ত বিবরণ দিন। চুরি হলে সরাসরি থানায় গিয়ে অভিযোগ বা মামলা করাই ভালো। জমা দেওয়ার পর একটি ট্র্যাকিং নম্বর ও ডিজিটাল কপি পাবেন, যা ভবিষ্যতে প্রমাণ হিসেবে কাজে লাগতে পারে।",
    "content_en": "The same basic process applies to any lost or stolen item, whatever it is: register on the Online GD app or gd.police.gov.bd portal (you'll need your NID, an active mobile number, and a live photo), then start a new GD and give the item's description (type, brand/model, approximate value, any identifying marks or numbers), the time and place of the incident, and a short account of what happened. If it was stolen, going to the station in person to file a complaint or case is better. After submitting, you'll get a tracking number and a digital copy, which may be useful as evidence later.",
    "language": "bn",
    "_orig_question_bn": "GD-র তালিকায় নেই এমন কোনো জিনিস হারালে বা চুরি হলে কী করব?",
    "_orig_question_en": "What should I do if I lose or have stolen an item not specifically listed here?",
    "source_title": "Extension of the user-supplied Online GD Q&A set, citing gd.police.gov.bd and emergency 999",
    "source_url": "https://gd.police.gov.bd",
    "source_type": "provider_supplied",
    "authority_level": 3,
    "jurisdiction": "national",
    "published_date": null,
    "effective_from": null,
    "effective_to": null,
    "last_verified": null,
    "is_stale": false,
    "superseded_by": null,
    "eligibility": [],
    "required_documents": [],
    "fees": [],
    "processing_time": null,
    "steps": [],
    "exceptions": [],
    "verification_status": "provider_asserted",
    "confidence_notes": "Written to fill a gap found in real testing: the existing 500-question set had 'rented vehicle lost' and 'motorcycle stolen' but not the general case of one's own vehicle being lost. Same style and sourcing convention as the original 500 -- not independently verified against a primary government document for this specific wording, consistent with the rest of that set.",
    "extracted_by": "human",
    "created_at": "2026-10-03T09:51:35.338489+00:00",
    "updated_at": "2026-10-03T09:51:35.338489+00:00"
  }
]
'''


def main():
    new_chunks = json.loads(NEW_CHUNKS_JSON)
    chunks = json.loads(KB_PATH.read_text(encoding="utf-8"))
    existing_ids = {c["chunk_id"] for c in chunks}
    added = [c for c in new_chunks if c["chunk_id"] not in existing_ids]
    skipped = len(new_chunks) - len(added)
    chunks.extend(added)
    KB_PATH.write_text(json.dumps(chunks, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Added {len(added)} new chunks (skipped {skipped} already present).")
    print(f"Total chunks in {KB_PATH.name}: {len(chunks)}")


if __name__ == "__main__":
    main()