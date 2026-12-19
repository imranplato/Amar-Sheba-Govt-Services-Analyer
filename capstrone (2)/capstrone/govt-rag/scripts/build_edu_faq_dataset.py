# -*- coding: utf-8 -*-
"""Builds data/education_faq/edu_faq_105.json -- the 105 Education Certificate
FAQ questions, their active English + Bangla answers, and intent specs (same
DSL as the NID, driving-license and Online GD builders; concepts in
app/retrieval/edu_lexicon.py).

Canonical meaning of each question = the ENGLISH bank question
(data/education_faq/questions_105.json). The Bangla bank list asks something
else for about half the numbers, so:
  * a Bangla bank question is used as a matching phrase, and as the Bangla
    answer's heading, only where it means the same as the English one
    (BN_SAME_MEANING); otherwise the heading is the owner's own Bangla
    wording from the answer batch (Q93, Q98) or, failing that, the English
    question;
  * every question also gets Bangla / Banglish phrasings of its English
    meaning (SPEC).

Answers (never rewritten; a bold heading with the question is added on top):
  1. the owner's answers -- data/education_faq/answers_en.json / answers_bn.json
     (scripts/parse_edu_answers.py), 25 questions;
  2. otherwise ONE existing knowledge-base record chosen by meaning --
     data/education_faq/source/kb_answer_map.json -> its content_en /
     content_bn (data/processed/kb_chunks_all.json).
Questions with neither are reported (none at the time of writing).

Run:  python scripts/parse_edu_answers.py && python scripts/build_edu_faq_dataset.py
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.retrieval.edu_lexicon import CONCEPT_KIND  # noqa: E402
from app.retrieval.edu_faq import FULL_FORM_FAQ, full_forms_text  # noqa: E402

EDU = ROOT / "data" / "education_faq"
KB = ROOT / "data" / "processed" / "kb_chunks_all.json"
OUT = EDU / "edu_faq_105.json"

# Bangla bank questions whose meaning is the same as the English bank question.
BN_SAME_MEANING = set(range(1, 6)) | set(range(7, 15)) | {19, 30, 31, 33, 56, 64, 65} | set(range(66, 78)) \
    | {83, 84, 92, 96, 97, 100} | set(range(101, 106)) | {106}
# English bank question -> the Bangla bank number whose wording asks the same thing
# (Bangla Q43 "শিক্ষাগত সনদে বাবার নাম ভুল থাকলে..." = English Q38; Bangla Q44 = English Q39).
BN_HEADING_FROM = {38: 43, 39: 44}
# Questions outside the 105-question bank that the owner supplied answers for (own name on a
# JSC / PSC certificate). Matched like the others; NOT shown in the "all questions" list.
EXTRA_QUESTIONS = {
    107: ("3", "How can I correct my name on a JSC certificate?", "জেএসসি সনদে নিজের নাম কীভাবে সংশোধন করব?"),
    108: ("3", "How can I correct my name on a PSC certificate?", "পিএসসি সনদে নিজের নাম কীভাবে সংশোধন করব?"),
    # the knowledge base's certificate-correction complete-process record, asked by students or teachers
    109: ("3", "What is the complete process for correcting a name or details on an education certificate?",
          "শিক্ষা সনদে নাম বা তথ্য সংশোধনের সম্পূর্ণ প্রক্রিয়া কী?"),
    110: ("5", "How can I correct my date of birth on all my educational certificates?",
          "আমি আমার সব শিক্ষাগত সার্টিফিকেটে জন্মতারিখ কীভাবে সংশোধন করব?"),
}
# FAQ answered by an existing knowledge-base record, shown exactly as retrieval shows it
# (stored question, answer, "Source: [E1]") -- see app/pipeline._edu_record_result.
KB_RECORD_ANSWER = {109: "qa_74570f2b4b9f"}
# Bangla answer headings written for questions whose Bangla bank wording asks something else
BN_HEADING_TEXT = {
    36: "এসএসসি সনদে নিজের নাম কীভাবে সংশোধন করব?",
    37: "এইচএসসি সনদে নিজের নাম কীভাবে সংশোধন করব?",
    107: EXTRA_QUESTIONS[107][2], 108: EXTRA_QUESTIONS[108][2],
    109: "শিক্ষা সনদে নাম বা তথ্য সংশোধনের সম্পূর্ণ প্রক্রিয়া কী? সংক্ষেপে বলুন।",   # the record's own Bangla question
}
# The same question asked twice in the bank (identical meaning and answer).
DUPLICATE_OF = {76: 51, 77: 52}

LV = "PSC JSC SSC HSC"
FIX = "CORRECT WRONG CHANGE"

# id: (intent, required, optional, [alt en], [alt bn], [alt banglish], forbid)
SPEC = {
    # ---- 1 basic information ------------------------------------------------------
    1: ("certificate_types", "TYPES", "ISSUE",
        ["What kinds of certificates do education boards give?"], ["শিক্ষা বোর্ড কী কী ধরনের সনদ দেয়?"],
        ["bangladeshe ki ki dhoroner shikkhagoto sonod ache?"]),
    2: ("board_for_ssc_hsc", "RESPONSIBLE|ISSUE; SSC|HSC", "",
        ["Who issues SSC and HSC certificates?"], ["এসএসসি ও এইচএসসি সার্টিফিকেট কোন বোর্ড দেয়?"], ["ssc hsc certificate kon board dey?"]),
    3: ("marksheet_transcript_certificate", "DIFFERENCE; MARKSHEET|TRANSCRIPT", "MARKSHEET TRANSCRIPT",
        ["Is a marksheet the same as a certificate?"], ["মার্কশিট আর সার্টিফিকেট কি একই জিনিস?"], ["marksheet ar certificate er parthokko ki?"]),
    4: ("provisional_vs_original", "PROVISIONAL", "ORIGINAL DIFFERENCE",
        ["What is a provisional certificate?"], ["প্রভিশনাল সার্টিফিকেট কী?"], ["provisional certificate ki?"]),
    5: ("what_is_transcript", "TRANSCRIPT", "",
        ["What does an academic transcript contain?"], ["ট্রান্সক্রিপ্ট মানে কী?"], ["academic transcript ki jinis?"]),
    6: ("what_is_registration_card", "REG_CARD", "", ["What is a registration card?"], ["রেজিস্ট্রেশন কার্ড কী?"],
        ["registration card ki?"], "CORRECT WRONG CHANGE"),
    7: ("what_is_registration_number", "REG_NUMBER", "", ["What is a registration number used for?"], ["রেজিস্ট্রেশন নম্বর কী কাজে লাগে?"],
        ["registration number ki?"], "CORRECT WRONG CHANGE"),
    8: ("what_is_roll_number", "ROLL", "WHY_IMPORTANT", ["What is an exam roll number?"], ["রোল নম্বর কেন গুরুত্বপূর্ণ?"],
        ["roll number ki?"], "CORRECT WRONG CHANGE"),
    9: ("ssc_vs_dakhil", "DAKHIL", "SSC DIFFERENCE MADRASA", ["Is Dakhil equal to SSC?"], ["দাখিল আর এসএসসির পার্থক্য কী?"],
        ["ssc ar dakhil er parthokko ki?"]),
    10: ("hsc_vs_alim", "ALIM", "HSC DIFFERENCE MADRASA", ["Is Alim the same as HSC?"], ["আলিম ও এইচএসসির মধ্যে তফাত কী?"],
         ["hsc ar alim er parthokko ki?"]),
    11: ("number_of_boards", "HOW_MANY; BOARD", "", ["What is the total number of education boards?"], ["দেশে কয়টা শিক্ষা বোর্ড আছে?"],
         ["bangladeshe koyti shikkha board ache?"]),
    12: ("madrasa_board", "MADRASA|RESPONSIBLE", "ISSUE DAKHIL ALIM OFFICIAL_INFO", ["Which board conducts Dakhil and Alim exams?"],
         ["মাদ্রাসা শিক্ষা বোর্ড কী কাজ করে?"], ["madrasa board ki?"]),
    13: ("technical_board", "TECHNICAL", "RESPONSIBLE ISSUE OFFICIAL_INFO", ["Which board handles vocational exams?"],
         ["কারিগরি শিক্ষা বোর্ড কী?"], ["karigori shikkha board ki?"]),
    14: ("collect_years_later", "COLLECT; YEARS_LATER", "ORIGINAL AFTER_PASS " + LV,
         ["Can I still collect my certificate many years after the exam?"], ["অনেক বছর পর কি সনদ তোলা যাবে?"],
         ["onek bochor por ki certificate tola jabe?"], "CORRECT"),
    15: ("official_information", "OFFICIAL_INFO", "", ["What is the official website of the education board?"],
         ["শিক্ষা বোর্ডের অফিসিয়াল ওয়েবসাইট কোনটি?"], ["education board er official website ki?"]),
    106: ("abbreviation_full_forms", "PSC|JSC|SSC|HSC|CHAIN; FULL_FORM|DEFINITION", "", [
        "What is the full form of SSC?", "What is the full form of HSC?", "What is the full form of JSC?", "What is the full form of PSC?",
        "What do SSC and HSC stand for?", "What are the full forms of SSC, HSC, JSC and PSC?", "What does SSC mean?", "What does HSC mean?",
        "What does JSC mean?", "What does PSC mean?"], [
        "SSC-এর পূর্ণরূপ কী?", "HSC-এর পূর্ণরূপ কী?", "JSC-এর পূর্ণরূপ কী?", "PSC-এর পূর্ণরূপ কী?", "SSC ও HSC বলতে কী বোঝায়?",
        "SSC, HSC, JSC এবং PSC-এর পূর্ণরূপ কী?"], [
        "SSC er full meaning ki?", "HSC er full meaning ki?", "JSC er full meaning ki?", "PSC er full meaning ki?", "SSC HSC er full form ki?",
        "SSC JSC er meaning ki?", "SSC HSC JSC PSC er full meaning ki?"], "ORIGINAL"),
    # ---- 2 application, collection and duplicate -------------------------------------------
    16: ("original_ssc", "SSC; ORIGINAL|COLLECT", "", ["How do I get my original SSC certificate?"], ["এসএসসির মূল সনদ কীভাবে তুলব?"],
         ["ssc er original certificate kivabe tulbo?"], "CORRECT"),
    17: ("original_hsc", "HSC; ORIGINAL|COLLECT", "", ["How do I get my original HSC certificate?"], ["এইচএসসির মূল সনদ কীভাবে সংগ্রহ করব?"],
         ["hsc er original certificate kivabe pabo?"], "CORRECT"),
    18: ("collect_original", "COLLECT", "ORIGINAL", ["Where do I collect my original certificate?"], ["মূল সনদ কোথা থেকে সংগ্রহ করব?"],
         ["original certificate kivabe songroho korbo?"], "CORRECT"),
    19: ("documents_to_collect", "DOCUMENTS; COLLECT", "ORIGINAL NEED", ["What papers do I need to pick up my certificate?"],
         ["সনদ তুলতে কী কী কাগজ লাগে?"], ["certificate tulte ki ki kagoj lagbe?"], "CORRECT"),
    20: ("someone_else_collect", "SOMEONE_ELSE|IN_PERSON", "COLLECT ORIGINAL", ["Can my brother collect my certificate for me?"],
         ["অন্য কেউ কি আমার সনদ তুলতে পারবে?"], ["onno keu ki amar certificate tulte parbe?"]),
    21: ("duplicate_ssc", "DUPLICATE; SSC", "LOST ORIGINAL COLLECT", ["How do I get a duplicate SSC certificate?"],
         ["এসএসসির ডুপ্লিকেট সার্টিফিকেট কীভাবে পাব?"], ["ssc er duplicate certificate kivabe pabo?"]),
    22: ("duplicate_hsc", "DUPLICATE; HSC", "LOST ORIGINAL COLLECT", ["How do I get a duplicate HSC certificate?"],
         ["এইচএসসির ডুপ্লিকেট সার্টিফিকেট কীভাবে তুলব?"], ["hsc er duplicate certificate kivabe tulbo?"]),
    23: ("lost_original", "LOST|DUPLICATE", "ORIGINAL COLLECT " + LV, ["I lost my certificate, what should I do?"],
         ["আমার শিক্ষাগত সনদ হারিয়ে গেছে, কী করব?"], ["amar certificate hariye geche ki korbo?"]),
    24: ("gd_for_duplicate", "GD; NEED|DUPLICATE", "LOST", ["Do I need a GD to get a duplicate certificate?"],
         ["ডুপ্লিকেট সার্টিফিকেটের জন্য কি জিডি লাগে?"], ["duplicate certificate er jonno gd lagbe?"]),
    25: ("duplicate_documents", "DOCUMENTS; DUPLICATE", "NEED LOST COLLECT", ["Which documents do I need for a duplicate certificate?"],
         ["ডুপ্লিকেট সনদের জন্য কী কী কাগজপত্র লাগে?"], ["duplicate certificate er jonno ki ki kagoj lagbe?"]),
    26: ("duplicate_fee", "FEE; DUPLICATE", "LOST COLLECT", ["What is the fee for a duplicate certificate?"],
         ["ডুপ্লিকেট সার্টিফিকেট তুলতে কত টাকা লাগে?"], ["duplicate certificate er fee koto?"]),
    27: ("pay_fee", "PAY", "FEE ONLINE", ["How do I pay the certificate fee?"], ["সনদের আবেদন ফি কীভাবে পরিশোধ করব?"],
         ["certificate er fee kivabe pay korbo?"]),
    28: ("duplicate_time", "TIME; DUPLICATE", "COLLECT LOST", ["How many days does a duplicate certificate take?"],
         ["ডুপ্লিকেট সার্টিফিকেট পেতে কত দিন লাগে?"], ["duplicate certificate pete koto din lage?"]),
    29: ("application_status", "STATUS", "COLLECT ONLINE", ["How do I track my certificate application?"],
         ["সার্টিফিকেটের আবেদনের অবস্থা কীভাবে জানব?"], ["certificate application er status kivabe dekhbo?"], "CORRECT"),
    30: ("duplicate_marksheet", "MARKSHEET; DUPLICATE|LOST|NEW", "COLLECT", ["I lost my marksheet, how do I get a new one?"],
         ["মার্কশিট হারিয়ে গেলে নতুন মার্কশিট কীভাবে পাব?"], ["marksheet hariye gele ki korbo?"]),
    31: ("duplicate_transcript", "TRANSCRIPT; DUPLICATE|LOST|DAMAGED", "COLLECT NEW", ["How do I get a copy of a lost transcript?"],
         ["ট্রান্সক্রিপ্ট হারিয়ে গেলে কী করব?"], ["transcript hariye gele duplicate kivabe pabo?"]),
    32: ("institution_closed", "CLOSED", "COLLECT", ["My school has closed down, how can I get my certificate?"],
         ["আমার স্কুল বন্ধ হয়ে গেছে, সার্টিফিকেট কীভাবে পাব?"], ["amar college bondho hoye geche, certificate kivabe pabo?"]),
    33: ("collect_from_board_office", "BOARD_OFFICE", "COLLECT ONLINE", ["Can I get my certificate directly from the board office?"],
         ["শিক্ষা বোর্ড অফিস থেকে কি সরাসরি সনদ তোলা যায়?"], ["board office theke ki certificate tola jay?"]),
    34: ("damaged_certificate", "DAMAGED", "ORIGINAL NEW DUPLICATE", ["My certificate got torn, what should I do?"],
         ["সার্টিফিকেট নষ্ট হয়ে গেলে কী করব?"], ["certificate chire geche ki korbo?"]),
    35: ("unreadable_certificate", "UNREADABLE", "ORIGINAL NEW DUPLICATE", ["The text on my certificate has faded, can I get a new one?"],
         ["সনদের লেখা অস্পষ্ট হয়ে গেলে নতুন সনদ পাওয়া যাবে?"], ["certificate er lekha osposto hoye geche, notun pabo?"]),
    # ---- 3 name correction -----------------------------------------------------------
    36: ("name_ssc", "NAME; SSC", FIX + " SPELLING", ["My name is wrong on my SSC certificate"], ["এসএসসি সনদে আমার নাম ভুল, কীভাবে ঠিক করব?"],
         ["ssc certificate e amar nam vul, ki korbo?"]),
    37: ("name_hsc", "NAME; HSC", FIX + " SPELLING", ["My name is wrong on my HSC certificate"], ["এইচএসসি সনদে নিজের নাম ভুল হলে কী করব?"],
         ["hsc certificate e amar nam vul ache"]),
    107: ("name_jsc", "NAME; JSC", FIX + " SPELLING", ["My name is wrong on my JSC certificate"], ["জেএসসি সনদে আমার নাম ভুল, কী করব?"],
          ["jsc certificate e amar nam vul"]),
    108: ("name_psc", "NAME; PSC", FIX + " SPELLING", ["My name is wrong on my PSC certificate"], ["পিএসসি সনদে আমার নাম ভুল, কী করব?"],
          ["psc certificate e amar nam vul"]),
    # complete process (Stage 1 application through the institution, Stage 2 retrieval) -- the
    # alternative phrasings are the project owner's teacher / student variations, verbatim
    109: ("complete_correction_process", "CORRECT|CHANGE; PROCESS|TEACHER|STUDENT|APPLY", "NAME INFO TEACHER STUDENT WRONG ONLINE",
          ["Certificate correction complete process",
           "I am a teacher. Tell me the complete process of certificate correction.",
           "I am a teacher. How can I help a student correct an education certificate?",
           "As a teacher, I want to know the complete certificate correction process.",
           "I am a school teacher. How can a student's certificate be corrected?",
           "I am a college teacher. What is the complete process for correcting an academic certificate?",
           "As a teacher, explain the complete process of education certificate correction.",
           "I work at a school. Tell me how to apply for certificate correction.",
           "I am a head teacher. How can I submit a student's certificate correction application?"],
          ["আমি একজন শিক্ষক। সার্টিফিকেট সংশোধনের সম্পূর্ণ প্রক্রিয়াটি জানাবেন?",
           "আমি একজন শিক্ষক। একজন শিক্ষার্থীর সার্টিফিকেট কীভাবে সংশোধন করতে পারি?",
           "শিক্ষক হিসেবে সার্টিফিকেট সংশোধনের সম্পূর্ণ নিয়ম জানতে চাই।",
           "একজন শিক্ষার্থীর একাডেমিক সার্টিফিকেট সংশোধনের পুরো প্রক্রিয়া কী?",
           "আমি স্কুলের শিক্ষক। শিক্ষার্থীর সার্টিফিকেট সংশোধনের আবেদন কীভাবে করব?",
           "আমি একজন প্রধান শিক্ষক। সার্টিফিকেট সংশোধনের আবেদন কীভাবে জমা দিতে হয়?"],
          ["Ami ekjon teacher. Certificate correction er complete process bolben?",
           "Ami teacher. Student er certificate kivabe correction korbo?",
           "Teacher hisebe certificate correction er full process jante chai.",
           "Ekjon student er academic certificate correction korar niyom ki?",
           "Ami school er teacher. Certificate correction er application kivabe korbo?"],
          "OWN_CERT"),
    # date of birth on ALL certificates (PSC -> HSC) -- the owner's variations, verbatim
    110: ("dob_all_certificates", "DOB; ALL_CERTS|CHAIN|MULTI_CERTS", "MISMATCH " + FIX,
          ["I want to correct my DOB on all educational certificates.",
           "How can I correct my date of birth across all my academic certificates?",
           "My date of birth is incorrect on all my educational certificates. How can I fix it?",
           "How can I change my birth date on PSC, JSC, SSC and HSC certificates?",
           "I want to update my date of birth on all academic records.",
           "What is the complete process for correcting DOB on all educational certificates?"],
          ["আমি আমার সব শিক্ষাগত সনদে জন্মতারিখ সংশোধন করতে চাই।",
           "PSC, JSC, SSC ও HSC সব সার্টিফিকেটে জন্মতারিখ কীভাবে সংশোধন করব?",
           "আমার সব একাডেমিক সার্টিফিকেটে জন্মতারিখ ভুল আছে। কীভাবে ঠিক করব?",
           "সব শিক্ষাগত সার্টিফিকেটে জন্মতারিখ পরিবর্তনের সম্পূর্ণ প্রক্রিয়া কী?",
           "আমার সকল একাডেমিক রেকর্ডে জন্মতারিখ সংশোধন করতে চাই।"],
          ["Ami amar sob educational certificate e DOB correction korte chai.",
           "PSC, JSC, SSC, HSC sob certificate e jonmo tarikh kivabe thik korbo?",
           "Amar sob academic certificate e birth date vul ache.",
           "Sob certificate e date of birth change korar process ki?"]),
    38: ("father_name", "FATHER", "NAME SPELLING CHAIN ALL_CERTS " + FIX, ["My father's name is incorrect on my certificate"],
         ["সনদে বাবার নাম ভুল থাকলে কী করব?"], ["certificate e babar nam vul ache"]),
    39: ("mother_name", "MOTHER", "NAME SPELLING CHAIN ALL_CERTS " + FIX, ["My mother's name is incorrect on my certificate"],
         ["সনদে মায়ের নাম ভুল থাকলে কী করব?"], ["certificate e mayer nam vul ache"]),
    40: ("name_documents", "DOCUMENTS; NAME", "NEED " + FIX, ["Which papers are needed to correct my name on a certificate?"],
         ["সনদে নাম সংশোধনের জন্য কী কী কাগজ লাগবে?"], ["certificate e nam sonshodhon korte ki ki kagoj lagbe?"]),
    41: ("name_spelling", "SPELLING", "NAME NAME_PART " + FIX, ["My name is misspelled on my certificate"],
         ["সার্টিফিকেটে নামের বানান ভুল"], ["certificate e namer banan vul"]),
    42: ("change_name_completely", "NAME|CHANGE_COMPLETE; CHANGE_COMPLETE|CHANGE", "CORRECT", ["Can I get a completely new name on my certificate?"],
         ["সনদে কি পুরো নাম পরিবর্তন করা যায়?"], ["certificate e puro nam poriborton kora jabe?"]),
    43: ("parents_names_ssc_hsc", "PARENTS", "NAME SSC HSC " + FIX, ["Can I correct both my father's and mother's names on my certificates?"],
         ["এসএসসি ও এইচএসসি দুই সনদেই বাবা-মায়ের নাম সংশোধন করা যাবে?"], ["ssc ar hsc duitatei baba mayer nam thik kora jabe?"]),
    44: ("birth_reg_for_name", "BIRTH_REG; NAME|CORRECT; NEED|DOCUMENTS", "WRONG", ["Do I need a birth certificate to correct my name?"],
         ["নাম সংশোধনে কি জন্মনিবন্ধন সনদ লাগবে?"], ["nam thik korte ki jonmo nibondhon lagbe?"]),
    45: ("nid_for_name", "NIDCARD; NAME|CORRECT; NEED|DOCUMENTS", "WRONG", ["Is an NID card needed to correct the name on a certificate?"],
         ["সনদে নাম সংশোধনে কি এনআইডি লাগবে?"], ["certificate e nam thik korte ki nid lagbe?"]),
    46: ("name_differs_birth_reg", "BIRTH_REG; MISMATCH; NAME", FIX + " " + LV, ["My name on the birth certificate doesn't match my certificate"],
         ["জন্মনিবন্ধন ও সনদে নাম আলাদা হলে কী করব?"], ["jonmo nibondhon ar certificate e nam mile na"]),
    47: ("name_differs_nid", "NIDCARD; MISMATCH|SPELLING", "NAME SPELLING " + FIX + " " + LV, ["My NID name spelling is different from my SSC certificate"],
         ["এনআইডি আর এসএসসি সনদে নামের বানান ভিন্ন"], ["nid ar ssc certificate e namer banan alada"]),
    48: ("name_correction_fee", "FEE; NAME|CORRECT", "WRONG", ["What is the fee for correcting a name on a certificate?"], ["সনদে নাম সংশোধন করতে কত টাকা লাগে?"],
         ["certificate e nam thik korte koto taka lage?"]),
    49: ("name_correction_time", "TIME; NAME|CORRECT", "WRONG", ["How many days does certificate name correction take?"], ["সনদের নাম সংশোধনে কত দিন লাগে?"],
         ["certificate e nam sonshodhon korte koto din lage?"]),
    50: ("name_correction_status", "STATUS; NAME|CORRECT", "WRONG APPLY", ["How do I track my certificate name correction application?"],
         ["সনদের নাম সংশোধনের আবেদনের অবস্থা কীভাবে দেখব?"], ["certificate er nam correction er status kivabe dekhbo?"]),
    # ---- 4 date of birth, registration, roll and result --------------------------------------
    51: ("dob_ssc", "DOB; SSC", FIX, ["My date of birth is wrong on my SSC certificate"], ["এসএসসি সনদে জন্মতারিখ ভুল হলে কীভাবে সংশোধন করব?"],
         ["ssc certificate e jonmo tarikh vul"]),
    52: ("dob_hsc", "DOB; HSC", FIX, ["My date of birth is wrong on my HSC certificate"], ["এইচএসসি সনদে জন্মতারিখ ভুল হলে কী করব?"],
         ["hsc certificate e jonmo tarikh vul"]),
    53: ("dob_documents", "DOCUMENTS; DOB", "NEED " + FIX, ["What proof do I need to correct the date of birth on my certificate?"],
         ["সনদে জন্মতারিখ সংশোধনে কী কী কাগজ লাগে?"], ["certificate e jonmo tarikh thik korte ki kagoj lagbe?"]),
    54: ("dob_after_ssc", "DOB; AFTER_PASS", "SSC HSC " + FIX, ["Can my date of birth be changed after SSC?"],
         ["এসএসসি পাস করার পর কি জন্মতারিখ পরিবর্তন করা যায়?"], ["ssc pass korar por jonmo tarikh change kora jabe?"]),
    55: ("dob_differs_birth_reg", "DOB; BIRTH_REG; MISMATCH", FIX, ["My birth certificate and my academic certificate show different dates of birth"],
         ["জন্মসনদ আর শিক্ষাগত সনদে জন্মতারিখ আলাদা"], ["jonmo nibondhon ar certificate er jonmo tarikh mile na"]),
    56: ("registration_number_wrong", "REG_NUMBER; WRONG|CORRECT|CHANGE", "", ["My registration number is incorrect"],
         ["সার্টিফিকেটে রেজিস্ট্রেশন নম্বর ভুল"], ["registration number vul ache, ki korbo?"]),
    57: ("registration_card_wrong", "REG_CARD; WRONG|CORRECT|CHANGE|INFO", "NAME FATHER MOTHER DOB", ["There is a mistake in my registration card"],
         ["রেজিস্ট্রেশন কার্ডে তথ্য ভুল থাকলে কী করব?"], ["registration card e tottho vul"]),
    58: ("roll_number_wrong", "ROLL; WRONG|CORRECT|CHANGE", "", ["My roll number is incorrect on my certificate"],
         ["সনদে রোল নম্বর ভুল থাকলে কী করব?"], ["roll number vul ache"]),
    59: ("result_missing", "RESULT_MISSING", "SSC HSC ONLINE OFFICIAL_INFO", ["My SSC result is not showing online"], ["অনলাইনে আমার রেজাল্ট পাওয়া যাচ্ছে না"],
         ["result online e dekhacche na"]),
    60: ("subject_result_wrong", "SUBJECT|MARKS", "RESULT " + FIX, ["My marks in one subject are wrong"], ["বিষয়ভিত্তিক ফলাফল ভুল হলে কী করব?"],
         ["ek subject er result vul"]),
    61: ("result_absent", "ABSENT", "RESULT WRONG CORRECT", ["My result says absent though I sat the exam"],
         ["পরীক্ষা দিয়েও ফলাফলে অনুপস্থিত দেখাচ্ছে"], ["result e absent dekhacche"]),
    62: ("apply_rescrutiny", "RESCRUTINY", "RESULT " + FIX + " " + LV, ["How do I apply for re-scrutiny?"], ["ফলাফল পুনর্নিরীক্ষণের আবেদন কীভাবে করব?"],
         ["rescrutiny er abedon kivabe korbo?"]),
    63: ("rescrutiny_result", "RESCRUTINY; CHECK_OUTCOME|STATUS", "RESULT " + LV, ["Where can I see my re-scrutiny result?"],
         ["পুনর্নিরীক্ষণের ফলাফল কীভাবে জানব?"], ["rescrutiny result kobe dibe?"]),
    64: ("correct_after_receiving", "AFTER_RECEIVE", "ORIGINAL INFO NAME FATHER MOTHER DOB " + FIX, ["Can I correct my certificate after I received it?"],
         ["মূল সনদ হাতে পাওয়ার পর কি তথ্য সংশোধন করা যায়?"], ["original certificate pawar por ki correction kora jabe?"]),
    65: ("corrected_marksheet", "MARKSHEET; RESULT|CORRECT|RESCRUTINY", "COLLECT NEW", ["How do I get an updated marksheet after my result was corrected?"],
         ["ফলাফল সংশোধনের পর নতুন মার্কশিট কীভাবে পাব?"], ["result correction er por notun marksheet kivabe pabo?"]),
    # ---- 5 PSC -> JSC -> SSC -> HSC correction chain --------------------------------------
    66: ("father_psc", "FATHER; PSC", "NAME SPELLING " + FIX, ["Father's name is wrong on my PSC certificate"], ["পিএসসি সনদে বাবার নাম ভুল"], ["psc certificate e babar nam vul"]),
    67: ("father_jsc", "FATHER; JSC", "NAME SPELLING " + FIX, ["Father's name is wrong on my JSC certificate"], ["জেএসসি সনদে বাবার নাম ভুল"], ["jsc certificate e babar nam vul"]),
    68: ("father_ssc", "FATHER; SSC", "NAME SPELLING " + FIX, ["How do I fix my father's name in my SSC certificate?"], ["এসএসসি সনদে বাবার নাম ভুল এসেছে"],
         ["ssc certificate e babar naam vul"]),
    69: ("father_hsc", "FATHER; HSC", "NAME SPELLING " + FIX, ["Father's name is wrong on my HSC certificate"], ["এইচএসসি সনদে বাবার নাম ভুল"], ["hsc certificate e babar nam vul"]),
    70: ("mother_psc", "MOTHER; PSC", "NAME SPELLING " + FIX, ["Mother's name is wrong on my PSC certificate"], ["পিএসসি সনদে মায়ের নাম ভুল"], ["psc certificate e mayer nam vul"]),
    71: ("mother_jsc", "MOTHER; JSC", "NAME SPELLING " + FIX, ["Mother's name is wrong on my JSC certificate"], ["জেএসসি সনদে মায়ের নাম ভুল"], ["jsc certificate e mayer nam vul"]),
    72: ("mother_ssc", "MOTHER; SSC", "NAME SPELLING " + FIX, ["Mother's name is wrong on my SSC certificate"], ["এসএসসি সনদে মায়ের নাম ভুল"], ["ssc certificate e mayer nam vul"]),
    73: ("mother_hsc", "MOTHER; HSC", "NAME SPELLING " + FIX, ["Mother's name is wrong on my HSC certificate"], ["এইচএসসি সনদে মায়ের নাম ভুল"], ["hsc certificate e mayer nam vul"]),
    74: ("dob_psc", "DOB; PSC", FIX, ["Date of birth is wrong on my PSC certificate"], ["পিএসসি সনদে জন্মতারিখ ভুল"], ["psc certificate e jonmo tarikh vul"]),
    75: ("dob_jsc", "DOB; JSC", FIX, ["Date of birth is wrong on my JSC certificate"], ["জেএসসি সনদে জন্মতারিখ ভুল"], ["jsc certificate e jonmo tarikh vul"]),
    76: ("dob_ssc_chain", "DOB; SSC", FIX, [], [], []),   # same question as Q51
    77: ("dob_hsc_chain", "DOB; HSC", FIX, [], [], []),   # same question as Q52
    78: ("correction_sequence", "SEQUENCE", "CHAIN ALL_CERTS INFO CORRECT", ["In what order should I correct my PSC, JSC, SSC and HSC certificates?"],
         ["পিএসসি থেকে এইচএসসি পর্যন্ত সনদ সংশোধনের সঠিক ক্রম কী?"], ["psc theke hsc porjonto correction er kromo ki?"]),
    79: ("psc_before_jsc", "PSC; JSC", "BEFORE NAME " + FIX, ["Should PSC be corrected before JSC?"], ["জেএসসি সংশোধনের আগে কি পিএসসি সংশোধন করতে হবে?"],
         ["jsc thik korar age ki psc thik korte hobe?"], "DEFINITION FULL_FORM"),
    80: ("ssc_without_jsc", "SSC; JSC", "BEFORE WITHOUT NAME " + FIX, ["Do I have to fix my JSC certificate before my SSC certificate?"],
         ["জেএসসি সংশোধন না করে কি এসএসসি সংশোধন করা যাবে?"], ["jsc thik na kore ki ssc thik kora jabe?"], "DEFINITION FULL_FORM"),
    81: ("hsc_when_ssc_wrong", "HSC; SSC", "BEFORE INFO NAME " + FIX, ["My SSC has an error, can I still correct my HSC?"],
         ["এইচএসসি সংশোধনের আগে কি এসএসসি সংশোধন করতে হবে?"], ["ssc te vul thakle ki hsc thik kora jabe?"], "DEFINITION FULL_FORM"),
    82: ("name_wrong_all_which_first", "ALL_CERTS|CHAIN; SEQUENCE; NAME", FIX, ["My name is wrong on all my certificates, which one do I correct first?"],
         ["সব সনদে নাম ভুল হলে কোনটি আগে সংশোধন করব?"], ["sob certificate e nam vul, kon ta age thik korbo?"]),
    83: ("separate_applications", "SEPARATE", "MULTI_CERTS ALL_CERTS INFO " + FIX, ["Is one application enough for all my certificates?"],
         ["প্রতিটি সনদের জন্য কি আলাদা আবেদন লাগবে?"], ["protita certificate er jonno ki alada abedon lagbe?"]),
    84: ("different_boards", "DIFFERENT_BOARDS", "MULTI_CERTS INFO " + FIX + " " + LV, ["My SSC and HSC are from different boards, where do I apply for correction?"],
         ["ভিন্ন ভিন্ন বোর্ডের সনদে ভুল থাকলে কোন বোর্ডে যাব?"], ["alada board er certificate e vul hole kon board e jabo?"]),
    85: ("birth_reg_nid_differ", "BIRTH_REG; NIDCARD; MISMATCH", "INFO NAME " + FIX, ["My NID and birth certificate don't match my academic certificates"],
         ["জন্মনিবন্ধন ও এনআইডির তথ্য শিক্ষাগত সনদের সঙ্গে না মিললে কী হবে?"], ["jonmo nibondhon ar nid er sathe certificate er tottho mile na"]),
    # ---- 6 verification, attestation and foreign use ---------------------------------------
    86: ("verify_ssc", "VERIFY; SSC", "ONLINE", ["How can I check if an SSC certificate is genuine?"], ["এসএসসি সার্টিফিকেট আসল কি না কীভাবে যাচাই করব?"],
         ["ssc certificate verify kivabe korbo?"]),
    87: ("verify_hsc", "VERIFY; HSC", "ONLINE", ["How can I check if an HSC certificate is genuine?"], ["এইচএসসি সার্টিফিকেট আসল কি না কীভাবে যাচাই করব?"],
         ["hsc certificate verify kivabe korbo?"]),
    88: ("verify_online", "VERIFY; ONLINE", "", ["Is there an online certificate verification system?"], ["শিক্ষাগত সনদ অনলাইনে যাচাই করা যায়?"],
         ["certificate online e verify kora jay?"]),
    89: ("verification_information", "VERIFY; INFO|DOCUMENTS|NEED", "", ["What details are needed for certificate verification?"],
         ["সনদ যাচাই করতে কী কী তথ্য লাগে?"], ["certificate verify korte ki ki tottho lagbe?"]),
    90: ("employer_verify", "VERIFY; EMPLOYER", "", ["How does an employer confirm a job applicant's certificate is genuine?"],
         ["নিয়োগকর্তা কীভাবে শিক্ষাগত সনদ যাচাই করবে?"], ["company kivabe amar certificate verify korbe?"]),
    91: ("verification_letter", "VERIF_LETTER", "VERIFY", ["How do I get a verification letter from the board?"],
         ["শিক্ষা বোর্ড থেকে যাচাইয়ের প্রত্যয়নপত্র কীভাবে পাব?"], ["board theke verification letter kivabe pabo?"]),
    92: ("what_is_attestation", "ATTEST", "", ["What does certificate attestation mean?"], ["সনদ সত্যায়ন মানে কী?"], ["certificate attestation ki?"]),
    93: ("verification_vs_attestation", "VERIFY; ATTEST", "DIFFERENCE", ["Is verification the same as attestation?"],
         ["যাচাই আর সত্যায়নের পার্থক্য কী?"], ["verification ar attestation er parthokko ki?"]),
    94: ("attest_for_abroad", "ATTEST; ABROAD", "SSC HSC USE", ["How do I get my SSC and HSC certificates attested for abroad?"],
         ["বিদেশে ব্যবহারের জন্য এসএসসি-এইচএসসি সনদ কীভাবে সত্যায়ন করব?"], ["bidesh er jonno ssc hsc certificate attest kivabe korbo?"]),
    95: ("attestation_authorities", "ATTEST; AUTHORITY", "ABROAD NEED", ["Who attests academic certificates in Bangladesh?"],
         ["কোন কর্তৃপক্ষ শিক্ষাগত সনদ সত্যায়ন করে?"], ["kon office certificate attest kore?"]),
    96: ("attest_before_foreign_university", "ATTEST; FOREIGN_STUDY", "NEED BEFORE ABROAD", ["Must I attest my certificates before applying to a university abroad?"],
         ["বিদেশি বিশ্ববিদ্যালয়ে আবেদনের আগে কি সনদ সত্যায়ন লাগবে?"], ["bideshi university te apply korar age ki attest korte hobe?"]),
    97: ("verify_for_study_abroad", "VERIFY; FOREIGN_STUDY", "ATTEST ABROAD", ["How do I verify my certificates for higher studies abroad?"],
         ["বিদেশে উচ্চশিক্ষার জন্য সনদ কীভাবে যাচাই করব?"], ["bideshe porashonar jonno certificate verify kivabe korbo?"]),
    98: ("english_translation", "TRANSLATE", "ABROAD FOREIGN_STUDY JOB_ABROAD NEED", ["Do my certificates need an English translation for abroad?"],
         ["সনদ কি ইংরেজিতে অনুবাদ করাতে হবে?"], ["certificate ki english e onubad korte hobe?"]),
    99: ("direct_verification", "DIRECT_VERIF", "FOREIGN_STUDY VERIFY ABROAD", ["A university abroad asked for direct verification from my board, what do I do?"],
         ["বিদেশি বিশ্ববিদ্যালয় সরাসরি যাচাই চাইলে কী করব?"], ["foreign university sorasori jachai chaile ki korbo?"]),
    100: ("verify_attest_job_abroad", "VERIFY|ATTEST; JOB_ABROAD", "VERIFY ATTEST TRANSLATE", ["How do I attest my certificates for a job abroad?"],
          ["বিদেশে চাকরির জন্য সনদ কীভাবে সত্যায়ন করব?"], ["bideshe chakrir jonno certificate verify korbo kivabe?"]),
    # ---- 7 birth registration and certificate date of birth ---------------------------------
    101: ("correct_dob_birth_reg", "BIRTH_REG; DOB", FIX, ["How do I fix the date of birth in my birth certificate?"],
          ["জন্মনিবন্ধনে জন্মতারিখ ভুল হলে কীভাবে ঠিক করব?"], ["jonmo nibondhone jonmo tarikh vul, kivabe thik korbo?"]),
    102: ("birth_reg_dob_psc", "BIRTH_REG; DOB; PSC", "MISMATCH " + FIX, ["My PSC date of birth doesn't match my birth registration"],
          ["জন্মনিবন্ধন আর পিএসসি সনদের জন্মতারিখ আলাদা"], ["jonmo nibondhon ar psc er jonmo tarikh mile na"]),
    103: ("birth_reg_dob_jsc", "BIRTH_REG; DOB; JSC", "MISMATCH " + FIX, ["My JSC date of birth doesn't match my birth registration"],
          ["জন্মনিবন্ধন আর জেএসসি সনদের জন্মতারিখ আলাদা"], ["jonmo nibondhon ar jsc er jonmo tarikh mile na"]),
    104: ("birth_reg_dob_ssc", "BIRTH_REG; DOB; SSC", "MISMATCH " + FIX, ["My SSC date of birth doesn't match my birth registration"],
          ["জন্মনিবন্ধন আর এসএসসি সনদের জন্মতারিখ আলাদা"], ["jonmo nibondhon ar ssc er jonmo tarikh mile na"]),
    105: ("birth_reg_dob_hsc", "BIRTH_REG; DOB; HSC", "MISMATCH " + FIX, ["My HSC date of birth doesn't match my birth registration"],
          ["জন্মনিবন্ধন আর এইচএসসি সনদের জন্মতারিখ আলাদা"], ["jonmo nibondhon ar hsc er jonmo tarikh mile na"]),
}


def split_concepts(s):
    return [c for c in s.split() if c]


def owner_bn_questions():
    """The owner's own Bangla question wording in the Bangla answer batches ("Q93. ...")."""
    out = {}
    for p in sorted((EDU / "source").glob("answers_bn_batch*.txt")):
        for line in p.read_text(encoding="utf-8").splitlines():
            if m := re.match(r"^Q(\d+)\.\s*(.+)$", line.strip()):
                out[int(m.group(1))] = m.group(2).strip()
    return out


