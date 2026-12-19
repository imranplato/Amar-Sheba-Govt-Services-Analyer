# -*- coding: utf-8 -*-
"""Builds data/education_faq/questions_105.json -- the 105-question Education
Certificate question bank (7 sections) supplied by the project owner.

English text is the owner's, verbatim. Bangla ("bn") is filled in from
data/education_faq/source/questions_bn.txt once the owner provides it (same
"N. question" lines, section titles as "S<n>. title" lines); until then each
"bn" is null and the Bangla list falls back to the English text.

    python scripts/build_edu_question_bank.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "data" / "education_faq"
SRC = OUT_DIR / "source"

# (code, title_en, [(subheading_en or None, [(id, question_en), ...]), ...])
SECTIONS = [
    ("1", "Basic Information (Q1–Q15)", [(None, [
        (1, "What types of educational certificates are issued by education boards in Bangladesh?"),
        (2, "Which education board is responsible for issuing SSC and HSC certificates?"),
        (3, "What is the difference between a marksheet, academic transcript and certificate?"),
        (4, "What is the difference between a provisional certificate and an original certificate?"),
        (5, "What is an academic transcript?"),
        (6, "What is a registration card in the education board system?"),
        (7, "What is a student registration number?"),
        (8, "What is a roll number and why is it important?"),
        (9, "What is the difference between SSC and Dakhil certificates?"),
        (10, "What is the difference between HSC and Alim certificates?"),
        (11, "How many education boards are there in Bangladesh?"),
        (12, "Which education board is responsible for Madrasa education?"),
        (13, "Which education board is responsible for Technical education?"),
        (14, "Can a student collect an academic certificate years after passing the examination?"),
        (15, "Where can I find official information about education board services?"),
        (106, "What are the full meanings of SSC, HSC, JSC and PSC?"),   # added by the owner after Q1-Q105
    ])]),
    ("2", "Application, Collection and Duplicate (Q16–Q35)", [(None, [
        (16, "How can I apply for an original SSC certificate?"),
        (17, "How can I apply for an original HSC certificate?"),
        (18, "How can I collect my original academic certificate?"),
        (19, "What documents are required to collect an original certificate?"),
        (20, "Can someone else collect my certificate on my behalf?"),
        (21, "How can I apply for a duplicate SSC certificate?"),
        (22, "How can I apply for a duplicate HSC certificate?"),
        (23, "What should I do if I lose my original academic certificate?"),
        (24, "Is a General Diary (GD) required to apply for a duplicate certificate?"),
        (25, "What documents are required for a duplicate certificate application?"),
        (26, "How much does it cost to obtain a duplicate certificate?"),
        (27, "How can I pay the certificate application fee?"),
        (28, "How long does it take to receive a duplicate certificate?"),
        (29, "How can I check the status of my certificate application?"),
        (30, "Can I apply for a duplicate marksheet?"),
        (31, "How can I obtain a duplicate academic transcript?"),
        (32, "Can I apply for a certificate if my school or college is closed?"),
        (33, "Can I collect my certificate from an education board office?"),
        (34, "What should I do if my certificate is damaged?"),
        (35, "Can I apply for a new certificate if my original certificate is unreadable?"),
    ])]),
    ("3", "Name Correction (Q36–Q50)", [(None, [
        (36, "How can I correct my name on an SSC certificate?"),
        (37, "How can I correct my name on an HSC certificate?"),
        (38, "How can I correct my father's name on an academic certificate?"),
        (39, "How can I correct my mother's name on an academic certificate?"),
        (40, "What documents are required for name correction?"),
        (41, "Can I correct the spelling of my name on an academic certificate?"),
        (42, "Can I change my name completely on an academic certificate?"),
        (43, "Can I correct my parents' names on both SSC and HSC certificates?"),
        (44, "Is a birth registration certificate required for academic name correction?"),
        (45, "Is a National Identity Card (NID) required for name correction?"),
        (46, "Can I correct my name if it is different on my birth certificate and academic certificate?"),
        (47, "How can I correct my name if my NID and SSC certificate contain different spellings?"),
        (48, "How much does it cost to correct a name on an academic certificate?"),
        (49, "How long does the name correction process take?"),
        (50, "How can I check the status of my name correction application?"),
    ])]),
    ("4", "Date of Birth, Registration, Roll and Result (Q51–Q65)", [(None, [
        (51, "How can I correct my date of birth on an SSC certificate?"),
        (52, "How can I correct my date of birth on an HSC certificate?"),
        (53, "What documents are required for date of birth correction?"),
        (54, "Can I change my date of birth after passing the SSC examination?"),
        (55, "Can I correct my date of birth if it is different on my birth certificate and academic certificate?"),
        (56, "How can I correct my registration number on an academic certificate?"),
        (57, "What should I do if my registration card contains incorrect information?"),
        (58, "How can I correct a wrong roll number on my academic record?"),
        (59, "What should I do if my SSC or HSC result is missing from the online database?"),
        (60, "How can I correct an incorrect subject-wise result?"),
        (61, "What should I do if my examination result shows absent incorrectly?"),
        (62, "How can I apply for a result re-scrutiny or board challenge?"),
        (63, "How can I check the result of a board challenge application?"),
        (64, "Can I correct my academic information after receiving the original certificate?"),
        (65, "How can I obtain a corrected marksheet after a result correction?"),
    ])]),
    ("5", "PSC → JSC → SSC → HSC Correction Chain (Q66–Q85)", [
        ("Father's Name Correction", [
            (66, "How can I correct my father's name on my PSC certificate?"),
            (67, "How can I correct my father's name on my JSC certificate?"),
            (68, "How can I correct my father's name on my SSC certificate?"),
            (69, "How can I correct my father's name on my HSC certificate?"),
        ]),
        ("Mother's Name Correction", [
            (70, "How can I correct my mother's name on my PSC certificate?"),
            (71, "How can I correct my mother's name on my JSC certificate?"),
            (72, "How can I correct my mother's name on my SSC certificate?"),
            (73, "How can I correct my mother's name on my HSC certificate?"),
        ]),
        ("Date of Birth Correction", [
            (74, "How can I correct my date of birth on my PSC certificate?"),
            (75, "How can I correct my date of birth on my JSC certificate?"),
            (76, "How can I correct my date of birth on my SSC certificate?"),
            (77, "How can I correct my date of birth on my HSC certificate?"),
        ]),
        ("Correction Chain and Related Issues", [
            (78, "What is the proper sequence for correcting personal information from PSC to HSC certificates?"),
            (79, "Do I need to correct my PSC certificate before correcting my JSC certificate?"),
            (80, "Can I correct my SSC certificate without correcting my JSC certificate first?"),
            (81, "Can I correct my HSC certificate if my SSC certificate contains incorrect information?"),
            (82, "If my name is incorrect on all academic certificates, which certificate should I correct first?"),
            (83, "Do I need separate applications for correcting information on different academic certificates?"),
            (84, "Which education board should I contact if my certificates were issued by different boards?"),
            (85, "What happens if my birth registration and NID contain different information from my academic certificates?"),
        ]),
    ]),
    ("6", "Verification, Attestation and Foreign Use (Q86–Q100)", [(None, [
        (86, "How can I verify the authenticity of an SSC certificate?"),
        (87, "How can I verify the authenticity of an HSC certificate?"),
        (88, "How can I verify an academic certificate online?"),
        (89, "What information is required to verify an academic certificate?"),
        (90, "How can an employer verify someone's academic certificates?"),
        (91, "How can I obtain an official verification letter from an education board?"),
        (92, "What is certificate attestation?"),
        (93, "What is the difference between certificate verification and attestation?"),
        (94, "How can I attest my SSC and HSC certificates for use abroad?"),
        (95, "Which authorities are responsible for attesting academic certificates in Bangladesh?"),
        (96, "Do I need to attest my academic certificates before applying for a foreign university?"),
        (97, "How can I get my academic certificates verified for studying abroad?"),
        (98, "Do I need to translate my academic certificates into English for foreign use?"),
        (99, "What should I do if a foreign university asks for direct verification from my education board?"),
        (100, "How can I verify and attest my academic certificates for employment abroad?"),
    ])]),
    ("7", "Birth Registration and Academic Certificate Date of Birth Mismatch (Q101–Q105)", [(None, [
        (101, "How can I correct my date of birth on my birth registration certificate?"),
        (102, "What should I do if my birth registration date of birth is different from my PSC certificate?"),
        (103, "What should I do if my birth registration date of birth is different from my JSC certificate?"),
        (104, "What should I do if my birth registration date of birth is different from my SSC certificate?"),
        (105, "What should I do if my birth registration date of birth is different from my HSC certificate?"),
    ])]),
]


def _load_bn():
    """Bangla questions/titles from source/questions_bn.txt, if provided:
    'N. প্রশ্ন' lines for questions, 'S<n>. শিরোনাম' for section titles and
    'H. <english subheading> = <bangla>' for subheadings."""
    p = SRC / "questions_bn.txt"
    q, s, h = {}, {}, {}
    if not p.exists():
        return q, s, h
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if m := re.match(r"^S(\d+)\.\s*(.+)$", line):
            s[m.group(1)] = m.group(2).strip()
        elif m := re.match(r"^H\.\s*(.+?)\s*=\s*(.+)$", line):
            h[m.group(1)] = m.group(2).strip()
        elif m := re.match(r"^(\d+)\.\s*(.+)$", line):
            q[int(m.group(1))] = m.group(2).strip()
    return q, s, h


def main():
    bn_q, bn_s, bn_h = _load_bn()
    cats, ids = [], []
    for code, title, groups in SECTIONS:
        questions = []
        for sub, items in groups:
            for qid, en in items:
                ids.append(qid)
                questions.append({"id": qid, "en": en, "bn": bn_q.get(qid), "subheading_en": sub,
                                  "subheading_bn": bn_h.get(sub) if sub else None})
        cats.append({"code": code, "title_en": title, "title_bn": bn_s.get(code), "questions": questions})
    assert sorted(ids) == list(range(1, 107)), "question ids must be 1..106 (Q106 sits in section 1)"
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    doc = {"description": "Education Certificate question bank (105 questions, 7 sections) supplied by the "
                          "project owner. English verbatim; Bangla added when provided (null = not yet).",
           "num_questions": len(ids), "bangla_available": len(bn_q), "categories": cats}
    (OUT_DIR / "questions_105.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"wrote {len(ids)} questions, {len(bn_q)} with Bangla")


if __name__ == "__main__":
    main()
