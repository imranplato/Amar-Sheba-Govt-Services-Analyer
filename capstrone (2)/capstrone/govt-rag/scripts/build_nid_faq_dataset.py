# -*- coding: utf-8 -*-
"""Builds data/nid_faq/nid_faq_100.json -- the single source of truth for the
100 NID/Voter FAQ questions, their verified answers, and their intent specs.

Inputs (data/nid_faq/source/):
  questions_100.json      the 100 menu questions (bn/en) in their 15 categories
  answers_1_23.json       answers for Q1-23, extracted verbatim from the
                          pre-existing _NID_GAP_ANSWERS in app/generation/direct.py
  answers_24_100_en.txt   answers for Q24-100 exactly as supplied by the project
  answers_24_100_bn.txt   owner (pasted chat-tool source chips like
                          "সাধারন জিজ্ঞাসা+1" are stripped, nothing else changes)

Intent spec DSL (per question):
  req  "A|B; C"   every ';'-separated slot must be satisfied by at least one
                  of its '|' alternatives (concepts from app/retrieval/nid_lexicon.py)
  opt  "X Y Z"    concepts the answer also legitimately covers (bonus, and they
                  don't count as "unexplained" when present in the query)
  forbid "P Q"    if any is present the FAQ is not a candidate at all
  alt  en/bn/bl   extra phrasings used ONLY by the semantic layer -- the test
                  set (tests/nid_faq_eval_set.py) uses different wordings.

Run:  python scripts/build_nid_faq_dataset.py
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.retrieval.nid_lexicon import CONCEPT_KIND  # noqa: E402

SRC = ROOT / "data" / "nid_faq" / "source"
OUT = ROOT / "data" / "nid_faq" / "nid_faq_100.json"

# The project owner's answer text for Q59 asks "...for a long time?" -- the
# menu wording is aligned with it (the Bangla menu already said দীর্ঘদিনেও).
QUESTION_OVERRIDES = {59: {"en": "What should I do if my Smart NID card has not been delivered for a long time?"}}

G_ = "NATIONALID VOTERID VOTER CARD HOW CAN"  # generic context most intents accept

SPEC = {
    101: ("full_form", "FULL_FORM; NATIONALID", "DEFINITION CARD",
          ["What does NID stand for?", "NID full form"], ["এনআইডি এর পূর্ণ রূপ কী?"], ["NID full form ki?", "nid er purnorup ki?"]),
    1: ("overview", "DEFINITION; NATIONALID|VOTERID", "CARD VOTER",
        ["What does NID mean?"], ["জাতীয় পরিচয়পত্র বলতে কী বোঝায়?"], ["NID card jinis ta ki?"],
        "REGISTRATION CORRECT NEW REISSUE ACCOUNT FULL_FORM"),
    2: ("voter_vs_nid", "SAME|DIFFERENCE; VOTERID|VOTER; NATIONALID", "CARD DEFINITION",
        ["Is the voter card different from the national ID card?"], ["ভোটার কার্ড আর এনআইডি কি আলাদা?"], ["voter id ar nid ki eki jinis?"]),
    # "NID ki vabe banabo" (make one) and "complete process of NID" are this question too (owner, 2026-11-14)
    3: ("process", "REGISTRATION|CREATE|PROCESS", "NEW APPLY ONLINE BIOMETRIC DEFINITION GET FIRST_TIME NOT_HAVE " + G_,
        ["What are the steps to become a new voter?", "I want to apply for NID", "full complete process of NID"],
        ["নতুন ভোটার হতে কী কী ধাপ অনুসরণ করতে হয়?", "আমার এনআইডি নেই, কীভাবে বানাব?"],
        ["notun voter hote ki ki korte hoy?", "amar NID nai, ami ki vabe banabo?", "NID ki vabe banabo?"],
        "LOST ACCOUNT"),   # a lost card is re-issued (Q11), never "register again"; accounts are Q44/Q45
    4: ("eligibility", "AGE|ELIGIBLE|MINIMUM", "REGISTRATION NEW CITIZEN VOTE APPLY DEFINITION MINIMUM " + G_,
        ["How old do I need to be to become a voter?"], ["ভোটার হতে কত বছর বয়স লাগে?"], ["voter hote koto boyos lagbe?"]),
    5: ("documents", "DOCUMENTS", "REGISTRATION NEW APPLY BIRTH_CERT EDUCATION SSC PASSPORT PARENTS CITIZENSHIP NEED FIRST_TIME " + G_,
        ["Which papers do I need to apply for a new NID?"], ["নতুন এনআইডি করতে কী কী কাগজ লাগে?"], ["notun nid korte ki ki kagoj lagbe?"],
        "CORRECT REISSUE LOST DAMAGED STOLEN TRANSFER"),
    6: ("fee", "FEE", "REGISTRATION NEW DEFINITION FIRST_TIME APPLY GET NEED " + G_,
        ["How much does it cost to get a new NID?"], ["নতুন এনআইডি করতে কত টাকা লাগে?"], ["nid korte koto taka lage?"],
        "CORRECT REISSUE LOST DAMAGED STOLEN TRANSFER"),
    7: ("time", "TIME", "REGISTRATION NEW GET DOWNLOAD SMARTCARD APPLY FIRST_TIME READY " + G_,
        ["How many days until I get my new NID card?"], ["নতুন এনআইডি কার্ড পেতে কত দিন লাগে?"], ["nid card pete koto din lage?"],
        "CORRECT REISSUE LOST DAMAGED STOLEN TRANSFER"),
    8: ("online_apply", "ONLINE|NIDW; APPLY|REGISTRATION", "NEW PROCESS CREATE NIDW ONLINE " + G_,
        ["How do I submit a new NID application on the NID website?"], ["অনলাইনে নতুন এনআইডির আবেদন কীভাবে করব?"], ["online e nid er abedon kivabe korbo?"],
        "CORRECT REISSUE TRANSFER"),
    9: ("status", "STATUS", "APPLY REGISTRATION CHECK NEW ONLINE SMARTCARD " + G_,
        ["How do I track my voter registration application?"], ["আমার এনআইডি আবেদনের অবস্থা কীভাবে দেখব?"], ["nid abedon er status kivabe check korbo?"]),
    10: ("forgot_password", "PASSWORD; FORGOT", "ACCOUNT LOGIN CORRECT ONLINE WHAT_DO " + G_,
         ["I can't remember my NID portal password."], ["এনআইডি অ্যাকাউন্টের পাসওয়ার্ড মনে নেই, কী করব?"], ["nid account er password vule gechi"]),
    11: ("lost_damaged", "LOST|DAMAGED|REISSUE", "GD DOCUMENTS FEE ONLINE APPLY DOWNLOAD NEW WHAT_DO GET MULTIPLE REISSUE " + G_,
         ["My national ID card is missing, how do I get a replacement?"], ["এনআইডি কার্ড হারিয়ে গেছে, নতুন কার্ড কীভাবে পাব?"], ["amar nid card hariye geche ki korbo?"]),
    12: ("download", "DOWNLOAD|DOWNLOADED|PRINT|PDF", "ONLINE PDF COPY CLAIM ACCOUNT LOGIN MOBILE COMPUTER GET DOWNLOADED " + G_,
         ["How do I get a digital copy of my NID?"], ["এনআইডি কার্ডের অনলাইন কপি কীভাবে নামাব?"], ["nid card er pdf kivabe download korbo?"]),
    13: ("smart_vs_regular", "SMARTCARD|LAMINATED; DIFFERENCE|SAME|DEFINITION|VALID", "LAMINATED SMARTCARD PREVIOUS " + G_,
         ["Is a smart card better than the old laminated NID?"], ["স্মার্ট কার্ড আর পুরোনো লেমিনেটেড কার্ডের তফাত কী?"], ["smart card ar laminated card er parthokko ki?"]),
    14: ("voter_list", "VOTER_LIST", "CHECK NAME FIND ONLINE INCLUDED OWN " + G_,
         ["Is my name included in the electoral roll?"], ["ভোটার তালিকায় নাম আছে কি না কীভাবে দেখব?"], ["voter list e amar nam ache kina kivabe dekhbo?"]),
    15: ("expat", "ABROAD", "REGISTRATION APPLY CITIZEN PROCESS DOCUMENTS GET NEW " + G_,
         ["How can Bangladeshis living overseas get an NID?"], ["বিদেশে থেকে কীভাবে এনআইডি করা যায়?"], ["probashi ra kivabe nid korte pare?"]),
    16: ("area_transfer", "VOTER_AREA; TRANSFER|CORRECT|ADDRESS", "POLLING DOCUMENTS ADDRESS APPLY NEW TRANSFER CORRECT " + G_,
         ["I moved to a new place, how do I change my voting area?"], ["নতুন জায়গায় চলে এসেছি, ভোটার এলাকা কীভাবে বদলাব?"], ["voter elaka kivabe transfer korbo?"]),
    17: ("permanent_address_correction", "PERMANENT_ADDR", "CORRECT DOCUMENTS ONLINE APPLY ADDRESS " + G_,
         ["How do I update the permanent address on my NID?"], ["এনআইডিতে স্থায়ী ঠিকানা কীভাবে বদলাব?"], ["nid te sthayi thikana kivabe change korbo?"]),
    18: ("name_correction", "NAME; CORRECT", "OWN DOCUMENTS ONLINE APPLY EDUCATION BIRTH_CERT " + G_,
         ["My name is spelled wrong on my NID, how do I fix it?"], ["এনআইডিতে আমার নামের বানান ভুল, কীভাবে ঠিক করব?"], ["nid te amar naam vul, kivabe thik korbo?"]),
    19: ("father_name_correction", "FATHER; NAME|CORRECT", "NAME CORRECT DOCUMENTS ONLINE APPLY EDUCATION BIRTH_CERT " + G_,
         ["How do I fix my dad's name on the national ID?"], ["এনআইডিতে পিতার নাম ভুল হলে কী করব?"], ["nid te babar naam vul hole ki korbo?"]),
    20: ("mother_name_correction", "MOTHER; NAME|CORRECT", "NAME CORRECT DOCUMENTS ONLINE APPLY EDUCATION BIRTH_CERT " + G_,
         ["My mother's name is wrong on my NID."], ["এনআইডিতে মায়ের নাম সংশোধন করতে চাই"], ["nid card e mayer naam thik korbo kivabe?"]),
    21: ("dob_correction", "DOB", "CORRECT DOCUMENTS ONLINE APPLY EDUCATION SSC BIRTH_CERT " + G_,
         ["How do I change the birth date on my NID?"], ["এনআইডিতে জন্ম তারিখ ভুল, কীভাবে ঠিক করব?"], ["nid te jonmo tarikh vul hole ki korbo?"]),
    22: ("present_address_correction", "PRESENT_ADDR", "CORRECT DOCUMENTS TRANSFER ONLINE APPLY ADDRESS " + G_,
         ["How do I update my current address on my NID?"], ["এনআইডিতে বর্তমান ঠিকানা কীভাবে পরিবর্তন করব?"], ["nid te bortoman thikana change korte chai"]),
    23: ("other_info_correction", "OTHER; CORRECT|INFO", "INFO CORRECT DOCUMENTS ONLINE APPLY OCCUPATION BLOOD MARITAL " + G_,
         ["How do I fix other details on my NID?"], ["এনআইডির অন্য কোনো তথ্য ভুল থাকলে কী করব?"], ["nid er onno kono tottho vul hole ki korbo?"]),
    24: ("register_after_18", "AFTER18", "APPLY REGISTRATION NEW ELIGIBLE CITIZEN AGE " + G_,
         ["I just turned 18, can I register as a voter?"], ["আমার ১৮ বছর হয়েছে, এখন কি ভোটার হতে পারব?"], ["amar 18 bochor hoyeche, ekhon ki voter hote parbo?"]),
    25: ("register_under_18", "UNDER18", "APPLY REGISTRATION VOTE ELIGIBLE AGE NEW " + G_,
         ["Can a 16-year-old get an NID?"], ["১৮ বছরের কম বয়সে কি এনআইডি করা যায়?"], ["18 er age ki nid kora jay?"]),
    26: ("born_abroad", "ABROAD; BORN", "CITIZENSHIP CITIZEN APPLY REGISTRATION DOCUMENTS PASSPORT FOREIGN PARENTS " + G_,
         ["My child was born overseas, can they get a Bangladeshi NID?"], ["বিদেশে জন্ম হয়েছে, বাংলাদেশের এনআইডি করা যাবে?"], ["bidesh e jonmo hoyeche, nid korte parbo?"]),
    27: ("no_birth_certificate", "BIRTH_CERT; NOT_HAVE", "APPLY REGISTRATION NEW DOCUMENTS EDUCATION SSC PASSPORT NEED MANDATORY " + G_,
         ["I don't have a birth registration, can I still register for NID?"], ["জন্মনিবন্ধন ছাড়া কি এনআইডি করা যায়?"], ["jonmo nibondhon chara ki nid kora jabe?"]),
    28: ("parents_without_nid", "PARENTS|FATHER|MOTHER; NOT_HAVE|NOT_RECEIVED", "APPLY REGISTRATION DOCUMENTS NUMBER " + G_,
         ["My father and mother have no NID, can I still get one?"], ["বাবা-মায়ের এনআইডি নেই, আমি কি এনআইডি করতে পারব?"], ["baba mar nid nai, ami ki nid korte parbo?"]),
    29: ("unmarried_registration", "UNMARRIED", "APPLY REGISTRATION NEW " + G_,
         ["Can a single person register for a new NID?"], ["বিয়ে হয়নি, তাহলে কি এনআইডি করা যাবে?"], ["biye hoyni, nid korte parbo?"]),
    30: ("married_woman_husband_address", "SPOUSE|MARRIAGE; ADDRESS|PRESENT_ADDR|PERMANENT_ADDR",
         "WOMAN SPOUSE MARRIAGE APPLY REGISTRATION DOCUMENTS VOTER_AREA CORRECT " + G_,
         ["After marriage, can a woman register with her husband's address?"], ["বিয়ের পর স্বামীর ঠিকানায় কি ভোটার হওয়া যায়?"], ["shamir thikana diye ki voter hote parbo?"]),
    31: ("educational_certificates_different_names", "EDUCATION|SSC; MISMATCH|DIFFERENCE; NAME",
         "APPLY REGISTRATION SSC BIRTH_CERT DOCUMENTS EDUCATION " + G_,
         ["My certificates show my name differently, can I still apply?"], ["সার্টিফিকেটে নাম ভিন্ন হলে কি এনআইডির আবেদন করা যাবে?"], ["certificate e naam alada hole ki nid korte parbo?"]),
    32: ("no_passport", "PASSPORT; NOT_HAVE|MANDATORY|NEED", "APPLY REGISTRATION NEW DOCUMENTS " + G_,
         ["Is a passport needed to register for an NID?"], ["এনআইডি করতে কি পাসপোর্ট লাগবে?"], ["passport chara ki nid kora jay?"]),
    33: ("registered_card_never_received", "NOT_RECEIVED; CARD|NATIONALID|VOTERID",
         "REGISTRATION PREVIOUS DOWNLOAD CLAIM ACCOUNT WHAT_DO LONGTIME APPLY GET " + G_,
         ["I registered as a voter long ago but never got my card."], ["ভোটার হয়েছি কিন্তু এখনো এনআইডি কার্ড পাইনি"], ["voter hoyechi kintu nid card pai ni"]),
    34: ("application_rejected", "REJECTED", "APPLY REGISTRATION ONLINE NEW CORRECT WHAT_DO MULTIPLE DOCUMENTS " + G_,
         ["My NID application got rejected, what now?"], ["এনআইডির আবেদন বাতিল হয়ে গেছে, এখন কী করব?"], ["nid abedon reject hoye geche ki korbo?"]),
    35: ("application_pending_long", "PENDING|LONGTIME; APPLY|REGISTRATION|STATUS", "NEW WHAT_DO CONTACT ONLINE STATUS PENDING LONGTIME " + G_,
         ["My voter registration has been stuck in processing for months."], ["অনেক দিন ধরে এনআইডির আবেদন ঝুলে আছে, কী করব?"], ["onek din hoye gelo nid abedon pending"]),
    36: ("application_approved_check", "APPROVED", "APPLY REGISTRATION CHECK STATUS ONLINE " + G_,
         ["How do I know my NID application has been approved?"], ["আমার এনআইডি আবেদন অনুমোদন হয়েছে কি না কীভাবে বুঝব?"], ["abedon approve hoyeche kina kivabe janbo?"]),
    37: ("correct_submitted_application", "SUBMITTED; CORRECT", "APPLY REGISTRATION DOCUMENTS INFO " + G_,
         ["I made a mistake in the application I already submitted."], ["আবেদন জমা দেওয়ার পর ভুল ধরা পড়লে কী করব?"], ["abedon joma dewar por vul dekhle ki korbo?"]),
    38: ("cancel_application", "CANCEL", "APPLY SUBMITTED REGISTRATION " + G_,
         ["How do I withdraw my NID application?"], ["জমা দেওয়া এনআইডি আবেদন কি প্রত্যাহার করা যায়?"], ["nid abedon cancel korte chai"]),
    39: ("lost_tracking_number", "TRACKING; LOST|FORGOT", "APPLY REGISTRATION NUMBER WHAT_DO " + G_,
         ["I forgot my NID application number."], ["আবেদনের রসিদ হারিয়ে ফেলেছি, কী করব?"], ["abedon er tracking number harai felechi"]),
    40: ("contact_election_commission", "CONTACT", "EC APPLY REGISTRATION CANNOT WHERE NUMBER MOBILE OFFICE " + G_,
         ["What is the NID helpline number?"], ["নির্বাচন কমিশনের হেল্পলাইন নম্বর কত?"], ["nirbachon commission er sathe kivabe jogajog korbo?"]),
    41: ("biometric_capture_failed", "BIOMETRIC|FINGERPRINT; CANNOT|NOT_RECEIVED", "REGISTRATION NEW WHAT_DO OFFICE " + G_,
         ["My fingerprints are not being taken during registration."], ["নিবন্ধনের সময় আঙুলের ছাপ আসছে না, কী করব?"], ["finger print nicche na, ki korbo?"]),
    42: ("physical_presence_required", "PRESENCE", "REGISTRATION NEW MANDATORY BIOMETRIC PHOTO FINGERPRINT OFFICE NEED " + G_,
         ["Do I have to go to the election office in person to register?"], ["ভোটার হতে কি নিজে অফিসে যেতে হবে?"], ["nid korte ki nije office e jete hobe?"]),
    43: ("fingerprint_mandatory", "FINGERPRINT|BIOMETRIC; MANDATORY|VERIFY|NEED", "REGISTRATION NEW CANNOT " + G_,
         ["Is it compulsory to give fingerprints for NID?"], ["এনআইডি করতে কি আঙুলের ছাপ দিতেই হবে?"], ["nid korte ki finger print dite hobe?"]),
    44: ("create_online_account", "ACCOUNT; CREATE|REGISTRATION|CLAIM", "ONLINE NIDW NUMBER MOBILE VERIFY NEW " + G_,
         ["How do I sign up for an account on the NID services portal?"], ["এনআইডি সার্ভিস পোর্টালে নতুন অ্যাকাউন্ট খুলব কীভাবে?"], ["nid services e account kivabe khulbo?"]),
    45: ("register_account_with_nid_number", "ACCOUNT; CREATE|REGISTRATION|CLAIM; NUMBER", "ONLINE NIDW VERIFY " + G_,
         ["How do I claim my NID online account with my NID number?"], ["এনআইডি নম্বর দিয়ে অনলাইন অ্যাকাউন্ট কীভাবে খুলব?"], ["nid number diye online account kivabe registration korbo?"]),
    46: ("verify_account_activation_code", "ACTIVATION|CODE; ACCOUNT|VERIFY", "MOBILE ONLINE ABROAD ACCOUNT VERIFY " + G_,
         ["Where do I enter the verification code for my NID account?"], ["এনআইডি অ্যাকাউন্টের ভেরিফিকেশন কোড কীভাবে দেব?"], ["nid account er activation code kivabe dibo?"]),
    47: ("otp_not_received", "OTP|CODE; NOT_RECEIVED|CANNOT", "ACCOUNT VERIFY MOBILE MOBILE_NUM CONTACT WHAT_DO LOGIN " + G_,
         ["The OTP for my NID account never arrives."], ["এনআইডি অ্যাকাউন্টে ওটিপি আসছে না"], ["nid account e otp ashche na"]),
    48: ("change_linked_mobile", "MOBILE_NUM|MOBILE; CORRECT", "ACCOUNT LINKED ONLINE NUMBER NEW " + G_,
         ["I want to update the phone number on my NID account."], ["এনআইডি অ্যাকাউন্টের মোবাইল নম্বর বদলাতে চাই"], ["nid account er mobile number change korbo kivabe?"]),
    49: ("linked_mobile_inactive", "INACTIVE; MOBILE_NUM|MOBILE|NUMBER", "ACCOUNT LINKED CORRECT WHAT_DO LOST " + G_,
         ["The SIM linked to my NID account is no longer in use."], ["এনআইডি অ্যাকাউন্টের মোবাইল নম্বরটি বন্ধ হয়ে গেছে"], ["nid account er mobile number ta ar chalu nai"]),
    50: ("change_account_password", "PASSWORD; CORRECT", "ACCOUNT ONLINE LOGIN FORGOT " + G_,
         ["How do I set a new password for my NID account?"], ["এনআইডি অ্যাকাউন্টের পাসওয়ার্ড বদলাব কীভাবে?"], ["nid account er password change korbo kivabe?"]),
    51: ("account_locked", "LOCKED", "ACCOUNT ONLINE PASSWORD LOGIN WHAT_DO CONTACT CANNOT " + G_,
         ["My NID account got blocked after wrong password attempts."], ["এনআইডি অ্যাকাউন্ট লক হয়ে গেছে"], ["nid account lock hoye geche ki korbo?"]),
    52: ("login_new_phone", "NEW_PHONE", "LOGIN ACCOUNT ONLINE " + G_,
         ["I changed my phone, how do I sign in to my NID account?"], ["নতুন ফোনে এনআইডি অ্যাকাউন্টে কীভাবে ঢুকব?"], ["notun phone theke nid account e login korbo kivabe?"]),
    53: ("access_without_smartphone", "SMARTPHONE", "NOT_HAVE ACCOUNT LOGIN ONLINE COMPUTER " + G_,
         ["Can I use the NID portal from a computer instead of a smartphone?"], ["স্মার্টফোন নেই, কম্পিউটার দিয়ে কি এনআইডি অ্যাকাউন্টে ঢোকা যাবে?"], ["smartphone chara ki nid account use kora jay?"]),
    54: ("download_pdf_first_time", "DOWNLOAD|DOWNLOADED|PDF; FIRST_TIME", "PDF DOWNLOAD ONLINE ACCOUNT CLAIM CREATE " + G_,
         ["I've never downloaded my NID before, how do I do it?"], ["প্রথমবার এনআইডি কার্ড ডাউনলোড করতে চাই"], ["prothombar nid card download korbo kivabe?"]),
    55: ("download_before_physical_card", "DOWNLOAD|DOWNLOADED|PDF; BEFORE|PHYSICAL|NOT_RECEIVED", "ONLINE CLAIM REGISTRATION PDF SMARTCARD " + G_,
         ["Can I get the online NID copy while waiting for the smart card?"], ["স্মার্ট কার্ড পাওয়ার আগে কি অনলাইন কপি নামানো যায়?"], ["card hate pawar age ki nid download kora jabe?"]),
    56: ("print_downloaded_card", "PRINT; DOWNLOADED|PDF", "COPY " + G_,
         ["How do I print the NID PDF I downloaded?"], ["নামানো এনআইডি পিডিএফ কীভাবে প্রিন্ট করব?"], ["download kora nid card print korbo kivabe?"]),
    57: ("downloaded_pdf_valid", "VALID|LEGAL; DOWNLOAD|DOWNLOADED|PDF|COPY|ONLINE|PRINT", "COPY PRINT " + G_,
         ["Will offices accept a printed copy of the online NID?"], ["অনলাইন কপি কি সব জায়গায় চলবে?"], ["online nid copy ki official kaje cholbe?"]),
    58: ("collect_physical_card", "COLLECT; CARD|PHYSICAL|SMARTCARD|NATIONALID", "WHERE REGISTRATION AFTER OFFICE SMARTCARD PHYSICAL GET " + G_,
         ["Where do I pick up my smart NID card?"], ["স্মার্ট কার্ড কোথা থেকে তুলব?"], ["smart card kothay theke tulbo?"]),
    59: ("smart_card_not_delivered", "SMARTCARD; NOT_RECEIVED|LONGTIME|PENDING", "STATUS WHAT_DO CONTACT NOT_RECEIVED LONGTIME " + G_,
         ["It's been months and my smart card still hasn't come."], ["অনেক দিন হলো স্মার্ট কার্ড হাতে পাইনি"], ["smart card ekhono pai ni, ki korbo?"]),
    60: ("smart_card_ready_check", "SMARTCARD; READY|STATUS|CHECK", "COLLECT NUMBER ONLINE READY STATUS " + G_,
         ["How do I check my smart card status online?"], ["স্মার্ট কার্ড রেডি হয়েছে কি না কীভাবে জানব?"], ["smart card ready hoyeche kina kivabe check korbo?"]),
    61: ("collect_from_other_office", "COLLECT; DIFF_OFFICE", "UPAZILA OFFICE SMARTCARD DIFFERENCE " + G_,
         ["Can I pick up my NID from another upazila office?"], ["অন্য উপজেলা থেকে কি এনআইডি কার্ড তোলা যাবে?"], ["onno upazila theke ki nid card tola jabe?"]),
    62: ("collect_on_behalf", "COLLECT; SOMEONE_ELSE|FATHER|MOTHER|SPOUSE|PARENTS", "DOCUMENTS SMARTCARD SOMEONE_ELSE " + G_,
         ["Can my brother collect my NID card for me?"], ["আমার হয়ে অন্য কেউ কি কার্ড তুলতে পারবে?"], ["amar hoye onno keu ki card tulte parbe?"]),
    63: ("name_correction_documents", "NAME; DOCUMENTS", "CORRECT OWN EDUCATION BIRTH_CERT PASSPORT MARRIAGE SSC NEED " + G_,
         ["What proof do I need to fix my name on the NID?"], ["এনআইডির নাম ঠিক করতে কী কী লাগে?"], ["nid er naam songshodhon korte ki ki kagoj lagbe?"]),
    64: ("name_correction_birth_certificate_only", "NAME; BIRTH_CERT", "ONLY CORRECT DOCUMENTS OWN " + G_,
         ["Is a birth certificate enough to correct my NID name?"], ["জন্মসনদ দিয়ে কি এনআইডির নাম ঠিক করা যায়?"], ["jonmo nibondhon diye ki nid er naam thik kora jabe?"]),
    65: ("name_change_after_marriage", "NAME; MARRIAGE", "CORRECT AFTER DOCUMENTS SPOUSE OWN " + G_,
         ["How do I change my surname on NID after my wedding?"], ["বিয়ের পরে এনআইডির নাম কীভাবে বদলাব?"], ["biyer por nid te naam change korbo kivabe?"]),
    66: ("add_remove_title", "TITLE", "NAME ADD REMOVE CORRECT DOCUMENTS " + G_,
         ["Can I add 'Md.' before my name on the NID?"], ["এনআইডিতে নামের আগে মোঃ যোগ করতে চাই"], ["nid te namer age md add korte chai"]),
    67: ("parents_nid_number_correction", "PARENTS|FATHER|MOTHER; NUMBER", "CORRECT INFO DOCUMENTS RECORD " + G_,
         ["My father's NID number is wrong in my record."], ["আমার তথ্যে বাবার এনআইডি নম্বর ভুল আছে"], ["amar nid te mayer nid number vul"]),
    68: ("marital_status_update", "MARITAL", "CORRECT MARRIAGE DIVORCE DOCUMENTS INFO " + G_,
         ["How do I change the married or unmarried status on my NID?"], ["এনআইডিতে বৈবাহিক তথ্য কীভাবে বদলাব?"], ["nid te boibahik obostha update korbo kivabe?"]),
    69: ("add_spouse_name", "SPOUSE; NAME|ADD", "ADD NAME MARRIAGE INFO DOCUMENTS CORRECT " + G_,
         ["How do I put my wife's name on my NID?"], ["এনআইডিতে স্ত্রীর নাম যোগ করব কীভাবে?"], ["nid te shamir naam add korbo kivabe?"]),
    70: ("remove_spouse_after_divorce", "DIVORCE|REMOVE; SPOUSE|DIVORCE", "NAME INFO CORRECT DOCUMENTS AFTER MARRIAGE REMOVE " + G_,
         ["After my divorce, how do I take my ex-husband's name off my NID?"], ["তালাকের পর এনআইডি থেকে স্বামীর নাম বাদ দিতে চাই"], ["divorce er por nid theke stri er naam bad dibo kivabe?"]),
    71: ("blood_group_correction", "BLOOD", "CORRECT DOCUMENTS INFO ADD " + G_,
         ["My blood group on the NID is wrong."], ["এনআইডিতে রক্তের গ্রুপ ভুল আছে, কী করব?"], ["nid te blood group vul, ki korbo?"]),
    72: ("dob_change_more_than_once", "DOB; MULTIPLE", "CORRECT PREVIOUS " + G_,
         ["I already corrected my DOB once, can I change it again?"], ["জন্মতারিখ একবার সংশোধন করেছি, আবার কি করা যাবে?"], ["jonmo tarikh ki abar change kora jabe?"]),
    73: ("dob_major_correction_documents", "DOB; DOCUMENTS|MAJOR", "MAJOR DOCUMENTS CORRECT SSC EDUCATION BIRTH_CERT PASSPORT AGE NEED " + G_,
         ["What papers prove my age for a big DOB change on the NID?"], ["জন্মতারিখ অনেক বেশি পরিবর্তন করতে কী কাগজ লাগবে?"], ["jonmo tarikh boro change korte ki kagoj lagbe?"]),
    74: ("occupation_correction", "OCCUPATION", "CORRECT INFO DOCUMENTS " + G_,
         ["How do I change my profession on my NID?"], ["এনআইডিতে পেশা পরিবর্তন করব কীভাবে?"], ["nid te pesha change korbo kivabe?"]),
    75: ("educational_qualification_update", "EDU_QUAL|EDUCATION", "CORRECT ADD INFO DOCUMENTS EDUCATION SSC " + G_,
         ["I finished my degree, how do I update education on my NID?"], ["এনআইডিতে শিক্ষাগত তথ্য হালনাগাদ করতে চাই"], ["nid te shikkhagoto joggota update korbo kivabe?"]),
    76: ("ssc_birth_certificate_mismatch", "SSC|EDUCATION; BIRTH_CERT; MISMATCH|DIFFERENCE", "INFO CORRECT NAME DOB EDUCATION SSC " + G_,
         ["My SSC certificate and birth registration don't match, how do I fix my NID?"], ["এসএসসি সনদ আর জন্মনিবন্ধনে তথ্য মেলে না, এনআইডি ঠিক করব কীভাবে?"], ["ssc certificate ar jonmo nibondhon e mil nai, nid thik korbo kivabe?"]),
    77: ("photo_signature_update", "PHOTO|SIGNATURE", "CORRECT ADD PREVIOUS " + G_,
         ["How do I replace the photo on my NID?"], ["এনআইডির ছবি পরিবর্তন করতে চাই"], ["nid er chobi change korbo kivabe?"]),
    78: ("gender_correction", "GENDER", "CORRECT INFO DOCUMENTS " + G_,
         ["My gender is wrong on my NID, how do I correct it?"], ["এনআইডিতে লিঙ্গ ভুল আছে, কীভাবে ঠিক করব?"], ["nid te gender vul, thik korbo kivabe?"]),
    79: ("place_of_birth_correction", "BIRTHPLACE", "CORRECT DOCUMENTS " + G_,
         ["The birthplace on my NID is incorrect."], ["এনআইডিতে জন্মস্থান ভুল, কী করব?"], ["nid te jonmosthan vul hole ki korbo?"]),
    80: ("data_entry_mistake", "DATAENTRY", "CORRECT INFO WHAT_DO EC OFFICE " + G_,
         ["The election office typed my details wrong on my NID."], ["অফিসের ভুলে এনআইডিতে তথ্য ভুল এসেছে"], ["data entry te vul hoye nid e vul tottho asche"]),
    81: ("present_address_documents", "PRESENT_ADDR; DOCUMENTS", "CORRECT ADDRESS NEED " + G_,
         ["Which papers prove my new current address for the NID?"], ["বর্তমান ঠিকানা বদলাতে কী কী কাগজ লাগে?"], ["bortoman thikana change korte ki ki kagoj lagbe?"]),
    82: ("permanent_address_without_area_change", "PERMANENT_ADDR; VOTER_AREA", "CORRECT NOT_HAVE TRANSFER " + G_,
         ["If I change my permanent address, does my voter area change too?"], ["স্থায়ী ঠিকানা বদলালে কি ভোটার এলাকাও বদলাতে হবে?"], ["sthayi thikana change korle ki voter elaka change korte hobe?"]),
    83: ("voter_area_transfer_district", "DISTRICT; TRANSFER|CORRECT", "VOTER_AREA REGISTRATION FORM13 ADDRESS DOCUMENTS DIFF_OFFICE DIFFERENCE " + G_,
         ["How do I move my voter area to a different district?"], ["অন্য জেলায় ভোটার এলাকা স্থানান্তর করতে চাই"], ["onno jelay voter elaka transfer korbo kivabe?"]),
    84: ("voter_registration_transfer_upazila", "UPAZILA; TRANSFER|CORRECT", "VOTER_AREA REGISTRATION FORM13 ADDRESS DOCUMENTS DIFF_OFFICE DIFFERENCE " + G_,
         ["How do I shift my voter registration to another upazila?"], ["অন্য উপজেলায় ভোটার স্থানান্তর করব কীভাবে?"], ["onno upazila te voter transfer korbo kivabe?"]),
    85: ("change_polling_center", "POLLING; CORRECT|TRANSFER", "VOTER_AREA REGISTRATION ADDRESS DIFF_OFFICE DIFFERENCE " + G_,
         ["Can I choose a different polling station?"], ["ভোটকেন্দ্র পরিবর্তন করা যায় কি?"], ["vote kendro change korbo kivabe?"]),
    86: ("form_13", "FORM13", "DEFINITION TRANSFER VOTER_AREA MANDATORY NEED DOWNLOAD WHEN " + G_,
         ["What is Form-13 used for?"], ["ফরম ১৩ কী কাজে লাগে?"], ["form 13 ki kaje lage?"]),
    87: ("form_14", "FORM14", "DEFINITION VOTER_LIST CORRECT INFO MANDATORY NEED WHEN " + G_,
         ["When do I need Form 14?"], ["ফরম ১৪ দিয়ে কী করা হয়?"], ["form 14 kokhon lage?"]),
    88: ("vote_in_previous_area", "VOTE; VOTER_AREA|TRANSFER|PREVIOUS", "APPLY AFTER SUBMITTED VOTER_AREA TRANSFER PREVIOUS AREA " + G_,
         ["After applying for area transfer, do I still vote in my old area?"], ["এলাকা বদলের আবেদন করেছি, আগের এলাকায় ভোট দিতে পারব?"], ["voter elaka transfer er abedon korechi, ager elakay vote dite parbo?"]),
    89: ("find_polling_station", "POLLING", "FIND WHERE CHECK INFO NUMBER ONLINE DOB " + G_,
         ["Where is my voting centre?"], ["আমার ভোটকেন্দ্র কোথায় জানব কীভাবে?"], ["amar vote kendro kothay kivabe janbo?"]),
    90: ("missing_from_voter_list", "VOTER_LIST; MISSING|NOT_HAVE|NOT_RECEIVED", "NAME WHAT_DO REPORT CHECK OWN LOST FIND " + G_,
         ["I have an NID but I'm not in the voter list."], ["এনআইডি আছে কিন্তু ভোটার তালিকায় নাম নেই"], ["nid ache kintu voter list e naam nai"]),
    91: ("someone_misusing_nid", "MISUSE", "SOMEONE_ELSE INFO REPORT GD WHAT_DO FAKE MOBILE_NUM " + G_,
         ["Someone opened a SIM with my NID without permission."], ["আমার এনআইডি দিয়ে অন্য কেউ সিম তুলেছে"], ["amar nid diye onno keu sim tulse"]),
    92: ("wrong_info_on_government_website", "GOVSITE", "SHOW CORRECT INFO NUMBER WHAT_DO ONLINE MISMATCH " + G_,
         ["A government portal shows wrong details for my NID number."], ["সরকারি সাইটে আমার এনআইডির তথ্য ভুল দেখাচ্ছে"], ["sorkari website e amar nid er tottho vul dekhacche"]),
    93: ("two_nid_legal", "TWO_NID; LEGAL|VALID|CAN|PUNISHMENT", "NUMBER VALID LEGAL PUNISHMENT " + G_,
         ["Is it allowed to have more than one NID?"], ["একজনের কি দুটি এনআইডি থাকতে পারে?"], ["ekjon er ki duita nid thakte pare?"]),
    94: ("two_nid_received_accidentally", "TWO_NID", "ACCIDENTAL WHAT_DO NUMBER REPORT CANCEL GET " + G_,
         ["I mistakenly have two NID numbers, what should I do?"], ["ভুল করে দুইটি এনআইডি হয়ে গেছে, কী করব?"], ["vul kore 2ta nid hoye geche ki korbo?"]),
    95: ("report_fake_nid", "FAKE", "REPORT GD PUNISHMENT LEGAL " + G_,
         ["Where do I complain about a forged NID card?"], ["ভুয়া এনআইডি কার্ড দেখলে কোথায় অভিযোগ করব?"], ["jal nid card er bepare kothay complain korbo?"]),
    96: ("nid_card_stolen", "STOLEN", "GD REISSUE DOWNLOAD APPLY WHAT_DO ONLINE " + G_,
         ["Someone stole my wallet with my NID card in it, what do I do?"], ["এনআইডি কার্ড চুরি হয়েছে, কী করব?"], ["amar nid card churi hoye geche"]),
    97: ("duplicate_for_damaged_card", "DAMAGED; REISSUE|APPLY", "PHYSICAL FEE ONLINE REISSUE " + G_,
         ["My NID card is torn, can I get a duplicate?"], ["এনআইডি কার্ড ছিঁড়ে গেছে, ডুপ্লিকেট কার্ড পাব?"], ["nid card nosto hoye geche, duplicate er abedon korte parbo?"]),
    98: ("damaged_card_number_readable", "DAMAGED; READABLE", "NUMBER REISSUE WHAT_DO ACCOUNT ONLINE " + G_,
         ["My NID card is cracked but I can still read the number."], ["কার্ড নষ্ট কিন্তু নম্বর বোঝা যায়, কী করব?"], ["nid card nosto kintu number pora jay"]),
    99: ("foreign_citizenship_eligibility", "CITIZENSHIP", "FOREIGN ABROAD ELIGIBLE PASSPORT CITIZEN " + G_,
         ["I took US citizenship, can I keep my Bangladeshi NID?"], ["দ্বৈত নাগরিকত্ব থাকলে কি এনআইডি পাওয়া যায়?"], ["bideshi nagorikotto nile ki nid thakbe?"]),
    100: ("false_information_legal_action", "FALSE_INFO", "PUNISHMENT LEGAL REGISTRATION FEE TWO_NID " + G_,
          ["What is the punishment for giving fake details in NID registration?"], ["এনআইডি করার সময় মিথ্যা তথ্য দিলে কী শাস্তি?"], ["nid te mittha tottho dile ki shasti hobe?"]),
}

# Lines in the pasted Bangla source that are chat-tool citation chips, not answer text.
_JUNK_LINE = re.compile(r"^(সাধারন জিজ্ঞাসা|Frequently Asked Question|services\.nidw\.gov\.bd|nidw\.gov\.bd)(\+\d+)?$")


def parse_answers(path: Path, answer_prefix: str) -> dict[int, str]:
    out, cur_id, buf = {}, None, []
    q_line = re.compile(r"^(\d{1,3})\.\s+\S")

    def flush():
        if cur_id is not None:
            out[cur_id] = format_body(buf)

    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        m = q_line.match(line)
        if m and 24 <= int(m.group(1)) <= 100:
            flush()
            cur_id, buf = int(m.group(1)), []
            continue
        if not line or _JUNK_LINE.match(line):
            continue
        if line.startswith(answer_prefix):
            line = line[len(answer_prefix):].strip()
        buf.append(line)
    flush()
    return out


def format_body(lines: list[str]) -> str:
    """Paragraphs separated by a blank line; a bullet list stays tight, and the
    line introducing it (ending in ':') sits directly above it."""
    out = ""
    for i, line in enumerate(lines):
        if i == 0:
            out = line
            continue
        prev = lines[i - 1]
        tight = line.startswith("- ") and (prev.startswith("- ") or prev.endswith(":"))
        out += ("\n" if tight else "\n\n") + line
    return out


def split_concepts(s: str) -> list[str]:
    return [c for c in s.split() if c]


def main():
    cats = json.loads((SRC / "questions_100.json").read_text(encoding="utf-8"))
    a123 = json.loads((SRC / "answers_1_23.json").read_text(encoding="utf-8"))
    en_ans = parse_answers(SRC / "answers_24_100_en.txt", "Answer:")
    bn_ans = parse_answers(SRC / "answers_24_100_bn.txt", "উত্তর:")
    assert sorted(en_ans) == list(range(24, 101)), sorted(set(range(24, 101)) - set(en_ans))
    assert sorted(bn_ans) == list(range(24, 101)), sorted(set(range(24, 101)) - set(bn_ans))
    # questions the owner added later, with their answers (source/questions_additions.json)
    additions = json.loads((SRC / "questions_additions.json").read_text(encoding="utf-8"))["questions"]
    added = {}
    for a in additions:
        next(c for c in cats if c["code"] == a["category"])["questions"].append({"id": a["id"], "en": a["en"], "bn": a["bn"]})
        added[a["id"]] = a

    rep_path = SRC / "answers_replacements.json"
    replacements = {k: v for k, v in json.loads(rep_path.read_text(encoding="utf-8")).items() if not k.startswith("_")} \
        if rep_path.exists() else {}

    faqs = []
    for cat in cats:
        for q in cat["questions"]:
            qid = q["id"]
            q_en = QUESTION_OVERRIDES.get(qid, {}).get("en", q["en"])
            q_bn = QUESTION_OVERRIDES.get(qid, {}).get("bn", q["bn"])
            spec = SPEC[qid]
            intent, req, opt, alt_en, alt_bn, alt_bl = spec[:6]
            forbid = spec[6] if len(spec) > 6 else ""
            if str(qid) in replacements:
                # the owner's newer answer, kept as a file with its own bold title as the heading;
                # the previous answer stays in its source file, unused
                rep = replacements[str(qid)]
                ans_en = (SRC / rep["file_en"]).read_text(encoding="utf-8").strip()
                ans_bn = (SRC / rep["file_bn"]).read_text(encoding="utf-8").strip()
            elif qid in added:
                ans_en = f"**{q_en}**\n\n{added[qid]['answer_en']}"
                ans_bn = f"**{q_bn}**\n\n{added[qid]['answer_bn']}"
            elif qid <= 23:
                assert a123[str(qid)]["intent"] == intent, (qid, intent)
                ans_en, ans_bn = a123[str(qid)]["answer_en"], a123[str(qid)]["answer_bn"]
            else:
                ans_en = f"**{q_en}**\n\n{en_ans[qid]}"
                ans_bn = f"**{q_bn}**\n\n{bn_ans[qid]}"
            required = [[c.strip() for c in slot.split("|") if c.strip()] for slot in req.split(";")]
            optional = sorted(set(split_concepts(opt)) - {c for s in required for c in s})
            for c in [c for s in required for c in s] + optional + split_concepts(forbid):
                assert c in CONCEPT_KIND, f"Q{qid}: unknown concept {c}"
            faqs.append({
                "id": qid, "category": cat["code"], "category_en": cat["title_en"], "category_bn": cat["title_bn"],
                "intent": intent, "question_en": q_en, "question_bn": q_bn,
                "answer_en": ans_en, "answer_bn": ans_bn,
                "match": {"required": required, "optional": optional, "forbid": split_concepts(forbid)},
                "alt_expressions": {"en": alt_en, "bn": alt_bn, "banglish": alt_bl},
            })
    assert sorted(f["id"] for f in faqs) == list(range(1, len(faqs) + 1))
    assert len({f["intent"] for f in faqs}) == len(faqs), "intent slugs must be unique"
    doc = {
        "version": 1,
        "description": f"{len(faqs)} NID/Voter FAQ questions with verified answers and intent-matching specs. "
                       "Built by scripts/build_nid_faq_dataset.py; concepts are defined in app/retrieval/nid_lexicon.py.",
        "categories": [{"code": c["code"], "title_en": c["title_en"], "title_bn": c["title_bn"],
                        "question_ids": [q["id"] for q in c["questions"]]} for c in cats],
        "faqs": faqs,
    }
    OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}: {len(faqs)} FAQs in {len(cats)} categories")


if __name__ == "__main__":
    main()
