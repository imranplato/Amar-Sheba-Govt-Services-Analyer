# -*- coding: utf-8 -*-
"""
Merges the detailed step-by-step process (currently split across two
separate records, qa_aab1cfece5f9 and qa_35f553bb170c) into the
overview record qa_74570f2b4b9f, so a "what is the complete process"
question returns the actual numbered steps instead of just the
2-stage summary.

Every word of content comes verbatim from the project's own existing,
already-verified records -- nothing invented, nothing from outside
the dataset. Only qa_74570f2b4b9f's content_en/content_bn are
replaced; qa_aab1cfece5f9 and qa_35f553bb170c are left completely
untouched, so they remain independently retrievable for narrower
questions about just one step.

SAFETY:
  - Backs up data/processed/kb_chunks_all.json before writing
    (kb_chunks_all.pre_merge_backup.json), in addition to whatever
    backup you already made earlier.
  - Only this ONE record's content changes, so the per-chunk
    embedding cache (keyed by chunk_id + content hash) will only
    re-embed this single chunk, not the other 1853.
  - After running this, re-run split_rag_by_sector.py to regenerate
    the rag_datasets/ files so they reflect the merged content too
    (kb_chunks_all.json is the source of truth those are built from).

Run from the govt-rag project root:

    python3 merge_name_correction_steps.py

SAFE and IDEMPOTENT.
"""

import json
import sys
from pathlib import Path

SOURCE_PATH = Path("data/processed/kb_chunks_all.json")
BACKUP_PATH = Path("data/processed/kb_chunks_all.pre_merge_backup.json")
TARGET_ID = "qa_74570f2b4b9f"

NL = chr(10)

# ---------------------------------------------------------------------
# English merged content
# ---------------------------------------------------------------------
EN_INTRO = (
    "Correcting a name or related details on an Education Board "
    "certificate is divided into two main stages:"
)

EN_STAGE1_HEADER = (
    "**Stage 1 — Correction application** (cannot be submitted "
    "directly by the student — must be submitted online to the "
    "Education Board by the educational institution using its EIIN "
    "login):"
)

EN_STAGE1_STEPS = [
    "1. Note: the application must be submitted by the student's own institution",
    "2. Go to the Education Board's website",
    "3. Click on the 'On-line Application' menu",
    "4. Select the 'Name Correction' option",
    "5. Sign in using the institution's EIIN and Password",
    "6. Select the name correction subject from the dropdown list",
    "7. Provide the applicant's exam year, roll number, and registration number, then click the 'Search' button",
    "8. Verify the applicant's information once it is displayed",
    "9. Select the specific information the applicant wants to correct",
    "10. Note: own name and date of birth cannot be corrected together in one application",
    "11. Correctly type the name (Bangla/English) that needs to be corrected",
    "12. Provide the applicant's own mobile number",
    "13. Upload the applicant's photo",
    "14. Select the reason for correction from the dropdown",
    "15. Scan and upload the required documents in PDF format",
    "16. Before submitting, verify that all information and uploaded documents are correct",
    "17. Click the 'Submit' button to complete the application",
    "18. Print and keep a copy of the application form",
    "19. Deposit the prescribed fee at Sonali Bank through Sonali Sheba",
    "20. You can later log in using the Application ID and Password received via SMS to check the current Application Status",
]

EN_STAGE2_HEADER = (
    "**Stage 2 — Certificate/document retrieval** (after Stage 1 "
    "is approved, using the Application ID and password received):"
)

EN_STAGE2_STEPS = [
    "1. Go to the Education Board's website",
    "2. Click on the 'On-line Application' button",
    "3. Log in using the Application ID and Password received via SMS",
    "4. Select the application subject for the type of document you want to retrieve from the dropdown menu",
    "5. Provide the applicant's exam information (roll, registration number, exam year, etc.) and click the Search/View button",
    "6. Provide the applicant's own mobile number",
    "7. Scan and upload the applicant's photo",
    "8. Clearly scan all required supporting documents and upload them in PDF format via the Browse button",
    "9. Before submitting, verify that all uploaded scanned copies are correct and clear",
    "10. If everything is correct, click the 'Submit' button to complete the application",
    "11. After the application is complete, click the 'Print' button to collect a printed copy of the application form",
    "12. Print the Sonali Sheba payment slip and deposit the prescribed fee at any Sonali Bank branch",
    "13. After the application is complete, log in using the ID and Password received via SMS to check the current Application Status",
]