def kb_answers(kb_map):
    chunks = [c for c in json.loads(KB.read_text(encoding="utf-8")) if c["service_id"] == "education_certificate_correction"]
    by_id = {c["chunk_id"]: c for c in chunks}
    def one(k, v):
        if isinstance(v, dict):
            c = by_id[v["chunk_id"]]
        else:
            hits = sorted((c for c in chunks if c.get("_orig_question_en") == v), key=lambda c: not c["chunk_id"].startswith("eduqa_"))
            assert hits, f"Q{k}: no knowledge-base record with question {v!r}"
            c = hits[0]
        assert c.get("content_en") and c.get("content_bn"), f"Q{k}: record {c['chunk_id']} lacks a language"
        return c

    out = {}
    for k, v in kb_map.items():
        recs = [one(k, x) for x in v] if isinstance(v, list) else [one(k, v)]
        # several records: their texts one after another, each verbatim
        out[int(k)] = {"chunk_id": " + ".join(c["chunk_id"] for c in recs),
                       "content_en": "\n\n".join(c["content_en"] for c in recs),
                       "content_bn": "\n\n".join(c["content_bn"] for c in recs)}
    return out


def main():
    bank = json.loads((EDU / "questions_105.json").read_text(encoding="utf-8"))
    own_en = {int(k): v for k, v in json.loads((EDU / "answers_en.json").read_text(encoding="utf-8")).items()}
    own_bn = {int(k): v for k, v in json.loads((EDU / "answers_bn.json").read_text(encoding="utf-8")).items()}
    kb_doc = json.loads((EDU / "source" / "kb_answer_map.json").read_text(encoding="utf-8"))
    kb = kb_answers(kb_doc["map"])
    general_fit = set(kb_doc.get("general_fit", {}).get("ids", []))
    owner_bn_q = owner_bn_questions()
    bank_bn = {q["id"]: q["bn"] for c in bank["categories"] for q in c["questions"]}
    heads_path = EDU / "answers_headings.json"
    owner_heads = {int(k): v for k, v in json.loads(heads_path.read_text(encoding="utf-8")).items()} if heads_path.exists() else {}

    faqs, missing = [], {"en": [], "bn": []}
    pairs = [(cat, q) for cat in bank["categories"] for q in cat["questions"]]
    cat_of = {c["code"]: c for c in bank["categories"]}
    pairs += [(cat_of[code], {"id": qid, "en": en_q, "bn": bn_q}) for qid, (code, en_q, bn_q) in EXTRA_QUESTIONS.items()]
    for cat, q in pairs:
        if True:
            qid = q["id"]
            intent, req, opt, alt_en, alt_bn, alt_bl = SPEC[qid][:6]
            forbid = SPEC[qid][6] if len(SPEC[qid]) > 6 else ""
            # Bangla heading: the bank wording when it means the same, else the owner's own wording, else English
            if qid in owner_heads:            # the owner's own Bangla question line for this answer
                head_bn = owner_heads[qid]["bn"]
            elif qid in BN_HEADING_TEXT:
                head_bn = BN_HEADING_TEXT[qid]
            elif qid in BN_SAME_MEANING:
                head_bn = q["bn"]
            elif qid in BN_HEADING_FROM:      # the owner's Bangla list asks this meaning under another number
                head_bn = bank_bn[BN_HEADING_FROM[qid]]
            elif qid in owner_bn_q:
                head_bn = owner_bn_q[qid]
            else:
                head_bn = q["en"]
            src = {}
            if qid == FULL_FORM_FAQ:   # all four; the reply itself names only what was asked (edu_faq.full_forms_text)
                body_en, src["en"] = full_forms_text([], "en"), "owner's full forms (app/retrieval/edu_faq.FULL_FORMS)"
            elif qid in own_en:
                body_en, src["en"] = own_en[qid], f"answers_en.json#{qid} (owner)"
            elif qid in kb:
                body_en, src["en"] = kb[qid]["content_en"], f"kb:{kb[qid]['chunk_id']}"
            else:
                body_en = None
                missing["en"].append(qid)
            if qid == FULL_FORM_FAQ:
                body_bn, src["bn"] = full_forms_text([], "bn"), "owner's full forms (app/retrieval/edu_faq.FULL_FORMS)"
            elif qid in own_bn:
                body_bn, src["bn"] = own_bn[qid], f"answers_bn.json#{qid} (owner)"
            elif qid in kb and qid not in own_en:
                body_bn, src["bn"] = kb[qid]["content_bn"], f"kb:{kb[qid]['chunk_id']}"
            else:
                body_bn = None
                missing["bn"].append(qid)
            assert body_en and body_bn, f"Q{qid}: answer missing (en={bool(body_en)}, bn={bool(body_bn)})"
            required = [[c.strip() for c in slot.split("|") if c.strip()] for slot in req.split(";")]
            optional = sorted(set(split_concepts(opt)) - {c for s in required for c in s})
            for c in [c for s in required for c in s] + optional + split_concepts(forbid):
                assert c in CONCEPT_KIND, f"Q{qid}: unknown concept {c}"
            bn_alts = list(alt_bn)
            if qid in BN_SAME_MEANING and qid in owner_bn_q and owner_bn_q[qid] != q["bn"]:
                bn_alts.append(owner_bn_q[qid])
            elif qid not in BN_SAME_MEANING and qid in owner_bn_q:
                bn_alts.append(owner_bn_q[qid])          # Q93 / Q98: owner's Bangla wording of the English meaning
            if qid in DUPLICATE_OF:                       # same phrasings as the question it repeats
                o = SPEC[DUPLICATE_OF[qid]]
                alt_en, bn_alts, alt_bl = list(o[3]), list(o[4]), list(o[5])
            faqs.append({
                "id": qid, "category": cat["code"], "category_en": cat["title_en"], "category_bn": cat["title_bn"],
                "intent": intent, "question_en": q["en"],
                # the matcher and the menus show question_bn; keep the bank's own Bangla text
                "question_bn": q["bn"], "question_bn_same_meaning": qid in BN_SAME_MEANING or qid in EXTRA_QUESTIONS,
                "answer_heading_bn": head_bn, "in_bank": qid not in EXTRA_QUESTIONS,
                "answer_en": f"**{q['en']}**\n\n{body_en}", "answer_bn": f"**{head_bn}**\n\n{body_bn}",
                "answer_source": src, "answer_general_fit": qid in general_fit, "kb_record": KB_RECORD_ANSWER.get(qid),
                "duplicate_of": DUPLICATE_OF.get(qid),
                "match": {"required": required, "optional": optional, "forbid": split_concepts(forbid)},
                "alt_expressions": {"en": alt_en, "bn": bn_alts, "banglish": alt_bl},
            })
    assert sorted(f["id"] for f in faqs) == list(range(1, 107)) + sorted(EXTRA_QUESTIONS)
    assert len({f["intent"] for f in faqs}) == len(faqs), "intent slugs must be unique"
    doc = {
        "version": 1,
        "description": f"{len(faqs)} Education Certificate FAQ questions with active answers and intent-matching specs. "
                       "Built by scripts/build_edu_faq_dataset.py; concepts in app/retrieval/edu_lexicon.py.",
        "answers_from_owner": sorted(own_en),
        "answers_from_knowledge_base": sorted(k for k in kb if k not in own_en),
        "answers_general_fit": sorted(general_fit),
        "bn_question_same_meaning": sorted(BN_SAME_MEANING),
        "duplicate_of": {str(k): v for k, v in DUPLICATE_OF.items()},
        "missing": missing,
        "categories": [{"code": c["code"], "title_en": c["title_en"], "title_bn": c["title_bn"],
                        "question_ids": [q["id"] for q in c["questions"]]} for c in bank["categories"]],
        "extra_questions": {str(k): {"category": v[0], "en": v[1], "bn": v[2]} for k, v in EXTRA_QUESTIONS.items()},
        "faqs": faqs,
    }
    OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}: {len(faqs)} FAQs; owner answers {len(own_en)} en / {len(own_bn)} bn; "
          f"knowledge-base answers {len(doc['answers_from_knowledge_base'])}; missing {missing}")


if __name__ == "__main__":
    main()
