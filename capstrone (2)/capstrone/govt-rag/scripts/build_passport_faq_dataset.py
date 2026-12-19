# -*- coding: utf-8 -*-
"""Builds data/passport_faq/passport_faq_100.json -- the 100 Passport FAQ questions,
the owner's English + Bangla answers, and intent specs (same DSL as the NID,
driving-license, Online GD, Education and Income Tax builders; concepts in
app/retrieval/passport_lexicon.py).

Inputs (from the project owner, verbatim):
  data/passport_faq/questions.json   (scripts/build_passport_question_bank.py)
  data/passport_faq/answers.json     (scripts/parse_passport_answers.py)

Answers are never rewritten; a bold heading with the question is added on top.
The fee questions (Q41-Q49) and delivery-time questions (Q38-Q40) are also picked by
page count / validity / inside-or-abroad / applicant category and delivery category
in app/retrieval/passport_faq.py -- the specs below are for everything else.

    python scripts/build_passport_question_bank.py && python scripts/parse_passport_answers.py \
      && python scripts/build_passport_faq_dataset.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.retrieval.passport_lexicon import CONCEPT_KIND  # noqa: E402

PP = ROOT / "data" / "passport_faq"
OUT = PP / "passport_faq_100.json"

C = "PASSPORT APPLY FORM ONLINE"          # common context
FEE_CTX = "PASSPORT FEE PAGES VALIDITY REGULAR URGENT SUPER_URGENT BANGLADESH INSIDE_BD DELIVERY NEW"

# id: (intent, required ("A|B; C" = (A or B) and C), optional, [alt en], [alt bn], [alt banglish], forbid)
SPEC = {
    # ---- Segment 1: application basics & online account ---------------------------------
    1: ("application_steps", "STEPS|HOW|MAKE|APPLY|NEW", C + " FIVE NEW MAKE BANGLADESH",
        ["What is the process of applying for an e-Passport?", "How do I get a new passport?"], ["নতুন পাসপোর্ট করার নিয়ম কী?", "পাসপোর্ট কীভাবে করতে হয়?"],
        ["notun passport kivabe korbo?", "passport korar niyom ki?"]),
    2: ("paper_form", "PAPER", C + " CAN WRITE",
        ["Is there a paper application form for e-Passport?"], ["ই-পাসপোর্ট ফরম কি হাতে লিখে পূরণ করা যায়?"], ["passport form ki kagoje puron kora jay?"]),
    3: ("first_step_online", "FIRST_STEP", C + " WHAT_DO",
        ["How do I start an online e-Passport application?"], ["ই-পাসপোর্ট আবেদন কোথা থেকে শুরু করব?"], ["online e passport abedon kivabe shuru korbo?"]),
    4: ("why_from_bangladesh", "FROM_BD", C + " WHY ABROAD INSIDE_BD",
        ["Why is there a question about applying from Bangladesh?"], ["বাংলাদেশ থেকে আবেদন করছি কিনা কেন জানতে চায়?"], ["bangladesh theke apply korchi kina keno jiggesh kore?"]),
    5: ("regional_office_decided", "REGIONAL_OFFICE|OFFICE; DECIDE", C + " DISTRICT PRESENT ADDRESS HOW",
        ["How is the passport office chosen for my application?"], ["আমার পাসপোর্ট অফিস কীভাবে ঠিক হয়?"], ["amar passport office kivabe nirdharon hoy?"]),
    6: ("why_email", "EMAIL", C + " WHY NEED ACCOUNT",
        ["Is email needed for passport application?"], ["পাসপোর্ট আবেদনে ইমেইল লাগে কেন?"], ["passport abedon e email keno lage?"], "ACTIVATION NOT_RECEIVED LOGIN"),
    7: ("account_creation_info", "ACCOUNT; INFO|DOCUMENTS|MAKE|NEED|HOW|WHICH", C + " EMAIL PASSWORD NAME HOW",
        ["How do I create an e-Passport account?"], ["ই-পাসপোর্ট অ্যাকাউন্ট খুলতে কী লাগে?"], ["e passport account khulte ki lage?"], "ACTIVATION LOGIN"),
    8: ("password_rules", "PASSWORD", C + " ACCOUNT STEPS INFO",
        ["What kind of password do I need for the e-Passport account?"], ["পাসওয়ার্ড কেমন হতে হবে?"], ["passport account er password kemon hobe?"]),
    9: ("activate_account", "ACTIVATION", C + " ACCOUNT EMAIL HOW",
        ["How to verify my e-Passport account?"], ["অ্যাকাউন্ট সক্রিয় করার নিয়ম কী?"], ["account active korbo kivabe?"], "NOT_RECEIVED"),
    10: ("activation_email_not_received", "ACTIVATION|EMAIL; NOT_RECEIVED", C + " ACCOUNT WHAT_DO",
         ["I did not get the activation email"], ["অ্যাক্টিভেশন মেইল আসেনি, কী করব?"], ["activation email ashe nai ki korbo?"]),
    11: ("login_portal", "LOGIN", C + " EMAIL PASSWORD HOW ACCOUNT",
         ["How to sign in to the e-Passport website?"], ["ই-পাসপোর্ট পোর্টালে লগইন করব কীভাবে?"], ["e passport portal e login korbo kivabe?"]),
    # ---- Segment 2: passport type, personal information & address --------------------------
    12: ("passport_types", "TYPES_PP|ORDINARY_OFFICIAL", C + " WHICH",
         ["Which passport types are available?"], ["কোন ধরনের পাসপোর্ট নেওয়া যায়?"], ["kon kon dhoroner passport ache?"]),
    13: ("diplomatic_passport", "DIPLOMATIC", C + " WHERE",
         ["How do I get a diplomatic passport?"], ["কূটনৈতিক পাসপোর্ট কোথায় আবেদন করব?"], ["kutnoitik passport kothay apply korbo?"]),
    14: ("personal_information", "PERSONAL_INFO", C + " INFO WHICH",
         ["What personal details does the passport form ask for?"], ["পাসপোর্ট ফরমে ব্যক্তিগত তথ্য কী কী দিতে হয়?"], ["passport form e bektigoto tottho ki ki dite hoy?"]),
    15: ("address_details", "ADDRESS; INFO|WHICH|NEED|DOCUMENTS|WRITE", C + " PERMANENT PRESENT DISTRICT",
         ["What address do I need to give in the passport form?"], ["পাসপোর্ট ফরমে কোন কোন ঠিকানা দিতে হয়?"], ["passport e thikana ki ki dite hoy?"], "ABROAD"),
    16: ("change_permanent_district", "ADDRESS|DISTRICT|PERMANENT; CHANGE|CORRECTION", C + " PERMANENT DISTRICT POLICE_CLEARANCE CAN",
         ["Can I change my permanent district in the passport application?"], ["পাসপোর্টে স্থায়ী ঠিকানার জেলা বদলানো যাবে?"], ["passport e sthayi thikanar jela change kora jabe?"]),
    17: ("address_jurisdiction_mismatch", "JURISDICTION", C + " ADDRESS OFFICE REGIONAL_OFFICE WHAT_DO REFUND PRESENT",
         ["My address is outside the passport office area"], ["ঠিকানা অফিসের এখতিয়ারের বাইরে হলে কী হবে?"], ["amar thikana office er ekhtiyar e na mille ki hobe?"]),
    18: ("enrol_different_office", "DIFFERENT_OFFICE", C + " OFFICE REGIONAL_OFFICE ENROL CAN CHANGE",
         ["Can I go to another passport office for enrolment?"], ["অন্য পাসপোর্ট অফিসে কি এনরোলমেন্ট করা যাবে?"], ["onno passport office e ki enrol kora jabe?"]),
    19: ("which_office_submit", "OFFICE|REGIONAL_OFFICE; WHICH|WHERE|SUBMIT", C + " PRESENT ADDRESS ABROAD SUBMIT",
         ["Where should I submit my passport application?"], ["পাসপোর্টের আবেদন কোন অফিসে জমা দেব?"], ["passport er abedon kon office e joma dibo?"], "DECIDE DIFFERENT_OFFICE"),
    20: ("abroad_permanent_address", "ABROAD; ADDRESS", C + " PERMANENT WRITE",
         ["Which permanent address to give when applying from abroad?"], ["বিদেশ থেকে আবেদন করলে স্থায়ী ঠিকানা কী দেব?"], ["bidesh theke apply korle sthayi thikana ki dibo?"]),
    # ---- Segment 3: ID documents, family information & emergency contact -----------------------
    21: ("id_documents_section", "ID_SECTION", C + " NID PREVIOUS_PASSPORT INFO WHICH ID_DOC",
         ["What goes in the ID documents part of the form?"], ["আইডি ডকুমেন্ট অংশে কী দিতে হয়?"], ["id document section e ki dite hoy?"]),
    22: ("nid_data_not_found", "NID_NOT_FOUND", C + " NID DEFINITION WHAT_DO",
         ["My NID is not found in the passport application"], ["NID সিস্টেমে তথ্য পাওয়া যায়নি মানে কী?"], ["data not found in nid system mane ki?"]),
    23: ("hide_previous_passport", "PREVIOUS_PASSPORT|OLD; HIDE", C + " WHAT_DO REFUND",
         ["What if I don't disclose my old passport?"], ["আগের পাসপোর্টের তথ্য গোপন করলে কী হয়?"], ["ager passport er tottho gopon korle ki hobe?"]),
    24: ("data_comparison_table", "DATA_COMPARISON", C + " DEFINITION NID BRC PREVIOUS_PASSPORT JURISDICTION",
         ["What is the data comparison in the e-Passport form?"], ["ডাটা কম্পারিজন টেবিল কী?"], ["data comparison table ki?"]),
    25: ("parents_information", "PARENTS; INFO|WHICH|NEED|DOCUMENTS", C + " NAME",
         ["What details of parents are needed in the passport form?"], ["পাসপোর্ট ফরমে বাবা-মার কী তথ্য দিতে হয়?"], ["passport form e baba mar ki tottho lagbe?"], "UNKNOWN CORRECTION NID"),
    26: ("parents_nid_mandatory", "PARENTS; NID", C + " MANDATORY NEED UNDER_18 NO_NID",
         ["Do I need my father's NID for passport?"], ["বাবা-মায়ের এনআইডি নম্বর কি দিতে হবে?"], ["baba mar nid number ki dite hobe?"], "CORRECTION NAME"),
    27: ("parents_unknown", "PARENTS; UNKNOWN", C + " CAN",
         ["Can I apply if I don't know my father's details?"], ["বাবার তথ্য জানা না থাকলে কি পাসপোর্ট করা যাবে?"], ["babar tottho jana nai, passport korte parbo?"]),
    28: ("legal_guardian_when", "GUARDIAN", C + " WHEN ADD CAN",
         ["When is a legal guardian added in the passport form?"], ["পাসপোর্টে আইনি অভিভাবক কখন যোগ করা যায়?"], ["passport e legal guardian kokhon add kora jay?"], "DOCUMENTS ADOPTION"),
    29: ("adoption_guardianship_document", "ADOPTION|GUARDIAN; DOCUMENTS|NEED", C,
         ["What paper do I need for an adopted child's passport?"], ["দত্তক সন্তানের পাসপোর্টে কী কাগজ লাগে?"], ["dottok sontaner passport e ki kagoj lagbe?"]),
    30: ("spouse_information", "SPOUSE; INFO|WHICH|NEED", C + " MARITAL MARRIAGE_CERT",
         ["What spouse details are needed in the passport form?"], ["ফরমে স্বামী/স্ত্রীর কী তথ্য দিতে হয়?"], ["passport form e bou er ki tottho dite hoy?"], "CORRECTION"),
    31: ("emergency_contact_details", "EMERGENCY; INFO|WHICH|NEED|DOCUMENTS", C,
         ["What emergency contact information is required?"], ["জরুরি যোগাযোগের জন্য কী তথ্য লাগে?"], ["joruri jogajog er ki tottho lagbe?"]),
    32: ("emergency_contact_location", "EMERGENCY; PRINT_PLACE|WHERE", C + " PAGES",
         ["On which page is the emergency contact printed?"], ["জরুরি যোগাযোগের তথ্য পাসপোর্টে কোথায় ছাপা হয়?"], ["emergency contact passport er kothay thake?"]),
    # ---- Segment 4: pages, validity & delivery time ------------------------------------------------
    33: ("page_options", "PAGES", "PASSPORT HOW_MANY P48 P64 WHICH BANGLADESH CAN",
         ["How many pages does an e-Passport have?"], ["পাসপোর্ট কত পাতার হয়?"], ["passport koto page er hoy?"], "FEE UNDER_18"),
    34: ("validity_options", "VALIDITY|Y5|Y10", "PASSPORT HOW_MANY Y5 Y10 WHICH BANGLADESH",
         ["How many years is an e-Passport valid?"], ["পাসপোর্টের মেয়াদ কত বছর?"], ["passport er meyad koto bochor?"], "FEE UNDER_18 REISSUE CHILD"),
    35: ("under_18_pages_validity", "UNDER_18|AGE|CHILD; PAGES|VALIDITY|Y5|Y10|P48|P64", "PASSPORT HOW_MANY",
         ["Passport validity for a minor"], ["শিশুর পাসপোর্টের মেয়াদ কত বছর?"], ["18 bochorer kom boyoshi der passport koto bochorer?"]),
    36: ("correct_after_online_submit", "AFTER_SUBMIT; CORRECTION|MISTAKE|CHANGE", C + " CORRECTION MISTAKE CAN WHAT_DO",
         ["I made a mistake after submitting the e-Passport form"], ["অনলাইনে জমা দেওয়ার পর ভুল ধরা পড়লে কী করব?"], ["passport er application submit korar por vul dhorte perechi"]),
    37: ("delivery_types", "DELIVERY|REGULAR|URGENT|SUPER_URGENT; WHICH|TYPES_PP|HOW_MANY", "PASSPORT REGULAR URGENT SUPER_URGENT VAT",
         ["What are the passport delivery options?"], ["পাসপোর্ট ডেলিভারির কয় ধরনের অপশন আছে?"], ["passport delivery koto dhoroner?"], "TIME FEE"),
    38: ("regular_delivery_time", "REGULAR; TIME", FEE_CTX + " ENROL", ["How many days for normal passport delivery?"], ["নিয়মিত পাসপোর্ট পেতে কত দিন লাগে?"],
         ["regular passport koto dine pabo?"]),
    39: ("urgent_delivery_time", "URGENT; TIME", FEE_CTX + " ENROL", ["How fast is express passport delivery?"], ["জরুরি পাসপোর্ট কত দিনে পাওয়া যায়?"],
         ["joruri passport koto dine pabo?"]),
    40: ("super_urgent_delivery_time", "SUPER_URGENT; TIME", FEE_CTX + " ENROL", ["Super express passport delivery time"], ["অতি জরুরি পাসপোর্ট কত দিনে পাব?"],
         ["atibo joruri passport koto dine pabo?"]),
    # ---- Segment 5: fees & payment ------------------------------------------------------------------
    41: ("fee_48_5", "FEE; P48; Y5", FEE_CTX, ["48 page 5 year passport price"], ["৪৮ পৃষ্ঠা ৫ বছরের পাসপোর্টের দাম কত?"], ["48 page 5 bochorer passport er fee koto?"], "ABROAD WORKER_STUDENT"),
    42: ("fee_48_10", "FEE; P48; Y10", FEE_CTX, ["48 page 10 year passport price"], ["৪৮ পৃষ্ঠা ১০ বছরের পাসপোর্টের দাম কত?"], ["48 page 10 bochorer passport er fee koto?"], "ABROAD WORKER_STUDENT"),
    43: ("fee_64_5", "FEE; P64; Y5", FEE_CTX, ["64 page 5 year passport price"], ["৬৪ পৃষ্ঠা ৫ বছরের পাসপোর্টের দাম কত?"], ["64 page 5 bochorer passport er fee koto?"], "ABROAD WORKER_STUDENT"),
    44: ("fee_64_10", "FEE; P64; Y10", FEE_CTX, ["64 page 10 year passport price"], ["৬৪ পৃষ্ঠা ১০ বছরের পাসপোর্টের দাম কত?"], ["64 page 10 bochorer passport er dam koto?"], "ABROAD WORKER_STUDENT"),
    45: ("fee_vat", "VAT", "PASSPORT FEE INCLUDE ADD",
         ["Does the passport fee include VAT?"], ["পাসপোর্ট ফির সাথে কি ভ্যাট আছে?"], ["passport fee te vat ache?"]),
    46: ("mission_fee_general_48", "FEE; ABROAD; P48", FEE_CTX + " GENERAL Y5 Y10", ["48 page passport fee at embassy"], ["দূতাবাসে ৪৮ পৃষ্ঠার পাসপোর্টের ফি কত?"],
         ["bidesh theke 48 page passport er fee koto?"], "WORKER_STUDENT"),
    47: ("mission_fee_general_64", "FEE; ABROAD; P64", FEE_CTX + " GENERAL Y5 Y10", ["64 page passport fee at embassy"], ["দূতাবাসে ৬৪ পৃষ্ঠার পাসপোর্টের ফি কত?"],
         ["bidesh theke 64 page passport er fee koto?"], "WORKER_STUDENT"),
    48: ("mission_fee_worker_48", "FEE; WORKER_STUDENT; P48", FEE_CTX + " ABROAD Y5 Y10", ["Passport fee for migrant workers 48 pages"], ["প্রবাসী শ্রমিকদের ৪৮ পৃষ্ঠার পাসপোর্টের ফি কত?"],
         ["probashi sromik der 48 page passport er fee koto?"]),
    49: ("mission_fee_worker_64", "FEE; WORKER_STUDENT; P64", FEE_CTX + " ABROAD Y5 Y10", ["Passport fee for students abroad 64 pages"], ["বিদেশে ছাত্রদের ৬৪ পৃষ্ঠার পাসপোর্টের ফি কত?"],
         ["bidesh e chatro der 64 page passport er fee koto?"]),
    50: ("pay_fee_online", "ONLINE_PAY|PAY|FEE; ONLINE|ONLINE_PAY", "PASSPORT FEE HOW A_CHALLAN EPAY",
         ["Can I pay the passport fee with bKash?", "How to pay passport fee online?"], ["বিকাশে কি পাসপোর্টের ফি দেওয়া যায়?"], ["passport fee online e kivabe dibo?", "bkash diye passport fee dewa jay?"],
         "CORRECTION BANK HOME"),
    51: ("pay_fee_bank", "BANK", "PASSPORT FEE PAY A_CHALLAN CAN",
         ["Can I pay passport fee at a bank branch?"], ["ব্যাংকে পাসপোর্টের ফি জমা দেওয়া যায়?"], ["bank e giye passport fee dewa jay?"], "CORRECTION"),
    52: ("govt_employee_delivery_benefit", "GOVT_EMPLOYEE; BENEFIT|DELIVERY|URGENT|SUPER_URGENT|FEE|REGULAR", "PASSPORT DELIVERY",
         ["Do government officers get faster passport delivery?"], ["সরকারি চাকরিজীবীরা পাসপোর্টে কী সুবিধা পান?"], ["sorkari chakrijibi der passport e ki subidha?"], "DOCUMENTS"),
    # ---- Segment 6: super urgent & police clearance ---------------------------------------------
    53: ("what_is_super_urgent", "SUPER_URGENT", "PASSPORT DEFINITION DELIVERY",
         ["Explain super urgent passport"], ["অতি জরুরি পাসপোর্ট সেবা কী?"], ["atibo joruri passport ki?"], "WHO WHERE ABROAD AGARGAON TIME FEE"),
    54: ("who_super_urgent", "SUPER_URGENT; WHO", "PASSPORT APPLY CAN",
         ["Is super urgent passport for everyone?"], ["কারা অতীব জরুরি পাসপোর্ট নিতে পারবে?"], ["ke atibo joruri passport korte parbe?"]),
    55: ("where_apply_super_urgent", "SUPER_URGENT; WHERE|ABROAD|OFFICE", "PASSPORT APPLY CAN REGIONAL_OFFICE",
         ["Can I get super urgent passport from embassy?"], ["বিদেশস্থ মিশনে কি অতীব জরুরি পাসপোর্ট হয়?"], ["bidesh e atibo joruri passport hoy?"], "AGARGAON COLLECT"),
    56: ("super_urgent_delivered_from", "SUPER_URGENT|AGARGAON; AGARGAON|COLLECT|DELIVERY", "PASSPORT WHERE OFFICE",
         ["Where do I collect a super urgent passport?"], ["অতীব জরুরি পাসপোর্ট কোথা থেকে নেব?"], ["atibo joruri passport kothay theke tulbo?"]),
    57: ("police_clearance_urgent_new", "POLICE_CLEARANCE; NEED|URGENT|SUPER_URGENT|NEW|MANDATORY", "PASSPORT NEW URGENT SUPER_URGENT",
         ["Is police clearance required for urgent passport?"], ["জরুরি পাসপোর্টে পুলিশ ক্লিয়ারেন্স লাগবে?"], ["joruri passport e police clearance lagbe?"], "TIME"),
    58: ("police_clearance_delivery_time", "POLICE_CLEARANCE; TIME", "PASSPORT REGULAR URGENT SUPER_URGENT DELIVERY",
         ["How fast is delivery with police clearance?"], ["পুলিশ ক্লিয়ারেন্স দিলে পাসপোর্ট কত দিনে পাব?"], ["police clearance dile koto dine passport pabo?"]),
    # ---- Segment 7: required documents & photos ------------------------------------------------
    59: ("attestation_needed", "ATTEST", "PASSPORT DOCUMENTS NEED APPLY",
         ["Do passport documents need to be attested?"], ["পাসপোর্টের কাগজ কি সত্যায়িত করতে হবে?"], ["passport er kagoj sottayon lagbe?"], "PHOTO"),
    60: ("photo_attach", "PHOTO", C + " ATTEST NEED ADD",
         ["Do I need a photo for e-Passport application?"], ["পাসপোর্টের জন্য ছবি লাগবে?"], ["passport er jonno chobi lagbe?"], "UNDER_6"),
    61: ("photo_under_6", "UNDER_6; PHOTO", "PASSPORT CHILD UNDER_18 NEED AGE Y5",
         ["Photo requirement for a baby's passport"], ["শিশুর পাসপোর্টে কেমন ছবি লাগে?"], ["bacchar passport e kemon chobi lagbe?"]),
    62: ("form_according_document", "ACCORDING", C + " NID BRC DOCUMENTS",
         ["Should the passport form match my NID?"], ["পাসপোর্ট ফরম কোন কাগজ অনুযায়ী পূরণ করব?"], ["passport form kon document onujayi puron korbo?"]),
    63: ("id_by_age", "AGE|AGE_18_20|OVER_20|UNDER_18; NID|BRC|NO_NID|DOCUMENTS|ID_SECTION|ID_DOC", "PASSPORT NEED WHICH APPLY ABROAD",
         ["What ID do I need for passport at my age?"], ["বয়স অনুযায়ী পাসপোর্টে কোন আইডি লাগে?"], ["boyos onujayi passport e ki id lagbe?"], "CHILD PHOTO CORRECTION"),
    64: ("over_20_birth_certificate_only", "OVER_20; BRC|NO_NID", "PASSPORT APPLY CAN NID ABROAD ID_DOC",
         ["Can an adult apply for passport with birth certificate?"], ["২০ বছরের বেশি বয়সে কি জন্মনিবন্ধন দিয়ে পাসপোর্ট হবে?"], ["boyosh 25, jonmo nibondhon diye passport hobe?"]),
    65: ("child_under_18_no_nid", "CHILD|UNDER_18; NO_NID|BRC", "PASSPORT PARENTS NID NEED DOCUMENTS AGE ID_DOC",
         ["My son has no NID, what does he need for a passport?"], ["বাচ্চার এনআইডি নেই, পাসপোর্টে কী দেব?"], ["bacchar nid nai passport korte ki lagbe?"], "PHOTO CORRECTION ONGIKARNAMA"),
    66: ("mandatory_fields", "FIELDS", C + " MANDATORY WHICH",
         ["What are the required fields in the passport form?"], ["পাসপোর্ট ফরমের কোন ঘর পূরণ বাধ্যতামূলক?"], ["passport form er kon ghor gulo puron korte hobe?"]),
    67: ("professional_documents", "PROFESSIONAL", "PASSPORT DOCUMENTS NEED EXTRA",
         ["Does a doctor need extra papers for passport?"], ["ড্রাইভারদের পাসপোর্টে কী সনদ লাগে?"], ["engineer der passport e ki kagoj lagbe?"]),
    68: ("govt_retiree_documents", "GOVT_EMPLOYEE|RETIREE; DOCUMENTS|NEED", "PASSPORT",
         ["What papers does a retired person need for passport?"], ["সরকারি চাকরিজীবীর পাসপোর্টে কী কাগজ লাগে?"], ["sorkari chakrijibi der passport e ki kagoj lagbe?"], "BENEFIT DELIVERY URGENT"),
    69: ("marriage_certificate_needed", "MARRIAGE_CERT", "PASSPORT NEED SPOUSE MARITAL",
         ["Do I need a kabinnama for passport?"], ["পাসপোর্টের জন্য কাবিননামা লাগে?"], ["passport e kabin nama lagbe?"], "CORRECTION"),
    70: ("original_documents", "ORIGINAL", "PASSPORT DOCUMENTS SHOW NEED REISSUE NID BRC",
         ["Which original papers should I take to the passport office?"], ["পাসপোর্ট অফিসে কোন মূল কাগজ দেখাতে হয়?"], ["passport office e ki ki original kagoj lagbe?"], "CORRECTION"),
    # ---- Segment 8: re-issue, lost passport & status ----------------------------------------------
    71: ("reissue_requirements", "REISSUE", "PASSPORT DOCUMENTS NEED ORIGINAL HOW",
         ["How do I renew my passport?", "Passport renewal requirements"], ["পাসপোর্ট নবায়ন করতে কী লাগে?"], ["passport renew korte ki ki lagbe?"]),
    72: ("lost_stolen_passport", "LOST", "PASSPORT WHAT_DO NEW ABROAD",
         ["My passport was stolen, what now?"], ["পাসপোর্ট হারিয়ে গেছে, কী করব?"], ["amar passport hariye geche, ki korbo?"]),
    73: ("after_apply_pay_office", "AFTER_PAY|ENROL", "PASSPORT OFFICE APPLY ONLINE PHOTO DELIVERY_SLIP WHAT_DO FEE",
         ["What happens at the passport office for biometrics?"], ["অনলাইনে ফি দেওয়ার পর পাসপোর্ট অফিসে কী করতে হয়?"], ["fee deyar por passport office e ki hoy?"], "CORRECTION TIME"),
    74: ("someone_else_collect", "SOMEONE_ELSE", "PASSPORT COLLECT CAN DELIVERY_SLIP NID PARENTS SPOUSE CHILD",
         ["Can my brother collect my passport?"], ["অন্য কেউ কি আমার পাসপোর্ট তুলতে পারবে?"], ["amar passport onno keu tulte parbe?"]),
    75: ("application_status", "STATUS", "PASSPORT APPLY HOW ONLINE AFTER_SUBMIT",
         ["How to track my passport application?"], ["পাসপোর্টের স্ট্যাটাস কীভাবে দেখব?"], ["passport er status kivabe check korbo?"]),
    76: ("fee_refundable", "REFUND", "PASSPORT FEE PAY",
         ["Will I get my passport fee back?"], ["পাসপোর্টের টাকা কি ফেরত পাওয়া যায়?"], ["passport fee ferot pabo?"]),
    # ---- Segment 9: correction rules & undertaking ---------------------------------------------------
    77: ("correction_steps", "CORRECTION; STEPS|HOW|MAKE|WHAT_DO", "PASSPORT INFO",
         ["How do I correct my passport?"], ["পাসপোর্ট সংশোধন করার ধাপ কী?"], ["passport correction kivabe korbo?"], "ONLINE AFTER_SUBMIT"),
    78: ("correction_main_rule", "MAIN_RULE", "PASSPORT CORRECTION NID BRC INFO",
         ["What is the rule for passport correction?"], ["পাসপোর্ট সংশোধনের মূল শর্ত কী?"], ["passport correction er mul niyom ki?"]),
    79: ("name_spelling_when", "NAME; SPELLING|CORRECTION|MISTAKE|CHANGE", "PASSPORT WHEN CAN NID",
         ["My name spelling is wrong in passport"], ["পাসপোর্টে নামের বানান ভুল হলে কী করব?"], ["passport er nam vul ache, kivabe thik korbo?"], "PARENTS DOCUMENTS"),
    80: ("dob_correction_possible", "DOB; CORRECTION|CHANGE|MISTAKE", "PASSPORT CAN NID",
         ["Can I change my birth date in passport?"], ["পাসপোর্টে জন্মতারিখ ভুল, ঠিক করা যাবে?"], ["passport er date of birth change korbo kivabe?"], "DOCUMENTS"),
    81: ("parents_names_bangla_nid", "PARENTS; BANGLA_SCRIPT|ENGLISH_NAME", "PASSPORT NAME NID WRITE HOW",
         ["My NID has my parents' names in Bangla, what do I write in the passport?"], ["এনআইডিতে বাবা-মার নাম বাংলায়, পাসপোর্টে কী লিখব?"], ["nid te baba mar nam banglay, passport e kivabe likhbo?"],
         "DOCUMENTS CORRECTION"),
    82: ("young_correction_birth_certificate", "CORRECTION; BRC", "PASSPORT AGE UNDER_18 NID CAN",
         ["Can a minor correct passport with a birth certificate?"], ["কম বয়সীরা কি জন্মনিবন্ধন দিয়ে পাসপোর্ট সংশোধন করতে পারে?"], ["jonmo nibondhon diye passport correction kora jabe?"],
         "DOCUMENTS ONGIKARNAMA"),
    83: ("what_is_ongikarnama", "ONGIKARNAMA", "PASSPORT CORRECTION DEFINITION",
         ["What is the undertaking for passport correction?"], ["অঙ্গীকারনামা কী?"], ["ongikarnama ki?"], "WHERE DOWNLOAD INFO UNDER_18 BRC"),
    84: ("ongikarnama_form_where", "ONGIKARNAMA; WHERE|DOWNLOAD|GET|FORM", "PASSPORT CORRECTION ONLINE",
         ["Where to download the ongikarnama?"], ["অঙ্গীকারনামা ফরম কোথায় পাব?"], ["ongikarnama form kothay pabo?"]),
    85: ("ongikarnama_contents", "ONGIKARNAMA; INFO|WRITE|WHICH", "PASSPORT CORRECTION NAME PARENTS ADDRESS",
         ["What do I fill in the ongikarnama?"], ["অঙ্গীকারনামায় কী লিখতে হয়?"], ["ongikarnama te ki ki likhte hoy?"], "UNDER_18 BRC"),
    86: ("ongikarnama_minor_brc", "ONGIKARNAMA; UNDER_18|BRC|CHILD", "PASSPORT CORRECTION NID WRITE",
         ["Birth registration number in undertaking for a child"], ["অপ্রাপ্তবয়স্কের অঙ্গীকারনামায় জন্মনিবন্ধন নম্বর দিতে হবে?"], ["bacchar ongikarnama te jonmo nibondhon number dibo?"]),
    # ---- Segment 10: correction documents ---------------------------------------------------------
    87: ("name_dob_correction_documents", "NAME|DOB; DOCUMENTS|NEED; CORRECTION|CHANGE|MISTAKE", "PASSPORT NID ONGIKARNAMA",
         ["Documents for passport name correction"], ["পাসপোর্টে জন্মতারিখ ঠিক করতে কী কাগজ লাগে?"], ["passport e nam thik korte ki ki kagoj lagbe?"], "PARENTS"),
    88: ("parents_name_correction_documents", "PARENTS; CORRECTION|CHANGE|MISTAKE|DOCUMENTS", "PASSPORT NAME ENGLISH_NAME DOCUMENTS NID SPELLING",
         ["My father's name is wrong in my passport"], ["পাসপোর্টে বাবা-মায়ের নাম ভুল, কী কাগজ লাগবে?"], ["amar baba mar nam passport e vul ache"], "BANGLA_SCRIPT"),
    89: ("marital_status_change_documents", "MARITAL; CHANGE|CORRECTION|DOCUMENTS", "PASSPORT MARRIAGE_CERT SPOUSE",
         ["I got married, what do I need to update my passport?"], ["বিয়ের পর পাসপোর্টে বৈবাহিক অবস্থা বদলাতে কী লাগে?"], ["biyer por passport e ki change korte hobe?"]),
    90: ("occupation_change_documents", "OCCUPATION", "PASSPORT CHANGE CORRECTION DOCUMENTS NEED",
         ["How do I update my profession in my passport?"], ["পাসপোর্টে পেশা বদলাতে কী লাগে?"], ["passport e pesha change korte ki lagbe?"]),
    91: ("minor_correction_documents", "UNDER_18|CHILD; CORRECTION|CHANGE|MISTAKE", "PASSPORT DOCUMENTS NEED BRC",
         ["Papers for correcting a child's passport"], ["নাবালকের পাসপোর্ট সংশোধনে কী কাগজ লাগে?"], ["bacchar passport correction e ki kagoj lagbe?"], "ONGIKARNAMA"),
    # ---- Segment 11: correction fee, payment & submission ---------------------------------------
    92: ("correction_fee", "CORRECTION; FEE", "PASSPORT NEW",
         ["What is the passport correction fee?"], ["পাসপোর্ট সংশোধনের ফি কত?"], ["passport correction e koto taka lage?"], "OLD"),
    93: ("old_passport_extra_fee", "OLD; FEE|EXTRA|PAY", "PASSPORT CORRECTION EXTRA Y10 Y5",
         ["Is there an extra charge to correct an old passport?"], ["পুরনো পাসপোর্ট সংশোধনে কি বেশি টাকা লাগে?"], ["purono passport correction e ki extra fee lage?"]),
    94: ("correction_apply_online", "CORRECTION; ONLINE|APPLY|SUBMIT", "PASSPORT HOW NEW STEPS",
         ["How to apply for passport correction online?"], ["পাসপোর্ট সংশোধনের আবেদন অনলাইনে কীভাবে করব?"], ["passport correction online e kivabe apply korbo?"], "AFTER_SUBMIT FEE PAY A_CHALLAN MISTAKE"),
    95: ("correction_payment_method", "CORRECTION; PAY|A_CHALLAN|EPAY|ONLINE_PAY", "PASSPORT WHICH STEPS FEE",
         ["How should I pay for passport correction?"], ["পাসপোর্ট সংশোধনে কোন পদ্ধতিতে টাকা দেব?"], ["passport correction er fee kivabe dibo?"], "HOME"),
    96: ("achallan_vs_epay", "A_CHALLAN|EPAY; EPAY|WHY", "PASSPORT CORRECTION PAY A_CHALLAN",
         ["Which is better, A Chalan or ePay?"], ["এ চালান আর ইপের মধ্যে কোনটা ভালো?"], ["a challan na epay konta bhalo?"], "HOME"),
    97: ("achallan_from_home", "A_CHALLAN|PAY; HOME", "PASSPORT CORRECTION PAY CAN BANK",
         ["Can I pay A Chalan online at home?"], ["এ চালান কি ঘরে বসে করা যায়?"], ["a challan ghore bose dewa jay?"]),
    98: ("correction_bring_to_office", "BRING", "PASSPORT CORRECTION OFFICE DOCUMENTS ONGIKARNAMA",
         ["What documents do I take to the passport office for correction?"], ["সংশোধনের জন্য অফিসে কী কী নিয়ে যেতে হবে?"], ["passport correction er jonno office e ki niye jabo?"]),
    99: ("correction_biometric", "ENROL; CORRECTION", "PASSPORT NEED OFFICE",
         ["Do I give fingerprints again for passport correction?"], ["পাসপোর্ট সংশোধনে কি আঙুলের ছাপ দিতে হয়?"], ["passport correction e biometric lagbe?"]),
    100: ("correction_must_match_nid", "NID_WRONG", "PASSPORT CORRECTION CHANGE NID CAN",
          ["Can my passport differ from my NID?"], ["এনআইডিতে ভুল থাকলে কি পাসপোর্ট আলাদা করে ঠিক করা যায়?"], ["nid theke alada kore passport e tottho dite parbo?"]),
}


def split_concepts(s):
    return [c for c in s.split() if c]


def main():
    bank = json.loads((PP / "questions.json").read_text(encoding="utf-8"))
    answers = json.loads((PP / "answers.json").read_text(encoding="utf-8"))["answers"]
    faqs = []
    for cat in bank["categories"]:
        for q in cat["questions"]:
            qid = q["id"]
            intent, req, opt, alt_en, alt_bn, alt_bl = SPEC[qid][:6]
            forbid = SPEC[qid][6] if len(SPEC[qid]) > 6 else ""
            ans = answers[str(qid)]
            required = [[c.strip() for c in slot.split("|") if c.strip()] for slot in req.split(";")]
            optional = sorted(set(split_concepts(opt)) - {c for s in required for c in s})
            for c in [c for s in required for c in s] + optional + split_concepts(forbid):
                assert c in CONCEPT_KIND, f"Q{qid}: unknown concept {c}"
            faqs.append({
                "id": qid, "category": cat["code"], "category_en": cat["title_en"], "category_bn": cat["title_bn"],
                "intent": intent, "question_en": q["en"], "question_bn": q["bn"],
                "answer_en": f"**{q['en']}**\n\n{ans['en']}", "answer_bn": f"**{q['bn']}**\n\n{ans['bn']}",
                "answer_source": "data/passport_faq/answers.json (owner)",
                "match": {"required": required, "optional": optional, "forbid": split_concepts(forbid)},
                "alt_expressions": {"en": alt_en, "bn": alt_bn, "banglish": alt_bl},
            })
    assert sorted(f["id"] for f in faqs) == list(range(1, 101))
    assert len({f["intent"] for f in faqs}) == len(faqs), "intent slugs must be unique"
    doc = {
        "version": 1,
        "description": f"{len(faqs)} Passport FAQ questions with the owner's answers and intent-matching specs. "
                       "Built by scripts/build_passport_faq_dataset.py; concepts in app/retrieval/passport_lexicon.py.",
        "categories": [{"code": c["code"], "title_en": c["title_en"], "title_bn": c["title_bn"],
                        "question_ids": [q["id"] for q in c["questions"]]} for c in bank["categories"]],
        "faqs": faqs,
    }
    OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}: {len(faqs)} FAQs")


if __name__ == "__main__":
    main()