EN_FOOTER = (
    "Note: because the application must go through the institution, "
    "the student's first step is to contact the relevant office at "
    "their educational institution and submit the necessary "
    "supporting documents."
)

NEW_CONTENT_EN = (NL + NL).join([
    EN_INTRO,
    EN_STAGE1_HEADER + NL + NL.join(EN_STAGE1_STEPS),
    EN_STAGE2_HEADER + NL + NL.join(EN_STAGE2_STEPS),
    EN_FOOTER,
])

# ---------------------------------------------------------------------
# Bangla merged content -- every line below is copied verbatim from
# qa_aab1cfece5f9 / qa_35f553bb170c's own content_bn (via
# get_full_steps.py output), not retyped from Unicode escapes, to
# avoid the transcription corruption found in an earlier draft of
# this script (two garbled words in Stage 1, and Stage 2 steps 10-13
# missing entirely). Side-notes after "--" in the source (English
# annotations like "-- Institution-level login (EIIN)...") are
# dropped to match the English steps above, which never carried
# those annotations either -- this mirrors the merge draft already
# approved.
# ---------------------------------------------------------------------
BN_INTRO = (
    "শিক্ষা বোর্ডের সনদে নাম বা সংশ্লিষ্ট তথ্য সংশোধনের প্রক্রিয়াটি "
    "দুটি প্রধান পর্যায়ে বিভক্ত:"
)

BN_STAGE1_HEADER = (
    "**পর্যায় ১ — সংশোধনের আবেদন** (শিক্ষার্থী নিজে সরাসরি করতে "
    "পারেন না — প্রতিষ্ঠানের EIIN লগইন ব্যবহার করে অনলাইনে জমা "
    "দিতে হয়):"
)

BN_STAGE1_STEPS = [
    "1. নিজ প্রতিষ্ঠান থেকে আবেদন করতে হবে",
    "2. শিক্ষা বোর্ডের ওয়েবসাইটে প্রবেশ করুন",
    "3. \"On-line Application\" মেনুতে ক্লিক করুন",
    "4. নাম সংশোধন (Name Correction) অপশন নির্বাচন করুন",
    "5. প্রতিষ্ঠানের EIIN এবং Password দিয়ে Sign In করুন",
    "6. ড্রপডাউন তালিকা থেকে নাম সংশোধন বিষয় নির্বাচন করুন",
    "7. আবেদনকারীর পরীক্ষার বছর, রোল নম্বর ও রেজিস্ট্রেশন নম্বর প্রদান করে Search বাটনে ক্লিক করুন",
    "8. আবেদনকারীর তথ্য প্রদর্শিত হলে তা যাচাই করুন",
    "9. আবেদনকারী যেই তথ্য সংশোধন করতে চায় তা সিলেক্ট করবে",
    "10. নিজের নাম ও জন্ম তারিখ একসাথে সংশোধন সম্ভব নয়",
    "11. সংশোধন করতে হবে এমন নাম (বাংলা/ইংরেজি) সঠিকভাবে লিখুন",
    "12. আবেদনকারীর নিজস্ব মোবাইল নম্বর প্রদান করুন",
    "13. আবেদনকারীর ছবি আপলোড করুন",
    "14. সংশোধনের কারণ ড্রপ ডাউন থেকে সিলেক্ট করুন",
    "15. প্রয়োজনীয় কাগজপত্র স্ক্যান করে PDF আকারে আপলোড করুন",
    "16. সাবমিট করার আগে সব তথ্য ও আপলোড করা কাগজপত্র সঠিক আছে কিনা যাচাই করুন",
    "17. Submit বাটনে ক্লিক করে আবেদন সম্পন্ন করুন",
    "18. আবেদনপত্র Print করে সংরক্ষণ করুন",
    "19. নির্ধারিত ফি Sonali Sheba-এর মাধ্যমে সোনালী ব্যাংকে জমা দিন",
    "20. SMS-এ পাওয়া Application ID ও Password ব্যবহার করে পরে লগইন করে আবেদনের বর্তমান অবস্থা দেখতে পারবেন",
]

BN_STAGE2_HEADER = (
    "**পর্যায় ২ — সনদ/ডকুমেন্ট সংগ্রহ** (পর্যায় ১ অনুমোদিত হওয়ার "
    "পর, প্রাপ্ত Application ID ও পাসওয়ার্ড দিয়ে):"
)

