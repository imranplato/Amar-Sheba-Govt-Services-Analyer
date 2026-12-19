# -*- coding: utf-8 -*-
import json
from pathlib import Path

PATH = Path("data/processed/kb_chunks_all.json")
BACKUP_PATH = Path("data/processed/kb_chunks_all.backup_before_summary_fix.json")

SUMMARIES = {
  "qa_875621a2de42": {
    "summary_en": "Step-by-step walkthrough of the five-part online application form for a Bangladesh driving license: verifying NID details, entering license type, personal information, address, and uploading required attachments before submitting.",
    "summary_bn": "বাংলাদেশে ড্রাইভিং লাইসেন্স আবেদনের অনলাইন ফর্মের পাঁচটি ধাপের বিস্তারিত নির্দেশনা: এনআইডি যাচাই, লাইসেন্সের তথ্য, ব্যক্তিগত তথ্য, ঠিকানা এবং প্রয়োজনীয় কাগজপত্র সংযুক্ত করে আবেদন জমা দেওয়া।"
  },
  "qa_74570f2b4b9f": {
    "summary_en": "The complete process for correcting a name or other details on an Education Board certificate, covering both stages: submitting the online correction application through your institution's EIIN login, and later retrieving the corrected certificate.",
    "summary_bn": "শিক্ষা বোর্ডের সার্টিফিকেটে নাম বা অন্য তথ্য সংশোধনের সম্পূর্ণ প্রক্রিয়া — প্রতিষ্ঠানের EIIN লগইন দিয়ে অনলাইনে সংশোধনের আবেদন এবং পরে সংশোধিত সনদ সংগ্রহ, এই দুটি ধাপেই যা করতে হবে।"
  },
  "qa_475878b91691": {
    "summary_en": "Key rules and requirements for the e-Passport application form: which ID documents to use based on age, required certificates for special cases (minors, adoption, diplomatic passports), and procedures for lost or re-issued passports.",
    "summary_bn": "ই-পাসপোর্ট আবেদন ফর্ম পূরণের গুরুত্বপূর্ণ নিয়ম ও প্রয়োজনীয়তা — বয়স অনুযায়ী কোন পরিচয়পত্র লাগবে, বিশেষ ক্ষেত্রে প্রয়োজনীয় কাগজপত্র, এবং হারানো বা রি-ইস্যু পাসপোর্টের নিয়ম।"
  },
  "qa_2ebc906bbc0b": {
    "summary_en": "Step-by-step guide to creating and verifying your User Profile on the BRTA Service Portal (BSP): entering NID details, personal information, and current/permanent address before applying for any BRTA service.",
    "summary_bn": "BRTA সেবা পোর্টালে (BSP) ইউজার প্রোফাইল তৈরি ও যাচাইয়ের ধাপে ধাপে নির্দেশনা — এনআইডি তথ্য, ব্যক্তিগত তথ্য এবং ঠিকানা প্রদান, যা কোনো BRTA সেবা নেওয়ার আগে করতে হয়।"
  },
  "qa_2852091c3b60": {
    "summary_en": "Overview of the complete e-Passport application process in four stages: creating an account, filling out the application form, choosing passport options and paying the fee, and submitting the application and tracking its status.",
    "summary_bn": "ই-পাসপোর্ট আবেদনের সম্পূর্ণ প্রক্রিয়ার সারসংক্ষেপ, চারটি ধাপে: অ্যাকাউন্ট তৈরি, আবেদন ফর্ম পূরণ, পাসপোর্ট অপশন ও ফি নির্বাচন, এবং আবেদন জমা দিয়ে অবস্থা যাচাই।"
  },
  "qa_649ba6052f76": {
    "summary_en": "e-Passport fee amounts and delivery timelines for regular, urgent, and super-urgent service, covering both domestic and foreign-mission rates, along with accepted payment methods.",
    "summary_bn": "ই-পাসপোর্টের ফি ও ডেলিভারি সময়সীমা — নিয়মিত, জরুরী ও অতীব জরুরী সেবার জন্য দেশি ও বিদেশি মিশনের ফি এবং গ্রহণযোগ্য পেমেন্ট পদ্ধতি।"
  },
  "qa_ab52dd451056": {
    "summary_en": "The complete process for filing a General Diary (GD) online through the Bangladesh Police system: registering an account with NID and face verification, filling in the GD details, and submitting and tracking the application.",
    "summary_bn": "বাংলাদেশ পুলিশের অনলাইন জিডি সিস্টেমে জিডি করার সম্পূর্ণ প্রক্রিয়া — এনআইডি ও ফেস ভেরিফিকেশন দিয়ে অ্যাকাউন্ট নিবন্ধন, জিডির তথ্য পূরণ, এবং আবেদন জমা দিয়ে ট্র্যাকিং।"
  },
  "qa_83d29a252122": {
    "summary_en": "The complete online process for correcting information on your National ID card: verifying your identity via the NID portal, editing the specific field, paying the correction fee, and submitting documents to collect the corrected card.",
    "summary_bn": "জাতীয় পরিচয়পত্র (এনআইডি) সংশোধনের সম্পূর্ণ অনলাইন প্রক্রিয়া — পরিচয় যাচাই, সংশোধনযোগ্য তথ্য সম্পাদনা, ফি পরিশোধ এবং কাগজপত্র জমা দিয়ে সংশোধিত কার্ড সংগ্রহ।"
  },
  "qa_e38779aabd8a": {
    "summary_en": "The complete process for filing an income tax return online through NBR's e-Return system: creating an account, filling in the return form, calculating and paying tax, and submitting to receive the return certificate.",
    "summary_bn": "এনবিআরের ই-রিটার্ন সিস্টেমে অনলাইনে আয়কর রিটার্ন দাখিলের সম্পূর্ণ প্রক্রিয়া — অ্যাকাউন্ট তৈরি, রিটার্ন ফর্ম পূরণ, কর হিসাব ও পরিশোধ, এবং দাখিল করে সার্টিফিকেট সংগ্রহ।"
  },
  "qa_8f6f81447552": {
    "summary_en": "The complete process for paying land development tax online: registering and verifying your profile with NID, attaching your Khatian to a holding, and paying the tax to receive the Dakhila receipt.",
    "summary_bn": "অনলাইনে ভূমি উন্নয়ন কর পরিশোধের সম্পূর্ণ প্রক্রিয়া — এনআইডি দিয়ে প্রোফাইল নিবন্ধন ও যাচাই, খতিয়ান সংযুক্তি, এবং কর পরিশোধ করে দাখিলা রসিদ সংগ্রহ।"
  },
  "qa_28443c544048": {
    "summary_en": "The complete online application process for a new National ID card: creating an account, filling in personal and family information, providing your address, and completing biometric enrollment to collect the card.",
    "summary_bn": "নতুন জাতীয় পরিচয়পত্রের (এনআইডি) জন্য অনলাইন আবেদনের সম্পূর্ণ প্রক্রিয়া — অ্যাকাউন্ট তৈরি, ব্যক্তিগত ও পরিবারের তথ্য পূরণ, ঠিকানা প্রদান এবং বায়োমেট্রিক এনরোলমেন্ট করে কার্ড সংগ্রহ।"
  },
  "qa_aab1cfece5f9": {
    "summary_en": "Step-by-step instructions for submitting the online name-correction application for an Education Board certificate through your institution's EIIN login, including required documents and the application fee.",
    "summary_bn": "প্রতিষ্ঠানের EIIN লগইন দিয়ে শিক্ষা বোর্ডের সার্টিফিকেট নাম সংশোধনের অনলাইন আবেদন জমা দেওয়ার ধাপে ধাপে নির্দেশনা, প্রয়োজনীয় কাগজপত্র ও আবেদন ফি সহ।"
  },
  "qa_7957c850d4f9": {
    "summary_en": "The complete process for obtaining a driving license in Bangladesh through the BRTA Service Portal: setting up your account and profile, applying for and receiving the learner license, and passing the exam to get the Smart Driving License.",
    "summary_bn": "BRTA সেবা পোর্টালের মাধ্যমে বাংলাদেশে ড্রাইভিং লাইসেন্স পাওয়ার সম্পূর্ণ প্রক্রিয়া — অ্যাকাউন্ট ও প্রোফাইল তৈরি, লার্নার লাইসেন্সের আবেদন, এবং পরীক্ষায় উত্তীর্ণ হয়ে স্মার্ট লাইসেন্স সংগ্রহ।"
  }
}

if not PATH.exists():
    print(f"ERROR: {PATH} not found. Run from the govt-rag project root.")
    raise SystemExit(1)

text = PATH.read_text(encoding="utf-8")
data = json.loads(text)

if not BACKUP_PATH.exists():
    BACKUP_PATH.write_text(text, encoding="utf-8")
    print(f"Backup saved to {BACKUP_PATH}")
else:
    print(f"Backup already exists at {BACKUP_PATH} (not overwritten).")

updated = 0
missing = set(SUMMARIES.keys())
for rec in data:
    if not isinstance(rec, dict):
        continue
    cid = rec.get("chunk_id")
    if cid in SUMMARIES:
        rec["summary_bn"] = SUMMARIES[cid]["summary_bn"]
        rec["summary_en"] = SUMMARIES[cid]["summary_en"]
        updated += 1
        missing.discard(cid)

PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Updated {updated} chunk(s) with summary_bn/summary_en.")
if missing:
    print(f"WARNING: these chunk_ids were not found in the dataset: {missing}")
