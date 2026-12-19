# -*- coding: utf-8 -*-
"""Builds data/driving_license_faq/dl_faq_100.json -- the 100 driving-license
FAQ questions, their ACTIVE answers, and their intent specs (same DSL as
scripts/build_nid_faq_dataset.py; concepts live in app/retrieval/dl_lexicon.py).

Which answer is active for each question (project owner's rules):
  * the 16 questions that already had a chatbot answer (questions_100.json
    "existing_answer_key": Q1, 11, 21, 31, 41, 51, 61, 62, 71, 72, 81, 82, 91,
    92, 97, 98) keep that answer -- source/answers_existing_16.json, a verbatim
    snapshot of _DRIVING_LICENSE_GAP_ANSWERS in app/generation/direct.py.
    The newer alternatives supplied for 14 of them stay in answers_*.json,
    unused (listed under "inactive_alternatives" in the output).
  * Q13-16 use the first-batch answers (answers_*.json, which the parser fills
    from batch 1 first). The second versions that were labelled "Q17-Q20" in
    source/answers_combined_batch2.txt are never read here.
  * Q17-20 use the correctly matched answers from answers_combined_batch3.txt
    (already in answers_*.json).
  * every other question uses answers_*.json.
New answers are shown under their question as a bold heading, the same way
the existing answers start with one. The answer text itself is not changed.

Run:  python scripts/parse_dl_answers.py en && python scripts/parse_dl_answers.py bn
      python scripts/build_dl_faq_dataset.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.retrieval.dl_lexicon import CONCEPT_KIND  # noqa: E402

DL = ROOT / "data" / "driving_license_faq"
OUT = DL / "dl_faq_100.json"

# id: (intent, required, optional, [alt en], [alt bn], [alt banglish], forbid)
SPEC = {
    # ---- 1 basic knowledge -------------------------------------------------------
    1: ("process", "PROCESS|HOW|GET|APPLY|MAKE", "NEW NEED",
        ["How do I get a driving license in Bangladesh?", "How to apply for driving License", "i want create driving license",
         "complete Process of Driving License"], ["কীভাবে ড্রাইভিং লাইসেন্স করব?"], ["driving license kivabe korbo?"]),
    2: ("definition", "DEFINITION", "",
        ["What does a driving license mean?"], ["ড্রাইভিং লাইসেন্স বলতে কী বোঝায়?"], ["driving license mane ki?"],
        "PROCESS HOW GET APPLY MAKE"),
    3: ("why_required", "WHY|MANDATORY", "NEED DRIVE",
        ["Is a driving license mandatory in Bangladesh?"], ["ড্রাইভিং লাইসেন্স কেন দরকার?"], ["driving license keno lage?"]),
    4: ("issuing_authority", "AUTHORITY", "",
        ["Who issues driving licenses in Bangladesh?"], ["ড্রাইভিং লাইসেন্স কে দেয়?"], ["driving license kon office dey?"]),
    5: ("drive_without_license", "DRIVE; NOT_HAVE", "MOTORCYCLE CAR ROAD",
        ["Is it legal to drive without a license?"], ["লাইসেন্স ছাড়া গাড়ি চালানো যাবে?"], ["license chara gari chalano jabe?"]),
    6: ("learner_vs_regular", "DIFFERENCE; LEARNER", "",
        ["How is a learner license different from a regular driving license?"], ["লার্নার আর আসল লাইসেন্সের পার্থক্য কী?"], ["learner ar driving license er parthokko ki?"]),
    7: ("digital_license", "DIGITAL", "DOWNLOAD VERIFY",
        ["What is an e-driving license?"], ["ই-ড্রাইভিং লাইসেন্স কী?"], ["digital driving license ki jinis?"]),
    8: ("physical_vs_digital", "PHYSICAL|MANDATORY|USE; DIGITAL", "VALID",
        ["Do I have to carry the physical card or is the digital copy enough?"], ["কার্ড না রেখে ডিজিটাল কপি দেখালে চলবে?"], ["digital copy dekhale cholbe naki card lagbe?"]),
    9: ("verify_genuine", "GENUINE|VERIFY", "",
        ["How do I check if a driving license is fake?"], ["লাইসেন্স আসল কিনা কীভাবে বুঝব?"], ["license asol naki nokol kivabe bujhbo?"]),
    10: ("multiple_licenses", "MORE_THAN_ONE", "ADD",
         ["Can I hold two driving licenses?"], ["একজনের কি দুইটা ড্রাইভিং লাইসেন্স থাকতে পারে?"], ["ekjon er ki duita driving license thakte pare?"]),
    # ---- 2 learner ------------------------------------------------------------------------
    11: ("learner_process", "LEARNER", "NEW",
         ["How do I apply for a learner license?"], ["লার্নার লাইসেন্সের জন্য কীভাবে আবেদন করব?"], ["learner license er jonno kivabe apply korbo?"]),
    12: ("learner_definition", "LEARNER; DEFINITION", "",
         ["What does a learner license mean?"], ["লার্নার লাইসেন্স কী?"], ["learner license ki?"]),
    13: ("learner_download", "LEARNER; DOWNLOAD", "DIGITAL",
         ["Where can I download the learner license?"], ["লার্নার লাইসেন্স কোথা থেকে ডাউনলোড করব?"], ["learner license download korbo kivabe?"]),
    14: ("learner_validity", "LEARNER; VALIDITY", "TIME",
         ["How many days is a learner license valid?"], ["লার্নার লাইসেন্সের মেয়াদ কতদিন থাকে?"], ["learner license er meyad koto din?"]),
    15: ("learner_public_road", "LEARNER; DRIVE", "ROAD",
         ["Can I drive on the road with a learner license?"], ["লার্নার লাইসেন্স দিয়ে রাস্তায় গাড়ি চালানো যাবে?"], ["learner license diye rastay gari chalano jabe?"]),
    16: ("learner_renew_expired", "LEARNER; RENEW|EXPIRED", "",
         ["My learner license expired, can I renew it?"], ["লার্নার লাইসেন্সের মেয়াদ শেষ, নবায়ন করা যাবে?"], ["learner license er meyad sesh, renew kora jabe?"]),
    17: ("learner_lost", "LEARNER; LOST", "DOWNLOAD DUPLICATE",
         ["I lost my learner license, what now?"], ["লার্নার লাইসেন্স হারিয়ে ফেলেছি, কী করব?"], ["learner license hariye geche ki korbo?"]),
    18: ("learner_correction", "LEARNER; NAME|DOB", "CORRECT NIDCARD SPELLING",
         ["My name is wrong on my learner license"], ["লার্নার লাইসেন্সে নাম ভুল, ঠিক করব কীভাবে?"], ["learner license e nam vul ase"]),
    19: ("professional_direct", "PROFESSIONAL; DIRECT", "LEARNER",
         ["Can I get a professional license without a learner license?"], ["লার্নার ছাড়া সরাসরি পেশাদার লাইসেন্স করা যাবে?"], ["sorasori professional license kora jabe?"]),
    20: ("learner_rejected", "REJECTED", "LEARNER",
         ["My learner application got rejected"], ["লার্নার আবেদন বাতিল হয়ে গেছে, কী করব?"], ["learner abedon reject hoye geche"]),
    # ---- 3 eligibility --------------------------------------------------------------------
    21: ("eligibility", "ELIGIBILITY", "PROFESSIONAL NONPRO",
         ["What is the minimum age for a driving license?"], ["ড্রাইভিং লাইসেন্স করতে কত বছর বয়স লাগে?"], ["driving license korte koto boyos lage?"]),
    22: ("student", "STUDENT", "ELIGIBILITY",
         ["Can students get a driving license?"], ["ছাত্ররা কি ড্রাইভিং লাইসেন্স করতে পারবে?"], ["student hoye ki driving license kora jabe?"]),
    23: ("foreigner", "FOREIGNER", "ELIGIBILITY LIVE",
         ["Can a foreigner get a Bangladeshi driving license?"], ["বিদেশি নাগরিক কি বাংলাদেশে লাইসেন্স করতে পারবে?"], ["bideshi ra ki ekhane driving license korte pare?"]),
    24: ("no_nid", "NIDCARD; NOT_HAVE|NEED|MANDATORY", "",
         ["Is NID required for a driving license?"], ["এনআইডি ছাড়া লাইসেন্স করা যাবে?"], ["nid chara driving license kora jabe?"]),
    25: ("birth_certificate", "BIRTH_CERT", "NIDCARD NOT_HAVE USE",
         ["Can I use my birth certificate instead of NID for a driving license?"], ["জন্মনিবন্ধন দিয়ে লাইসেন্সের আবেদন করা যাবে?"], ["birth certificate diye driving license er apply kora jabe?"]),
    26: ("motorcycle_and_car", "TOGETHER|MORE_THAN_ONE; MOTORCYCLE|CAR|CATEGORY", "MOTORCYCLE CAR CATEGORY",
         ["Can I get bike and car license at the same time?"], ["মোটরসাইকেল ও গাড়ির লাইসেন্স একসাথে করা যাবে?"], ["bike ar car er license eksathe kora jabe?"]),
    27: ("disability", "DISABILITY", "ELIGIBILITY MEDICAL",
         ["Can a disabled person get a driving license?"], ["প্রতিবন্ধী ব্যক্তি কি লাইসেন্স পাবে?"], ["protibondhi hole driving license pabo?"]),
    28: ("medical_certificate", "MEDICAL", "MANDATORY NEED",
         ["Do I need a medical certificate for a driving license?"], ["লাইসেন্সের জন্য মেডিকেল সার্টিফিকেট লাগবে?"], ["driving license er jonno medical certificate lagbe?"]),
    29: ("know_driving_before_learner", "KNOW_DRIVE", "LEARNER BEFORE NEED",
         ["Must I know driving before applying for learner?"], ["গাড়ি চালানো না জানলে লার্নার করা যাবে?"], ["gari chalate na jante learner kora jabe?"]),
    30: ("other_district", "DISTRICT|LIVE", "ADDRESS PERM_PRES DISTRICT LIVE",
         ["Can I apply from another district?"], ["অন্য জেলা থেকে লাইসেন্সের আবেদন করা যাবে?"], ["onno jela theke driving license apply kora jabe?"],
        "CORRECT"),
    # ---- 4 documents & application issues ------------------------------------------------
    31: ("documents", "DOCUMENTS", "LEARNER NEED MANDATORY NIDCARD",
         ["Which papers do I need for a driving license?"], ["ড্রাইভিং লাইসেন্স করতে কী কী কাগজ লাগে?"], ["driving license korte ki ki kagoj lagbe?"]),
    32: ("documents_motorcycle", "DOCUMENTS; MOTORCYCLE", "NEED MANDATORY LEARNER",
         ["Papers needed for a bike license"], ["বাইকের লাইসেন্সের জন্য কী কাগজ লাগে?"], ["motorcycle license er jonno ki ki kagoj lage?"]),
    33: ("documents_professional", "DOCUMENTS; PROFESSIONAL", "NEED MANDATORY LEARNER",
         ["Papers needed for a professional license"], ["পেশাদার লাইসেন্সের জন্য কী কাগজ লাগে?"], ["professional license er jonno ki ki document lagbe?"]),
    34: ("original_documents", "ORIGINAL", "DOCUMENTS SUBMIT NEED UPLOAD BRING",
         ["Do I have to submit originals for a driving license?"], ["লাইসেন্সের জন্য মূল কাগজ জমা দিতে হবে?"], ["driving license er jonno original kagoj jama dite hobe?"]),
    35: ("nid_mismatch", "NIDCARD; MISMATCH", "CORRECT VERIFY",
         ["My NID details don't match my license application"], ["এনআইডির সাথে লাইসেন্সের আবেদনের তথ্য মিলছে না"], ["nid er sathe license application er tottho milche na"]),
    36: ("nid_under_correction", "NIDCARD; CORRECT", "ONGOING",
         ["My NID correction is pending, can I apply for a driving license?"], ["এনআইডি সংশোধন চলছে, লাইসেন্সের আবেদন করা যাবে?"], ["nid correction cholche, driving license apply korte parbo?"]),
    37: ("wrong_document_uploaded", "UPLOAD; DOCUMENTS|CORRECT", "CORRECT ACCIDENT SUBMIT DOCUMENTS",
         ["I uploaded the wrong document in my driving license application"], ["লাইসেন্সের আবেদনে ভুল ডকুমেন্ট আপলোড করেছি"], ["driving license application e vul document upload korechi"]),
    38: ("change_photo", "PHOTO; CORRECT|UPLOAD", "UPLOAD SUBMIT AFTER CORRECT",
         ["Can I change my photo on the driving license application?"], ["লাইসেন্সের আবেদনে ছবি পরিবর্তন করা যাবে?"], ["driving license application e chobi change kora jabe?"]),
    39: ("wrong_personal_info", "WRONG_INFO; PERSONAL", "",
         ["My personal details are wrong in my driving license application"], ["লাইসেন্সের আবেদনে ব্যক্তিগত তথ্য ভুল হয়েছে"], ["driving license application e personal info vul"]),
    40: ("application_incomplete", "INCOMPLETE", "STATUS WHY",
         ["My driving license application says incomplete"], ["লাইসেন্সের আবেদন অসম্পূর্ণ দেখাচ্ছে কেন?"], ["license application incomplete dekhacche keno?"]),
    # ---- 5 fees ---------------------------------------------------------------------------
    41: ("fee", "FEE", "LEARNER PAY PROFESSIONAL NONPRO MOBILE_BANKING",
         ["How much does a driving license cost?"], ["ড্রাইভিং লাইসেন্স করতে কত টাকা লাগে?"], ["driving license korte koto taka lage?"]),
    42: ("pay_online", "FEE|PAY; ONLINE", "PAY FEE MOBILE_BANKING",
         ["Can the license fee be paid online?"], ["লাইসেন্সের ফি অনলাইনে দেওয়া যায়?"], ["license er fee online e deya jay?"]),
    43: ("pay_bkash", "BKASH", "FEE PAY",
         ["Can I pay the license fee with bKash?"], ["বিকাশে লাইসেন্সের ফি দেওয়া যাবে?"], ["bkash diye license fee deya jabe?"]),
    44: ("pay_nagad", "NAGAD", "FEE PAY",
         ["Can I pay the license fee with Nagad?"], ["নগদে লাইসেন্সের ফি দেওয়া যাবে?"], ["nagad diye license fee deya jabe?"]),
    45: ("payment_deducted", "DEDUCTED", "PAY FEE",
         ["Money was taken but the license payment shows unpaid"], ["টাকা কেটেছে কিন্তু লাইসেন্সের পেমেন্ট দেখাচ্ছে না"], ["taka kete niyeche kintu payment update hoy nai"]),
    46: ("payment_receipt", "RECEIPT", "DOWNLOAD PAY FEE",
         ["Where do I get the license payment receipt?"], ["লাইসেন্সের পেমেন্টের রসিদ কোথায় পাব?"], ["license payment er roshid kivabe pabo?"]),
    47: ("learner_fee_included", "FEE; LEARNER; INCLUDED|FINAL", "INCLUDED FINAL",
         ["Does the final license fee include the learner fee?"], ["চূড়ান্ত ফিতে কি লার্নারের ফি ধরা থাকে?"], ["final fee er moddhe ki learner fee included?"]),
    48: ("fee_pro_vs_nonpro", "FEE; DIFFERENCE", "PROFESSIONAL NONPRO TOGETHER PRO_TO_NONPRO NONPRO_TO_PRO",
         ["Is the professional license fee different from the non-professional fee?"], ["পেশাদার আর অপেশাদার লাইসেন্সের ফি কি আলাদা?"], ["professional ar non professional license er fee ki alada?"]),
    49: ("fee_after_fail", "FEE|ADDITIONAL|PAY; FAIL|RETAKE", "ADDITIONAL FEE PAY NEED AGAIN TEST",
         ["Is there an extra fee to retake the driving test after failing?"], ["ড্রাইভিং পরীক্ষায় ফেল করলে আবার টাকা দিতে হবে?"], ["driving test e fail korle abar fee dite hobe?"]),
    50: ("refund", "REFUND", "REJECTED FEE",
         ["Will I get my money back if my license application is cancelled?"], ["আবেদন বাতিল হলে টাকা ফেরত পাব?"], ["application cancel hole taka ferot pabo?"]),
    # ---- 6 test ---------------------------------------------------------------------------
    51: ("test", "TEST", "WRITTEN ORAL",
         ["How does the driving test work?"], ["ড্রাইভিং পরীক্ষা কীভাবে হয়?"], ["driving test kivabe hoy?"]),
    52: ("written_question_types", "QUESTION_TYPE", "WRITTEN TEST ORAL",
         ["What kind of questions come in the written driving test?"], ["লিখিত পরীক্ষায় কেমন প্রশ্ন আসে?"], ["likhito porikkhay ki dhoroner proshno ase?"]),
    53: ("written_topics", "TOPICS", "WRITTEN TEST INCLUDED",
         ["What is the syllabus of the driving license written exam?"], ["লিখিত পরীক্ষার সিলেবাস কী?"], ["likhito porikkhar syllabus ki?"]),
    54: ("written_language", "LANGUAGE", "WRITTEN TEST",
         ["Can I take the written driving test in English?"], ["লিখিত পরীক্ষা ইংরেজিতে দেওয়া যাবে?"], ["written test ki english e dewa jabe?"]),
    55: ("practical_test", "PRACTICAL", "TEST",
         ["What happens in the practical driving test?"], ["প্র্যাকটিক্যাল পরীক্ষায় কী করতে হয়?"], ["practical test e ki korte hoy?"]),
    56: ("bring_on_test_day", "BRING", "TEST DOCUMENTS",
         ["What do I need to take to the driving test?"], ["পরীক্ষার দিন সাথে কী নিতে হবে?"], ["test er din sathe ki ki nite hobe?"]),
    57: ("fail_written", "FAIL; WRITTEN", "TEST",
         ["I failed the written test, what now?"], ["লিখিত পরীক্ষায় ফেল করেছি, এখন কী?"], ["likhito porikkhay fail korle ki hobe?"]),
    58: ("fail_practical", "FAIL; PRACTICAL", "TEST",
         ["I failed the practical test, what now?"], ["প্র্যাকটিক্যালে ফেল করলে কী হবে?"], ["practical e fail korle ki hobe?"]),
    59: ("test_result", "RESULT", "TEST PASS VERIFY",
         ["Where can I see my driving test result?"], ["পরীক্ষার রেজাল্ট কোথায় দেখব?"], ["driving test er result kivabe dekhbo?"]),
    60: ("retake_after_fail", "FAIL|RETAKE", "TEST AGAIN",
         ["Can I sit the driving test again if I fail?"], ["ফেল করলে আবার পরীক্ষা দেওয়া যাবে?"], ["fail korle abar porikkha dite parbo?"]),
    # ---- 7 status & delivery ---------------------------------------------------------------
    61: ("status", "STATUS", "VERIFY",
         ["How do I check my driving license application?"], ["লাইসেন্সের আবেদনের স্ট্যাটাস কীভাবে দেখব?"], ["driving license er status kivabe check korbo?"]),
    62: ("time", "TIME", "SMARTCARD DELIVERY NEW",
         ["How many days does it take to get a driving license?"], ["লাইসেন্স পেতে কতদিন লাগে?"], ["driving license pete koto din lage?"]),
    63: ("track_delivery", "TRACK|DELIVERY", "",
         ["How can I find out where my smart card is?"], ["স্মার্ট কার্ড কোথায় আছে কীভাবে জানব?"], ["smart card delivery track korbo kivabe?"]),
    64: ("card_not_arrived", "NOT_ARRIVED|DELAY", "DELIVERY TIME YEARS DELAY",
         ["I still haven't received my driving license card"], ["এখনো লাইসেন্স কার্ড পাইনি"], ["ekhono driving license card pai nai"]),
    65: ("temporary_license", "TEMPORARY", "DOWNLOAD PASS TEST DIGITAL",
         ["Is there a temporary license after passing the test?"], ["পাস করার পর অস্থায়ী লাইসেন্স পাওয়া যায়?"], ["pass korar por temporary license download kora jay?"]),
    66: ("card_spelling_mistake", "SPELLING; CARD|PRINTED", "CORRECT NAME DOWNLOAD PRINTED",
         ["My license card has a spelling error"], ["লাইসেন্স কার্ডে নামের বানান ভুল এসেছে"], ["license card e banan vul"]),
    67: ("card_damaged", "DAMAGED; CARD", "DUPLICATE",
         ["My license card is broken"], ["লাইসেন্স কার্ড ভেঙে গেছে"], ["license card nosto hoye geche"]),
    68: ("collect_on_behalf", "SOMEONE_ELSE", "",
         ["Can my brother collect my license card?"], ["অন্য কেউ কি আমার লাইসেন্স কার্ড তুলতে পারবে?"], ["onno keu ki amar license card tulte parbe?"]),
    69: ("duplicate_card", "DUPLICATE", "",
         ["How do I get a duplicate driving license?"], ["ডুপ্লিকেট লাইসেন্স কীভাবে পাব?"], ["duplicate license kivabe pabo?"]),
    70: ("submitted_twice", "TWICE", "ACCIDENT SUBMIT",
         ["I submitted my driving license application twice"], ["ভুল করে দুইবার আবেদন করে ফেলেছি"], ["vul kore duibar abedon kore felechi"]),
    # ---- 8 renewal & lost -----------------------------------------------------------------
    71: ("renewal", "RENEW|EXPIRED", "",
         ["How do I renew my driving license?"], ["ড্রাইভিং লাইসেন্স নবায়ন করব কীভাবে?"], ["driving license renew korbo kivabe?"]),
    72: ("lost_or_damaged", "LOST|DAMAGED", "DUPLICATE GD",
         ["I lost my driving license"], ["ড্রাইভিং লাইসেন্স হারিয়ে গেছে"], ["driving license hariye geche ki korbo?"]),
    73: ("check_expiry_date", "EXPIRY_DATE|VALIDITY", "VERIFY TIME",
         ["When does my driving license expire?"], ["আমার লাইসেন্সের মেয়াদ কবে শেষ হবে?"], ["amar license er meyad kobe sesh?"]),
    74: ("drive_expired", "DRIVE; EXPIRED", "",
         ["Is it legal to drive with an expired license?"], ["মেয়াদ শেষ লাইসেন্স দিয়ে গাড়ি চালানো যাবে?"], ["meyad sesh license diye gari chalano jabe?"]),
    75: ("renew_how_early", "RENEW; EARLY", "EXPIRED TIME",
         ["How long before expiry can I renew?"], ["মেয়াদ শেষ হওয়ার আগে কবে নবায়ন করা যায়?"], ["meyad sesh howar koto din age renew kora jay?"]),
    76: ("renewal_documents", "RENEW; DOCUMENTS", "NEED MANDATORY ELIGIBILITY EXPIRED",
         ["Which papers are needed to renew a driving license?"], ["লাইসেন্স নবায়নে কী কী কাগজ লাগে?"], ["license renew korte ki ki kagoj lagbe?"]),
    77: ("renewal_test", "RENEW; TEST|RETAKE", "AGAIN NEED PROFESSIONAL PRACTICAL",
         ["Is a driving test needed to renew my license?"], ["নবায়নের সময় কি আবার পরীক্ষা দিতে হয়?"], ["renew korte ki abar test dite hobe?"]),
    78: ("renew_after_years", "RENEW|EXPIRED; YEARS", "RENEW EXPIRED",
         ["My license expired years ago, can I still renew it?"], ["অনেক বছর আগে মেয়াদ শেষ হয়েছে, নবায়ন করা যাবে?"], ["onek bochor age meyad sesh hoyeche, renew kora jabe?"]),
    79: ("expired_abroad", "ABROAD; EXPIRED|RENEW", "RENEW EXPIRED LIVE",
         ["My license expired while I'm living abroad"], ["বিদেশে থাকা অবস্থায় লাইসেন্সের মেয়াদ শেষ হয়ে গেছে"], ["bideshe thaka obosthay license er meyad sesh hoye geche"]),
    80: ("renew_online", "RENEW; ONLINE", "EXPIRED",
         ["Is online driving license renewal possible?"], ["অনলাইনে লাইসেন্স নবায়ন করা যায়?"], ["online e license renew kora jay?"]),
    # ---- 9 categories ---------------------------------------------------------------------
    81: ("categories", "CATEGORY", "MOTORCYCLE LIGHT HEAVY MEDIUM MORE_THAN_ONE CAR",
         ["What types of driving licenses are there?"], ["ড্রাইভিং লাইসেন্স কত ধরনের?"], ["driving license koto dhoroner?"]),
    82: ("professional_vs_nonpro", "DIFFERENCE; PROFESSIONAL|NONPRO", "PROFESSIONAL NONPRO TOGETHER PRO_TO_NONPRO NONPRO_TO_PRO",
         ["Professional vs non-professional license"], ["পেশাদার আর অপেশাদার লাইসেন্সের পার্থক্য কী?"], ["professional ar non professional license er parthokko ki?"]),
    83: ("nonpro_to_pro", "NONPRO_TO_PRO", "NONPRO PROFESSIONAL CONVERT CORRECT UPGRADE",
         ["How do I change my non-professional license to professional?"], ["অপেশাদার লাইসেন্স পেশাদার করা যাবে?"], ["non professional license ke professional e convert kora jabe?"]),
    84: ("light_to_heavy", "LIGHT|UPGRADE; HEAVY|MEDIUM", "LIGHT UPGRADE CORRECT CONVERT MEDIUM",
         ["How can I upgrade from light to heavy license?"], ["হালকা থেকে ভারী লাইসেন্সে যাওয়া যায়?"], ["light theke heavy license e upgrade kora jabe?"]),
    85: ("add_category", "ADD", "CATEGORY MOTORCYCLE CAR LIGHT HEAVY MEDIUM NEW",
         ["How do I add a motorcycle to my car license?"], ["লাইসেন্সে নতুন ক্যাটাগরি যোগ করব কীভাবে?"], ["license e notun category add korbo kivabe?"]),
    86: ("pro_to_nonpro", "PRO_TO_NONPRO", "NONPRO PROFESSIONAL CONVERT CORRECT",
         ["Can a professional license be converted to non-professional?"], ["পেশাদার লাইসেন্স অপেশাদার করা যাবে?"], ["professional license ke non professional kora jabe?"]),
    87: ("valid_abroad", "ABROAD", "VALID INTERNATIONAL DRIVE USE LIVE",
         ["Can I drive abroad with a Bangladeshi license?"], ["বাংলাদেশি লাইসেন্স দিয়ে বিদেশে চালানো যাবে?"], ["bangladeshi license bideshe cholbe?"]),
    88: ("motorcycle_with_car_license", "DRIVE; MOTORCYCLE; CAR|VEHICLE|LIGHT", "CAR LIGHT",
         ["Can a car license holder ride a motorcycle?"], ["কার লাইসেন্স দিয়ে বাইক চালানো যাবে?"], ["car license diye bike chalano jabe?"]),
    89: ("private_with_professional", "DRIVE; PROFESSIONAL", "PRIVATE CAR",
         ["Can I drive my own car with a professional license?"], ["পেশাদার লাইসেন্স দিয়ে প্রাইভেট কার চালানো যাবে?"], ["professional license diye private car chalano jabe?"]),
    90: ("light_vs_heavy", "DIFFERENCE; LIGHT|HEAVY|MEDIUM", "LIGHT HEAVY MEDIUM",
         ["Light vehicle vs heavy vehicle license"], ["হালকা আর ভারী যানবাহনের লাইসেন্সের পার্থক্য"], ["light ar heavy license er parthokko ki?"]),
    # ---- 10 correction & special cases ----------------------------------------------------------
    91: ("name_change", "NAME; CORRECT|SPELLING", "CORRECT SPELLING NIDCARD",
         ["My name is wrong on my driving license"], ["লাইসেন্সে নাম ভুল আছে, ঠিক করব কীভাবে?"], ["license e nam vul, thik korbo kivabe?"]),
    92: ("info_update", "ADDRESS|INFO|DOB; CORRECT", "ADDRESS DOB NIDCARD",
         ["How do I change my address on my driving license?"], ["লাইসেন্সে ঠিকানা পরিবর্তন করব কীভাবে?"], ["license er address change korbo kivabe?"]),
    93: ("permanent_present_address", "PERM_PRES", "ADDRESS CORRECT",
         ["Can I update my permanent address on my license?"], ["লাইসেন্সে স্থায়ী ঠিকানা বদলানো যাবে?"], ["license e sthayi thikana change kora jabe?"]),
    94: ("mobile_number", "MOBILE", "CORRECT ADD",
         ["How do I update the phone number on my driving license?"], ["লাইসেন্সের মোবাইল নম্বর বদলাব কীভাবে?"], ["license er mobile number change korbo kivabe?"]),
    95: ("suspended", "SUSPENDED", "REJECTED",
         ["My driving license has been suspended"], ["আমার লাইসেন্স স্থগিত করা হয়েছে"], ["amar license suspend kore diyeche"]),
    96: ("missed_test", "MISS", "TEST",
         ["I missed my driving test date"], ["পরীক্ষার দিন যেতে পারিনি, কী করব?"], ["driving test miss kore felechi"]),
    97: ("expedite", "EARLIER; TEST", "APPLY RESCHEDULE",
         ["Can I take the driving test earlier than scheduled?"], ["নির্ধারিত তারিখের আগে পরীক্ষা দেওয়া যাবে?"], ["test ta agei dite chai, ki korbo?"]),
    98: ("reschedule", "RESCHEDULE", "TEST CORRECT MISS",
         ["How do I change my driving test date?"], ["পরীক্ষার তারিখ পরিবর্তন করব কীভাবে?"], ["test er date change korbo kivabe?"]),
    99: ("wrong_info_application", "WRONG_INFO", "ACCIDENT",
         ["I gave wrong information in my driving license application"], ["লাইসেন্সের আবেদনে ভুল তথ্য দিয়েছি"], ["license application e vul tottho diyechi"]),
    100: ("complaint", "COMPLAIN", "PROBLEM",
          ["How do I complain about BRTA?"], ["বিআরটিএর বিরুদ্ধে অভিযোগ কোথায় করব?"], ["brta niye obhijog kothay korbo?"]),
    101: ("portal_password", "PASSWORD|LOGIN|OTP", "FORGOT OTP LOGIN MOBILE",
          ["I can't log in to the BSP portal, forgot my password"], ["বিআরটিএ পোর্টালের পাসওয়ার্ড মনে নেই"], ["bsp er password vule gechi"]),
}


def split_concepts(s: str) -> list[str]:
    return [c for c in s.split() if c]


def main():
    bank = json.loads((DL / "questions_100.json").read_text(encoding="utf-8"))
    existing = json.loads((DL / "source" / "answers_existing_16.json").read_text(encoding="utf-8"))
    # Answers the owner explicitly supplied to replace a question's active answer.
    replacements = {k: v for k, v in json.loads((DL / "source" / "answers_replacements.json")
                                                .read_text(encoding="utf-8")).items() if not k.startswith("_")}
    new = {lang: json.loads((DL / f"answers_{lang}.json").read_text(encoding="utf-8")) for lang in ("en", "bn")}

    faqs, inactive = [], {}
    for cat in bank["categories"]:
        for q in cat["questions"]:
            qid = q["id"]
            intent, req, opt, alt_en, alt_bn, alt_bl = SPEC[qid][:6]
            forbid = SPEC[qid][6] if len(SPEC[qid]) > 6 else ""
            key = q.get("existing_answer_key")
            if str(qid) in replacements:
                rep = replacements[str(qid)]
                if "file_en" in rep:
                    # the owner's answer kept as a file, with its own bold title as the heading
                    ans_en = (DL / "source" / rep["file_en"]).read_text(encoding="utf-8").strip()
                    ans_bn = (DL / "source" / rep["file_bn"]).read_text(encoding="utf-8").strip()
                else:
                    ans_en = f"**{q['en']}**\n\n{rep['en']}"
                    ans_bn = f"**{q['bn']}**\n\n{rep['bn']}"
                source = f"replacement:{rep['supplied']}"
                inactive[qid] = ("previous answer (" + (f"existing:{key}" if key else "answers_*.json")
                                 + ") kept in its source file, not used")
            elif key:
                ans_en, ans_bn, source = existing[key]["en"], existing[key]["bn"], f"existing:{key}"
                if str(qid) in new["en"]:
                    inactive[qid] = "answers_en.json / answers_bn.json (newer alternative, not used)"
            else:
                assert str(qid) in new["en"] and str(qid) in new["bn"], f"Q{qid}: no answer"
                ans_en = f"**{q['en']}**\n\n{new['en'][str(qid)]}"
                ans_bn = f"**{q['bn']}**\n\n{new['bn'][str(qid)]}"
                source = "answers_en.json/answers_bn.json"
            required = [[c.strip() for c in slot.split("|") if c.strip()] for slot in req.split(";")]
            optional = sorted(set(split_concepts(opt)) - {c for s in required for c in s})
            for c in [c for s in required for c in s] + optional + split_concepts(forbid):
                assert c in CONCEPT_KIND, f"Q{qid}: unknown concept {c}"
            faqs.append({
                "id": qid, "category": cat["code"], "category_en": cat["title_en"], "category_bn": cat["title_bn"],
                "intent": intent, "question_en": q["en"], "question_bn": q["bn"],
                "answer_en": ans_en, "answer_bn": ans_bn, "answer_source": source,
                "match": {"required": required, "optional": optional, "forbid": split_concepts(forbid)},
                "alt_expressions": {"en": alt_en, "bn": alt_bn, "banglish": alt_bl},
            })
    assert sorted(f["id"] for f in faqs) == list(range(1, len(faqs) + 1))
    assert len({f["intent"] for f in faqs}) == len(faqs), "intent slugs must be unique"
    doc = {
        "version": 1,
        "description": f"{len(faqs)} driving-license FAQ questions with their active answers and intent-matching specs. "
                       "Built by scripts/build_dl_faq_dataset.py; concepts are defined in app/retrieval/dl_lexicon.py.",
        "inactive_alternatives": {str(k): v for k, v in sorted(inactive.items())},
        "categories": [{"code": c["code"], "title_en": c["title_en"], "title_bn": c["title_bn"],
                        "question_ids": [q["id"] for q in c["questions"]]} for c in bank["categories"]],
        "faqs": faqs,
    }
    OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    n_existing = sum(1 for f in faqs if f["answer_source"].startswith("existing"))
    print("replaced answers:", sorted(int(k) for k in replacements))
    print(f"wrote {OUT.relative_to(ROOT)}: {len(faqs)} FAQs, {n_existing} existing answers kept, "
          f"{len(faqs) - n_existing} new answers, {len(inactive)} inactive alternatives: {sorted(inactive)}")


if __name__ == "__main__":
    main()