BN_STAGE2_STEPS = [
    "1. শিক্ষা বোর্ডের ওয়েবসাইটে প্রবেশ করুন",
    "2. \"On-line Application\" বাটনে ক্লিক করুন",
    "3. SMS-এ পাওয়া Application ID ও Password দিয়ে log In করুন",
    "4. ড্রপডাউন মেনু থেকে যে ধরনের ডকুমেন্ট উত্তোলনের জন্য আবেদন করবেন, সেই আবেদনের বিষয় নির্বাচন করুন",
    "5. আবেদনকারীর পরীক্ষার তথ্য প্রদান করে সার্চ/দেখুন বাটনে ক্লিক করুন",
    "6. আবেদনকারীর নিজস্ব মোবাইল নম্বর প্রদান করুন",
    "7. আবেদনকারীর ছবি স্ক্যান করে আপলোড করুন",
    "8. প্রয়োজনীয় সকল সংযুক্তি স্পষ্টভাবে স্ক্যান করে PDF ফরম্যাটে Browse বাটনের মাধ্যমে আপলোড করুন",
    "9. সাবমিট করার আগে আপলোড করা সব স্ক্যান কপি সঠিক ও পরিষ্কার হয়েছে কিনা তা যাচাই করুন",
    "10. সবকিছু ঠিক থাকলে Submit বাটনে ক্লিক করে আবেদন সম্পন্ন করুন",
    "11. আবেদন সম্পন্ন হওয়ার পর Print বাটনে ক্লিক করে আবেদনপত্রের একটি প্রিন্ট কপি সংগ্রহ করুন",
    "12. সোনালী সেবা (Sonali Sheba) পেমেন্ট স্লিপ প্রিন্ট করে যেকোনো সোনালী ব্যাংক শাখায় নির্ধারিত ফি জমা দিন",
    "13. আবেদন সম্পন্ন হওয়ার পরে SMS-এ প্রাপ্ত ID ও Password ব্যবহার করে লগইন করে আবেদনের বর্তমান অবস্থা দেখতে পারবেন",
]

BN_FOOTER = (
    "উল্লেখ্য, যেহেতু আবেদনটি প্রতিষ্ঠানের মাধ্যমে করতে হয়, তাই "
    "শিক্ষার্থীর প্রথম কাজ হলো নিজের শিক্ষা প্রতিষ্ঠানের সংশ্লিষ্ট "
    "দপ্তরে যোগাযোগ করা এবং প্রয়োজনীয় প্রমাণক কাগজপত্র জমা দেওয়া।"
)

NEW_CONTENT_BN = (NL + NL).join([
    BN_INTRO,
    BN_STAGE1_HEADER + NL + NL.join(BN_STAGE1_STEPS),
    BN_STAGE2_HEADER + NL + NL.join(BN_STAGE2_STEPS),
    BN_FOOTER,
])


def main():
    if not SOURCE_PATH.exists():
        print(f"ERROR: {SOURCE_PATH} not found. Run this from the "
              f"govt-rag project root (the folder containing 'app/').")
        sys.exit(1)

    records = json.loads(SOURCE_PATH.read_text(encoding="utf-8"))

    target = None
    for rec in records:
        if rec.get("chunk_id") == TARGET_ID:
            target = rec
            break

    if target is None:
        print(f"ERROR: chunk_id {TARGET_ID!r} not found in {SOURCE_PATH}. "
              f"Nothing changed.")
        sys.exit(1)

    marker = "Stage 2"
    if marker in (target.get("content_en") or "") and "20. You can later log in" in (target.get("content_en") or ""):
        print("Already applied: the merged step-by-step content is "
              "already present. No changes made.")
        sys.exit(0)

    # Backup before writing
    BACKUP_PATH.write_text(
        json.dumps(records, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    target["content_en"] = NEW_CONTENT_EN
    target["content_bn"] = NEW_CONTENT_BN
    if "version" in target and isinstance(target["version"], int):
        target["version"] += 1

    SOURCE_PATH.write_text(
        json.dumps(records, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print(f"Success: merged step-by-step content into {TARGET_ID} in "
          f"{SOURCE_PATH}.")
    print(f"Backup of the pre-merge file saved to {BACKUP_PATH}.")
    print()
    print("IMPORTANT: now re-run split_rag_by_sector.py so "
          "rag_datasets/education_certificate_rag.json reflects this "
          "change too.")


if __name__ == "__main__":
    main()
