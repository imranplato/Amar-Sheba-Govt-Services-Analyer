# -*- coding: utf-8 -*-
import io
import json
import hashlib
import shutil
from datetime import datetime, timezone

KB_PATH = "data/processed/kb_chunks_all.json"


def make_chunk(chunk_id, level_code, orig_q_bn, orig_q_en, content_bn, content_en):
    h = hashlib.sha256(content_en.encode("utf-8")).hexdigest()[:16]
    now = datetime.now(timezone.utc).isoformat()
    return {
        "chunk_id": chunk_id,
        "parent_document_id": "education_cert_qa_300::collection_" + level_code,
        "version": 1,
        "content_hash": "sha256:" + h,
        "service_id": "education_certificate_correction",
        "service_name_en": "Education Certificate (PSC/JSC/SSC/HSC)",
        "agency": "Education Boards / DPE",
        "agency_name_bn": "শিক্ষা বোর্ড / প্রাথমিক শিক্ষা অধিদপ্তর",
        "topic": "overview",
        "subtopic": "collection",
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
            "set had no dedicated 'how do I collect my corrected certificate' "
            "answer for this exam level, so collection questions were "
            "falling back to an unrelated record (e.g. duplicate-certificate "
            "process). Written by the project owner in the same style and "
            "confidence level as the rest of this source set -- "
            "provider_asserted, not independently re-verified against a "
            "primary source."
        ),
        "extracted_by": "human",
        "created_at": now,
        "updated_at": now,
    }


