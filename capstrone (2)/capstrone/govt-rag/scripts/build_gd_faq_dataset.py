# -*- coding: utf-8 -*-
"""Builds data/online_gd_faq/gd_faq_120.json -- the 120 Online GD FAQ questions,
their active English + Bangla answers, and intent specs (same DSL as the NID
and driving-license builders; concepts in app/retrieval/gd_lexicon.py).

Answers
  English: data/online_gd_faq/answers_en.json (scripts/parse_gd_answers.py en).
           All 120 pasted question texts are identical to the bank; Q1 and Q41
           use the owner's updated versions.
  Bangla:  data/online_gd_faq/answers_bn.json, keyed by the NUMBER in the
           pasted Bangla batch. The pasted Bangla question for that number
           usually rewords the bank question, but for a few numbers it is a
           different question. Answers are therefore paired by MEANING:
             BN_SOURCE[qid] = the pasted Bangla number whose question means
             the same as bank question qid (default: qid itself).
           A bank question with no Bangla answer of the same meaning gets the
           English answer with a short Bangla note (BN_MISSING). Pasted Bangla
           answers that match no bank question stay stored, unused
           ("unassigned_bn" in the output).
  The answer text is never rewritten; a bold heading with the question is
  added on top, as for the driving-license answers.

Run:  python scripts/parse_gd_answers.py en && python scripts/parse_gd_answers.py bn
      python scripts/build_gd_faq_dataset.py
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from app.retrieval.gd_lexicon import CONCEPT_KIND  # noqa: E402
from parse_gd_answers import parse  # noqa: E402

GD = ROOT / "data" / "online_gd_faq"
OUT = GD / "gd_faq_120.json"

# bank question -> pasted Bangla answer number with the same meaning
BN_SOURCE = {
    40: 81,   # "edit personal information after submitting" ~ pasted Q81 "correct wrong info after submitting"
    69: 91,   # "contact the police station about my GD"      ~ pasted Q91 "contact the police after the GD"
    72: 71,   # "obtain a copy of my GD"                      ~ pasted Q71 "download the GD copy"
    90: 19,   # "change the mobile number of my account"      ~ pasted Q19 "change the account mobile number"
    94: 70,   # "pending for a long time"                     ~ pasted Q70 "pending for many days"
}
BN_MISSING = {19, 101, 119}   # no pasted Bangla answer has this meaning
# pasted Bangla wordings that actually ask a different bank question (kept out of the alt phrasings)
BN_ALT_SKIP = {30, 70}   # "কোন থানা নির্বাচন করতে হবে" is Q43's question; its answer still fits Q30
BN_MISSING_NOTE = "এই প্রশ্নের বাংলা উত্তর এখনো যুক্ত করা হয়নি। নিচে ইংরেজি উত্তর দেওয়া হলো:"

G = ""  # (generic concepts never need listing as optional)

# id: (intent, required, optional, [alt en], [alt banglish], forbid)
SPEC = {
    # ---- 1 basic knowledge -------------------------------------------------------
    1: ("complete_process", "PROCESS|HOW|MAKE|FILE", "ONLINE NEED",
        ["How do I file a GD online?", "What is the process of filing a general diary online?"], ["online gd kivabe korbo?"]),
    2: ("what_is_gd", "DEFINITION", "", ["What is a general diary used for?"], ["gd jinis ta ki?"], "ONLINE PORTAL PROCESS HOW FULL_FORM"),
    3: ("what_is_online_gd", "DEFINITION; ONLINE", "", ["What does online GD mean?"], ["online gd jinis ta ki?"], "PROCESS HOW PORTAL"),
    4: ("why_gd", "WHY", "POLICE", ["What is the purpose of a GD?"], ["gd keno kora hoy?"]),
    5: ("authority", "AUTHORITY", "", ["Who runs the online GD service?"], ["online gd ke porichalona kore?"]),
    6: ("legally_valid", "VALID", "", ["Is an online GD legal?"], ["online gd ki boidho?"]),
    7: ("gd_vs_fir", "FIR", "DIFFERENCE", ["Is a GD the same as an FIR?"], ["gd ar fir er parthokko ki?"]),
    8: ("without_visiting_station", "WITHOUT_VISIT", "THANA VISIT", ["Can I do a GD from home?"], ["thanay na giye gd kora jay?"]),
    9: ("free_of_charge", "FEE", "", ["Do I need to pay for an online GD?"], ["online gd korte koto taka lage?"], "NUM999"),
    10: ("who_can_file", "ANYONE", "", ["Who is allowed to file an online GD?"], ["je keu ki online gd korte pare?"]),
    # ---- 2 registration and login --------------------------------------------------
    11: ("registration_process", "REGISTER|ACCOUNT_CREATE; PROCESS|REGISTER", "ACCOUNT PORTAL", ["How do I register for online GD?"], ["online gd te registration kivabe korbo?"],
         "INFO DOCUMENTS MOBILE_NUMBER NIDCARD"),
    12: ("what_is_portal", "PORTAL", "DEFINITION", ["What is the online GD website?"], ["online gd er website ki?"]),
    13: ("create_account", "ACCOUNT_CREATE", "ACCOUNT PORTAL", ["How do I open an online GD account?"], ["online gd account kivabe khulbo?"]),
    14: ("registration_info", "INFO|DOCUMENTS; REGISTER|ACCOUNT_CREATE", "NEED", ["What details do I need to sign up for online GD?"], ["registration e ki ki tottho lagbe?"]),
    15: ("register_with_mobile", "MOBILE_NUMBER; REGISTER|ACCOUNT_CREATE", "NEED WHY", ["Can I sign up with my phone number?"], ["mobile number diye registration kora jabe?"]),
    16: ("nid_for_account", "NIDCARD; REGISTER|ACCOUNT_CREATE|ACCOUNT", "NEED NOT_HAVE ACCOUNT", ["Do I need an NID to open an online GD account?"], ["nid chara account khola jabe?"]),
    17: ("login", "LOGIN", "PORTAL ACCOUNT", ["How do I sign in to online GD?"], ["online gd te login kivabe korbo?"]),
    18: ("forgot_password", "PASSWORD; FORGOT", "PORTAL LOGIN ACCOUNT", ["I forgot my online GD password"], ["online gd password vule gechi"]),
    19: ("change_password", "PASSWORD; CORRECT", "PORTAL ACCOUNT", ["How do I change my online GD password?"], ["online gd password change korbo kivabe?"], "FORGOT"),
    20: ("same_account_multiple", "MULTIPLE; ACCOUNT|ACCOUNT_CREATE|REGISTER|LOGIN|PORTAL", "USE", ["Can one account be used for many GDs?"], ["ek account diye ekadhik gd kora jabe?"]),
    # ---- 3 eligibility --------------------------------------------------------------
    21: ("eligibility", "ELIGIBILITY", "NEED", ["Who is eligible to file an online GD?"], ["online gd korar joggota ki?"]),
    22: ("under_18", "MINOR", "ELIGIBILITY", ["Can a minor file an online GD?"], ["18 bochorer kom hole gd korte parbo?"]),
    23: ("woman", "WOMAN", "", ["Can a female file a GD herself?"], ["meyera ki nije gd korte pare?"]),
    24: ("foreigner", "FOREIGNER", "", ["Can foreigners file an online GD?"], ["bideshi nagorik ki gd korte parbe?"]),
    25: ("without_nid", "NIDCARD; NOT_HAVE", "", ["I don't have an NID, can I file a GD?"], ["nid nai, online gd kora jabe?"], "REGISTER ACCOUNT_CREATE ACCOUNT"),
    26: ("birth_certificate", "BIRTH_CERT", "USE", ["Can I use my birth certificate for an online GD?"], ["jonmo nibondhon diye gd kora jabe?"], "LOST"),
    27: ("on_behalf", "ON_BEHALF", "", ["Can I file a GD for someone else?"], ["onner hoye gd kora jabe?"], "FAMILY"),
    28: ("family_member", "FAMILY", "ON_BEHALF", ["Can my brother file a GD for me?"], ["poribarer keu ki amar hoye gd korte parbe?"], "MISSING_PERSON"),
    29: ("from_abroad", "ABROAD", "", ["Can I file an online GD while living abroad?"], ["bidesh theke online gd kora jabe?"]),
    30: ("own_area_station", "OWN_AREA", "SELECT_STATION THANA", ["Must I use my local police station for an online GD?"], ["nijer elakar thanay gd korte hobe?"]),
    # ---- 4 documents ----------------------------------------------------------------
    31: ("documents", "DOCUMENTS", "NEED", ["Which documents do I need for an online GD?"], ["online gd korte ki ki kagoj lagbe?"], "LOST"),
    32: ("submission_info", "INFO; NEED|SUBMIT", "SUBMIT NEED", ["What details do I have to give in an online GD?"], ["gd korte ki ki tottho dite hoy?"], "REGISTER ACCOUNT_CREATE LOST"),
    33: ("upload_nid", "NIDCARD; UPLOAD", "NEED", ["Do I have to upload a copy of my NID?"], ["nid er copy upload korte hobe?"]),
    34: ("without_documents", "DOCUMENTS|UPLOAD; NOT_HAVE", "UPLOAD", ["Is uploading documents mandatory for an online GD?"], ["kono document upload na kore gd kora jabe?"]),
    35: ("nid_mismatch", "NIDCARD; MISMATCH|CORRECT", "INFO ACCOUNT", ["My NID details and online GD account details are different"], ["nid er tottho account er sathe mile na"]),
    36: ("photo_evidence", "PHOTO", "UPLOAD PROOF", ["Can I attach screenshots as evidence?"], ["gd te chobi ba screenshot upload kora jabe?"]),
    37: ("file_formats", "FORMAT", "UPLOAD", ["Which file types can I upload to online GD?"], ["kon format er file upload kora jay?"]),
    38: ("how_upload", "UPLOAD; DOCUMENTS|HOW", "DOCUMENTS", ["How do I attach documents to an online GD?"], ["document upload korbo kivabe?"], "NOT_HAVE"),
    39: ("wrong_document", "WRONG_DOC", "UPLOAD CORRECT", ["I uploaded the wrong file"], ["vul document upload korechi"]),
    40: ("edit_personal_info", "PERSONAL; CORRECT", "AFTER SUBMIT", ["Can I change my personal details after submitting the GD?"], ["submit korar por personal info change kora jabe?"]),
    # ---- 5 submission ---------------------------------------------------------------
    41: ("application_process", "APPLY; PROCESS|HOW", "ONLINE", ["What are the steps of the online GD application?"], ["online gd application er process ki?"], "SUBMIT"),
    42: ("how_submit", "SUBMIT", "HOW APPLY", ["How do I submit my online GD?"], ["online gd submit korbo kivabe?"], "AFTER"),
    43: ("select_station", "SELECT_STATION", "THANA", ["Which police station should I choose for my GD?"], ["kon thana select korbo?"]),
    44: ("describe_incident", "DESCRIBE", "INCIDENT", ["How should I write the incident description?"], ["ghotonar biboron kivabe likhbo?"]),
    45: ("save_draft", "DRAFT", "", ["Can I save my GD application and finish later?"], ["gd draft hisebe save kora jay?"]),
    46: ("no_incident_date", "INCIDENT_DATE; NOT_HAVE|UNKNOWN", "INCIDENT", ["I don't know the exact date of the incident"], ["ghotonar tarikh jani na, ki korbo?"]),
    47: ("portal_error", "ERROR|PROBLEM", "SUBMIT PORTAL", ["The GD portal shows an error"], ["online gd te error dekhacche"]),
    48: ("not_submitted", "NOT_SUBMITTED", "ERROR SUBMIT", ["My online GD application won't submit"], ["gd submit hocche na keno?"]),
    49: ("using_mobile_phone", "PHONE", "USE", ["Can I do an online GD from my phone?"], ["mobile diye online gd kora jabe?"], "LOST STOLEN ROBBERY"),
    50: ("multiple_incidents", "MULTIPLE|DIFFERENT_INCIDENTS", "DIFFERENT_INCIDENTS INCIDENT", ["Can I file separate GDs for different incidents?"], ["alada alada ghotonar jonno alada gd kora jabe?"], "DUPLICATE ACCOUNT_CREATE ACCOUNT"),
    # ---- 6 incident types -----------------------------------------------------------
    51: ("incident_types", "INCIDENT_TYPES", "", ["What can I report through online GD?"], ["ki ki ghotonar jonno gd kora jay?"]),
    52: ("lost_nid", "NIDCARD; LOST", "COMPLAIN", ["I lost my NID card, how do I file a GD?"], ["nid card hariye gele gd kivabe korbo?"]),
    53: ("lost_passport", "PASSPORT; LOST", "COMPLAIN", ["I lost my passport. How do I report it?"], ["passport hariye gele ki korbo?"]),
    54: ("lost_phone", "PHONE; LOST", "SIM COMPLAIN", ["My mobile phone is lost, how do I file a GD?"], ["mobile hariye gele gd kivabe korbo?"], "STOLEN ROBBERY LAPTOP"),
    55: ("lost_birth_certificate", "BIRTH_CERT; LOST", "DOCUMENTS COMPLAIN", ["I lost my birth certificate"], ["jonmo nibondhon sonod hariye geche"]),
    56: ("lost_edu_certificate", "EDU_CERT; LOST", "DOCUMENTS COMPLAIN", ["My SSC certificate is lost"], ["shikkhagoto sonod hariye geche"]),
    57: ("lost_driving_license", "DLICENSE; LOST", "COMPLAIN", ["Lost driving license, how do I file a GD?"], ["driving license hariye gele gd korbo kivabe?"]),
    58: ("missing_person", "MISSING_PERSON", "FAMILY WOMAN MINOR", ["My brother is missing, can I file a GD?"], ["keu nikhoj hole gd kora jabe?"], "NUM999"),
    59: ("threat_harassment", "THREAT", "", ["Someone is harassing me, can I file a GD?"], ["keu humki dile gd kora jabe?"], "IMMEDIATE"),
    60: ("stolen_item", "STOLEN|ROBBERY", "SOMETHING PHONE COMPLAIN", ["Something was stolen from me, can I file an online GD?"], ["kichu churi hole gd kora jabe?"], "VEHICLE JEWELRY NUM999"),
    # ---- 7 status --------------------------------------------------------------------
    61: ("check_status", "STATUS", "CHECK ACCOUNT", ["How do I see the status of my GD?"], ["gd er status kivabe dekhbo?"], "PENDING ACCEPTED REJECTED"),
    62: ("response_time", "TIME", "APPROVED", ["How long does an online GD take?"], ["gd korar por koto din lage?"]),
    63: ("track_application", "TRACK", "STATUS", ["How can I follow my GD application?"], ["gd application track korbo kivabe?"]),
    64: ("pending_meaning", "PENDING", "STATUS DEFINITION", ["My GD status says pending"], ["gd pending dekhacche mane ki?"]),
    65: ("accepted_meaning", "ACCEPTED", "STATUS DEFINITION", ["What does accepted status mean?"], ["gd accepted dekhale mane ki?"]),
    66: ("rejected", "REJECTED", "STATUS", ["My online GD was rejected"], ["amar gd reject hoyeche ki korbo?"]),
    67: ("know_approved", "APPROVED", "STATUS", ["How do I know my GD was approved?"], ["gd approve hoyeche kina kivabe bujhbo?"]),
    68: ("sms", "SMS", "", ["Do I get an SMS after filing an online GD?"], ["gd korar por sms ashbe?"]),
    69: ("contact_police_station", "CONTACT_POLICE; THANA", "", ["How do I contact the police station about my GD?"], ["gd niye thanar sathe jogajog korbo kivabe?"]),
    70: ("status_not_changing", "STATUS_NO_CHANGE", "LONG PENDING", ["My GD status is not changing"], ["gd er status change hocche na"]),
    # ---- 8 copy and verification ---------------------------------------------------------
    71: ("download_copy", "DOWNLOAD", "COPY FORMAT", ["How can I download my GD copy?"], ["gd er copy download korbo kivabe?"]),
    72: ("obtain_copy", "COPY; GET", "", ["Where can I get a copy of my online GD?"], ["gd er copy kivabe pabo?"], "DOWNLOAD PRINT OLD"),
    73: ("print_copy", "PRINT", "COPY", ["Can I print the GD copy?"], ["gd copy print kora jabe?"]),
    74: ("acknowledgment_receipt", "RECEIPT", "DOWNLOAD", ["How do I get the GD submission receipt?"], ["gd jomar rosid kivabe pabo?"]),
    75: ("official_proof", "PROOF", "COPY VALID", ["Can the GD copy be used as official proof?"], ["gd copy ki proman hisebe cholbe?"]),
    76: ("verify_authenticity", "VERIFY", "COPY", ["How can I check if a GD is genuine?"], ["gd asol kina kivabe jachai korbo?"]),
    77: ("cant_download", "CANT_DOWNLOAD", "COPY", ["My GD copy is not downloading"], ["gd copy download hocche na"]),
    78: ("physical_copy", "PHYSICAL_COPY", "COPY THANA", ["Can I get a certified copy of my GD from the police station?"], ["thana theke gd er hard copy pawa jabe?"]),
    79: ("old_copy", "OLD; COPY|APPLY", "LOST", ["How do I get a copy of an old GD?"], ["ager gd er copy kivabe pabo?"]),
    80: ("share_copy", "SHARE", "COPY AUTHORITY PASSPORT NIDCARD DLICENSE", ["Can I give my GD copy to another office?"], ["gd copy onno office e deya jabe?"]),
    # ---- 9 corrections and cancellation ---------------------------------------------------
    81: ("correct_information", "CORRECT|WRONG_INFO", "SUBMIT AFTER INFO", ["How can I fix wrong information in my GD?"], ["gd te vul tottho thik korbo kivabe?"]),
    82: ("cancel", "CANCEL", "", ["How do I cancel my online GD?"], ["online gd batil korbo kivabe?"]),
    83: ("correct_name", "NAME; CORRECT", "", ["My name is wrong in the GD"], ["gd te amar nam vul"]),
    84: ("change_incident_date", "INCIDENT_DATE; CORRECT", "AFTER SUBMIT", ["I gave the wrong incident date in my GD"], ["gd te ghotonar tarikh vul diyechi"]),
    85: ("wrong_station", "WRONG_STATION", "SUBMIT SELECT_STATION", ["I chose the wrong police station"], ["vul thana select korechi"]),
    86: ("withdraw", "WITHDRAW", "AFTER COMPLAIN", ["Can I take back my GD?"], ["gd prottahar kora jabe?"]),
    87: ("duplicate_submission", "DUPLICATE", "MULTIPLE SUBMIT", ["I submitted the same GD twice by mistake"], ["vul kore duibar gd joma diyechi"]),
    88: ("reapply_after_reject", "REJECTED; AGAIN", "", ["My GD was rejected, can I file again?"], ["gd reject hole abar korte parbo?"]),
    89: ("lost_reference_number", "REF_NUMBER|FIND_APP", "LOST", ["I lost my GD reference number"], ["gd reference number hariye geche"]),
    90: ("change_mobile_number", "MOBILE_NUMBER; CORRECT", "ACCOUNT", ["How do I change the phone number on my GD account?"], ["gd account er mobile number change korbo kivabe?"]),
    # ---- 10 police assistance ----------------------------------------------------------
    91: ("contact_police", "CONTACT_POLICE", "", ["How do I talk to the police about my online GD?"], ["gd niye police er sathe kivabe jogajog korbo?"]),
    92: ("no_response", "NO_RESPONSE", "THANA", ["The police are not responding to my GD"], ["police gd er kono response dicche na"]),
    93: ("complain_service", "COMPLAIN", "PROBLEM PORTAL ERROR", ["Where can I complain about online GD service problems?"], ["online gd niye obhijog kothay korbo?"], "FALSE_GD"),
    94: ("pending_long", "PENDING; LONG", "STATUS", ["My GD has been pending for weeks"], ["gd onek din dhore pending"]),
    95: ("visit_after", "VISIT; AFTER", "", ["Do I have to go to the police station after an online GD?"], ["online gd korar por ki thanay jete hobe?"]),
    96: ("criminal_offence", "CRIME", "FIR STOLEN ROBBERY", ["My GD is about a crime, what should I do?"], ["oporadh hole shudhu gd korlei hobe?"]),
    97: ("immediate_threat", "IMMEDIATE", "THREAT DANGER NUM999 CALL", ["Someone is threatening to kill me"], ["jiboner opor humki, ki korbo?"]),
    98: ("identity_misuse", "IDENTITY_MISUSE", "FALSE_GD", ["Someone used my identity to file a GD"], ["keu amar nid use kore gd koreche"]),
    99: ("false_gd", "FALSE_GD", "COMPLAIN", ["Someone filed a false GD against me"], ["amar biruddhe mittha gd koreche"]),
    100: ("official_assistance", "ASSISTANCE", "PROBLEM", ["Where can I get help with online GD?"], ["online gd niye sohayota kothay pabo?"], "EMERGENCY CANT_FILE"),
    # ---- 11 lost items --------------------------------------------------------------------
    101: ("lose_something", "LOST", "SOMETHING COMPLAIN", ["I lost something, what should I do?"], ["kichu hariye gele ki korbo?"]),
    102: ("gd_for_lost_item", "LOST; HOW|PROCESS|APPLY|MAKE|FILE", "SOMETHING COMPLAIN", ["How do I file an online GD for a lost item?"], ["harano jinisher jonno gd kivabe korbo?"], "UNKNOWN AFTER INFO"),
    103: ("lost_electronic_device", "LOST|STOLEN; LAPTOP", "PHONE COMPLAIN", ["I lost my laptop"], ["laptop hariye geche ki korbo?"]),
    104: ("lost_vehicle", "VEHICLE; LOST|STOLEN|ROBBERY", "COMPLAIN", ["My motorcycle was stolen"], ["amar bike hariye geche"]),
    105: ("lost_jewellery", "JEWELRY; LOST|STOLEN|ROBBERY", "COMPLAIN", ["I lost my gold necklace"], ["amar sonar goyna hariye geche"]),
    106: ("lost_wallet_bag", "WALLET; LOST|STOLEN|ROBBERY", "SOMETHING COMPLAIN", ["I lost my wallet"], ["manibag hariye geche ki korbo?"]),
    107: ("lost_documents", "DOCUMENTS; LOST", "COMPLAIN", ["I lost important papers"], ["joruri kagojpotro hariye geche"]),
    108: ("lost_item_info", "INFO; LOST", "SOMETHING NEED", ["What details should I give for a lost item GD?"], ["harano jinisher gd te ki ki tottho dite hobe?"]),
    109: ("lost_unknown_place", "LOST; UNKNOWN|WHERE", "SOMETHING", ["I don't know where I lost it, can I still file a GD?"], ["kothay hariyechi jani na, gd kora jabe?"]),
    110: ("after_lost_item_gd", "LOST; AFTER", "SOMETHING", ["What do I do after filing a GD for a lost item?"], ["harano jinisher gd korar por ki korbo?"]),
    # ---- 12 emergency number ----------------------------------------------------------------
    111: ("emergency_number", "NUMBER|NUM999; EMERGENCY|NUM999", "POLICE", ["What is the police emergency number?"], ["joruri police number koto?"],
          "FIRE_AMBULANCE H24 FEE CANT_REACH STOLEN ROBBERY MISSING_PERSON CALL CONTACT_POLICE"),
    112: ("contact_police_emergency", "EMERGENCY|NUM999; CONTACT_POLICE|CALL|HOW", "POLICE NUM999 NUMBER", ["How do I reach the police in an emergency?"], ["joruri obosthay police ke kivabe pabo?"], "WHEN"),
    113: ("999_services", "FIRE_AMBULANCE", "NUM999", ["Does 999 also cover fire service and ambulance?"], ["999 e ki fire service ar ambulance pawa jay?"]),
    114: ("when_call_999", "NUM999; WHEN", "EMERGENCY CALL NUMBER", ["In which situations should I call 999?"], ["kokhon 999 e call korbo?"], "SAY INFO"),
    115: ("999_24_hours", "H24", "NUM999", ["Is 999 open at night?"], ["999 ki 24 ghonta khola?"]),
    116: ("999_free", "NUM999; FEE", "CALL", ["Does calling 999 cost money?"], ["999 e call korte taka lage?"]),
    117: ("999_information", "NUM999; INFO|SAY", "CALL WHEN", ["What should I tell the 999 operator?"], ["999 e call dile ki ki bolte hobe?"]),
    118: ("999_cant_reach", "CANT_REACH", "NUM999 CALL", ["999 is not connecting"], ["999 e call jacche na ki korbo?"]),
    119: ("999_theft_robbery_missing", "NUM999; STOLEN|ROBBERY|MISSING_PERSON", "CALL", ["Can I call 999 about a robbery?"], ["churi hole ki 999 e call kora jabe?"]),
    121: ("gd_full_form", "FULL_FORM", "DEFINITION", ["What does GD stand for?", "GD full form"], ["GD er full meaning ki", "gd er purno rup ki?"]),
    120: ("urgent_cannot_file", "EMERGENCY|DANGER; CANT_FILE|ASSISTANCE|VISIT", "NOT_SUBMITTED POLICE", ["I need police help urgently and can't file an online GD"], ["joruri police sahajjo dorkar, online gd korte parchi na"]),
}


def split_concepts(s):
    return [c for c in s.split() if c]


def main():
    bank = json.loads((GD / "questions_120.json").read_text(encoding="utf-8"))
    en = json.loads((GD / "answers_en.json").read_text(encoding="utf-8"))
    bn = json.loads((GD / "answers_bn.json").read_text(encoding="utf-8"))
    bn_questions = {qid: q for path in sorted((GD / "source").glob("answers_bn_batch*.txt"))
                    for qid, q, _b in parse(path)}
    used_bn = set()
    faqs = []
    for cat in bank["categories"]:
        for q in cat["questions"]:
            qid = q["id"]
            intent, req, opt, alt_en, alt_bl = SPEC[qid][:5]
            forbid = SPEC[qid][5] if len(SPEC[qid]) > 5 else ""
            ans_en = f"**{q['en']}**\n\n{en[str(qid)]}"
            if qid in BN_MISSING:
                ans_bn = f"**{q['bn']}**\n\n{BN_MISSING_NOTE}\n\n{en[str(qid)]}"
                bn_src, alt_bn = None, []
            else:
                bn_src = BN_SOURCE.get(qid, qid)
                used_bn.add(bn_src)
                ans_bn = f"**{q['bn']}**\n\n{bn[str(bn_src)]}"
                # the owner's own Bangla wording -- only when that pasted number IS this question
                alt_bn = [bn_questions[bn_src]] if bn_src == qid and qid not in BN_ALT_SKIP else []
            required = [[c.strip() for c in slot.split("|") if c.strip()] for slot in req.split(";")]
            optional = sorted(set(split_concepts(opt)) - {c for s in required for c in s})
            for c in [c for s in required for c in s] + optional + split_concepts(forbid):
                assert c in CONCEPT_KIND, f"Q{qid}: unknown concept {c}"
            faqs.append({
                "id": qid, "category": cat["code"], "category_en": cat["title_en"], "category_bn": cat["title_bn"],
                "intent": intent, "question_en": q["en"], "question_bn": q["bn"],
                "answer_en": ans_en, "answer_bn": ans_bn,
                "answer_source": {"en": f"answers_en.json#{qid}", "bn": f"answers_bn.json#{bn_src}" if bn_src else "missing (English shown)"},
                "match": {"required": required, "optional": optional, "forbid": split_concepts(forbid)},
                "alt_expressions": {"en": alt_en, "bn": alt_bn, "banglish": alt_bl},
            })
    assert sorted(f["id"] for f in faqs) == list(range(1, len(faqs) + 1))
    assert len({f["intent"] for f in faqs}) == len(faqs), "intent slugs must be unique"
    unassigned = {str(k): {"question_bn": bn_questions[k], "answer_bn": bn[str(k)]}
                  for k in sorted(bn_questions) if k not in used_bn}
    doc = {
        "version": 1,
        "description": f"{len(faqs)} Online GD FAQ questions with active answers and intent-matching specs. "
                       "Built by scripts/build_gd_faq_dataset.py; concepts in app/retrieval/gd_lexicon.py.",
        "bn_missing": sorted(BN_MISSING),
        "bn_paired_by_meaning": {str(k): v for k, v in sorted(BN_SOURCE.items())},
        "unassigned_bn": unassigned,
        "categories": [{"code": c["code"], "title_en": c["title_en"], "title_bn": c["title_bn"],
                        "question_ids": [q["id"] for q in c["questions"]]} for c in bank["categories"]],
        "faqs": faqs,
    }
    OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}: {len(faqs)} FAQs; Bangla paired by meaning: {BN_SOURCE}; "
          f"Bangla missing: {sorted(BN_MISSING)}; unassigned pasted Bangla answers: {sorted(int(k) for k in unassigned)}")


if __name__ == "__main__":
    main()