NEW_CHUNKS = [
    make_chunk(
        "eduqa_collection_psc",
        "psc",
        "সংশোধিত PSC সার্টিফিকেট কীভাবে সংগ্রহ করব?",
        "How do I collect my corrected PSC certificate after applying for correction?",
        "সংশোধিত PSC সার্টিফিকেট সংগ্রহ করতে হলে প্রথমে সংশ্লিষ্ট প্রাথমিক বিদ্যালয় বা উপজেলা/থানা শিক্ষা অফিসে যোগাযোগ করে প্রযোজ্য সংশোধন প্রক্রিয়া নিশ্চিত করতে হবে।\n"
        "সংশ্লিষ্ট কর্তৃপক্ষের নির্দেশনা অনুযায়ী প্রয়োজনীয় আবেদন ও সহায়ক কাগজপত্র জমা দিয়ে আবেদনের অবস্থা পরীক্ষা করে কর্তৃপক্ষের সিদ্ধান্তের জন্য অপেক্ষা করতে হবে।\n"
        "সংশোধন অনুমোদিত হলে ফি ও সার্টিফিকেট সংগ্রহ সম্পর্কে কর্তৃপক্ষের নির্দেশনা অনুসরণ করে নির্ধারিত অফিস বা প্রতিষ্ঠান থেকে সংশোধিত সার্টিফিকেট সংগ্রহ করতে হবে।\n"
        "SMS বা কোনো বিজ্ঞপ্তি না পেলে আবেদনের অবস্থা ও পরবর্তী পদক্ষেপ জানতে সংশ্লিষ্ট কর্তৃপক্ষের সাথে যোগাযোগ করুন।\n"
        "মনে রাখবেন: দায়িত্বশীল অফিস, বিজ্ঞপ্তি প্রক্রিয়া, ফি এবং সংগ্রহের প্রক্রিয়া সংশ্লিষ্ট কর্তৃপক্ষের কাছ থেকে যাচাই করে নিতে হবে।",
        "To collect your corrected PSC certificate, first contact the relevant primary school or Upazila/Thana Education Office to confirm the applicable certificate correction procedure.\n"
        "Submit the required application and supporting documents according to the responsible authority's instructions, then check your application status and wait for the authority's decision.\n"
        "If the correction is approved, follow the instructions provided by the authority regarding any applicable fee and certificate collection, and collect the corrected certificate from the designated office or institution as instructed.\n"
        "If you have not received an SMS or notification, contact the responsible authority to confirm your application status and the next steps.\n"
        "Note: the responsible office, notification process, fees, and collection procedure must be confirmed with the relevant authority.",
    ),
    make_chunk(
        "eduqa_collection_jsc",
        "jsc",
        "সংশোধিত JSC সার্টিফিকেট কীভাবে সংগ্রহ করব?",
        "How do I collect my corrected JSC certificate after applying for correction?",
        "সংশোধিত JSC সার্টিফিকেট সংগ্রহ করতে হলে প্রথমে সংশ্লিষ্ট শিক্ষা বোর্ড বা আপনার শিক্ষা প্রতিষ্ঠানে যোগাযোগ করে JSC সার্টিফিকেট সংশোধনের প্রক্রিয়া নিশ্চিত করতে হবে।\n"
        "বোর্ডের নির্দেশনা অনুযায়ী প্রয়োজনীয় আবেদন ও সহায়ক কাগজপত্র জমা দিয়ে আবেদনের অবস্থা পরীক্ষা করে বোর্ডের সিদ্ধান্তের জন্য অপেক্ষা করতে হবে।\n"
        "সংশোধন অনুমোদিত হলে ফি ও সংশোধিত সার্টিফিকেট সংগ্রহ সম্পর্কে বোর্ডের নির্দেশনা অনুসরণ করে নির্ধারিত অফিস বা প্রতিষ্ঠান থেকে তা সংগ্রহ করতে হবে।\n"
        "SMS বা কোনো বিজ্ঞপ্তি না পেলে আবেদনের অবস্থা ও পরবর্তী পদক্ষেপ জানতে সংশ্লিষ্ট শিক্ষা বোর্ডের সাথে যোগাযোগ করুন।\n"
        "(PSC/JSC পরীক্ষা পদ্ধতিতে নীতিগত পরিবর্তন এসেছে; এই সেবা বর্তমানে কোন অফিস দিচ্ছে তা সর্বশেষ সরকারি বিজ্ঞপ্তি থেকে নিশ্চিত করুন।) মনে রাখবেন: বর্তমান প্রক্রিয়া, ফি, বিজ্ঞপ্তি এবং সংগ্রহের ব্যবস্থা সংশ্লিষ্ট শিক্ষা বোর্ড থেকে যাচাই করে নিতে হবে।",
        "To collect your corrected JSC certificate, first contact the relevant education board or your educational institution to confirm the procedure for correcting your JSC certificate.\n"
        "Submit the required application and supporting documents according to the board's instructions, then check your application status and wait for the board's decision.\n"
        "If the correction is approved, follow the board's instructions regarding any applicable fee and collection of the corrected certificate, and collect it from the designated office or institution as instructed.\n"
        "If you have not received an SMS or notification, contact the relevant education board to confirm your application status and the next steps.\n"
        "(The PSC/JSC examination system has undergone policy changes; confirm from the latest government notice which office currently provides this service.) Note: the current procedure, fees, notifications, and collection arrangements should be verified with the relevant education board.",
    ),
    make_chunk(
        "eduqa_collection_ssc",
        "ssc",
        "সংশোধিত SSC সার্টিফিকেট কীভাবে সংগ্রহ করব?",
        "How do I collect my corrected SSC certificate after applying for correction?",
        "সংশোধিত SSC সার্টিফিকেট সংগ্রহ করতে হলে আপনার শিক্ষা বোর্ডের নির্ধারিত প্রক্রিয়ার মাধ্যমে সার্টিফিকেট সংশোধনের আবেদন জমা দিতে হবে।\n"
        "আবেদনের অবস্থা পরীক্ষা করে বোর্ডের সিদ্ধান্তের জন্য অপেক্ষা করুন।\n"
        "সংশোধন অনুমোদিত হলে বোর্ডের নির্দেশনা অনুসরণ করে সংশোধিত সার্টিফিকেটের জন্য আবেদন বা তা সংগ্রহ করুন, এবং বোর্ড নির্ধারিত পদ্ধতিতে প্রয়োজনীয় ফি পরিশোধ করুন।\n"
        "নির্ধারিত স্থান থেকে নির্দেশনা অনুযায়ী সংশোধিত সার্টিফিকেট সংগ্রহ করুন।\n"
        "SMS না পেলে অফিসিয়াল শিক্ষা বোর্ড পোর্টালের মাধ্যমে আবেদনের অবস্থা যাচাই করুন বা দিকনির্দেশনার জন্য বোর্ড বা আপনার শিক্ষা প্রতিষ্ঠানে যোগাযোগ করুন।\n"
        "মনে রাখবেন: সঠিক বিজ্ঞপ্তি প্রক্রিয়া, ফি এবং সংগ্রহের পদ্ধতি শিক্ষা বোর্ড ভেদে ভিন্ন হতে পারে -- আপনার সংশ্লিষ্ট বোর্ডের কাছ থেকে বর্তমান নির্দেশনা যাচাই করে নিন।",
        "To collect your corrected SSC certificate, submit your certificate correction application through the required procedure of your education board.\n"
        "Check your application status and wait for the board's decision.\n"
        "After the correction is approved, follow the board's instructions to apply for or collect the corrected certificate, and pay any applicable fee using the payment method specified by the board.\n"
        "Collect the corrected certificate from the designated place as instructed.\n"
        "If you have not received an SMS, check your application status through the official education board portal or contact the board or your educational institution for guidance.\n"
        "Note: the exact notification process, fees, and collection procedure may vary by education board -- confirm the current instructions with your relevant board.",
    ),
    make_chunk(
        "eduqa_collection_hsc",
        "hsc",
        "সংশোধিত HSC সার্টিফিকেট কীভাবে সংগ্রহ করব?",
        "How do I collect my corrected HSC certificate after applying for correction?",
        "সংশোধিত HSC সার্টিফিকেট সংগ্রহ করতে হলে সংশোধনের আবেদন জমা দেওয়ার পর সংশ্লিষ্ট শিক্ষা বোর্ডের সিদ্ধান্তের জন্য অপেক্ষা করুন এবং বোর্ডের পক্ষ থেকে আবেদনের অবস্থা ও কোনো SMS বিজ্ঞপ্তি আছে কিনা পরীক্ষা করুন।\n"
        "আবেদন অনুমোদিত হলে প্রয়োজনীয় ফি পরিশোধ ও সংশোধিত সার্টিফিকেট সংগ্রহ সম্পর্কে বোর্ডের নির্দেশনা অনুসরণ করুন। বোর্ডের বিজ্ঞপ্তি বা নির্দেশনা পাওয়ার আগে অনুমোদন, পেমেন্ট বা সার্টিফিকেট সংগ্রহ এগিয়ে নেওয়া যাবে বলে ধরে নেবেন না।\n"
        "SMS না পেলে আবেদনের অবস্থা ও পরবর্তী পদক্ষেপ নিশ্চিত করতে আপনার সংশ্লিষ্ট শিক্ষা বোর্ডের সাথে যোগাযোগ করুন বা অফিসিয়াল আবেদন পোর্টাল পরীক্ষা করুন।\n"
        "মনে রাখবেন: সঠিক প্রক্রিয়া, SMS বিজ্ঞপ্তি, ফি এবং সংগ্রহের ব্যবস্থা শিক্ষা বোর্ড ভেদে ভিন্ন হতে পারে।",
        "To collect your corrected HSC certificate, after submitting your correction application, wait for the relevant education board's decision and check your application status and any SMS notifications from the board.\n"
        "If your application is approved, follow the board's instructions regarding any required fee payment and collection of the corrected certificate. Do not assume that approval, payment, or certificate collection can proceed before the board's notification or instructions.\n"
        "If you have not received an SMS, contact your relevant education board or check the official application portal to confirm your application status and the next steps.\n"
        "Note: the exact process, SMS notification, fees, and collection arrangements may vary by education board.",
    ),
]


def main():
    shutil.copyfile(KB_PATH, KB_PATH + ".backup_before_collection_records.json")

    with io.open(KB_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    chunks = data if isinstance(data, list) else data.get("chunks")
    if chunks is None:
        raise SystemExit(
            "Could not find the chunk list in the JSON file's top-level "
            "structure -- expected either a bare list or an object with a "
            "'chunks' key. Stopping without writing anything."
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

    print("Added", added, "new collection records to", KB_PATH)
    print("Backup saved as:", KB_PATH + ".backup_before_collection_records.json")


if __name__ == "__main__":
    main()