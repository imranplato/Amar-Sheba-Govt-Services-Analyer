# -*- coding: utf-8 -*-
"""
Compact summary of every education_certificate_correction record:
chunk_id, a guessed level (PSC/JSC/SSC/HSC/generic), a guessed field
(own_name/father_name/mother_name/dob/roll_reg_year/other), and the
English question -- so we can sanity-check the classification logic
before writing any answer replacements.

READ-ONLY.
"""
import json
import pathlib

PATH = pathlib.Path("data/processed/kb_chunks_all.json")
SERVICE_ID = "education_certificate_correction"

LEVELS = ["PSC", "JSC", "SSC", "HSC"]

FIELD_KEYWORDS = {
    "own_name": ["own name", "candidate's name", "student's name", "নিজের নাম"],
    "father_name": ["father's name", "father name", "বাবার নাম", "পিতার নাম"],
    "mother_name": ["mother's name", "mother name", "মায়ের নাম", "মাতার নাম"],
    "dob": ["date of birth", "birth date", "জন্ম তারিখ", "জন্মতারিখ"],
    "roll_reg_year": ["roll number", "registration number", "exam year",
                       "রোল নম্বর", "রেজিস্ট্রেশন নম্বর", "পরীক্ষার সাল"],
}


def guess_level(text):
    up = text.upper()
    for lvl in LEVELS:
        if lvl in up:
            return lvl
    return "generic"


def guess_field(text):
    low = text.lower()
    for field, kws in FIELD_KEYWORDS.items():
        for kw in kws:
            if kw.lower() in low:
                return field
    return "OTHER/UNCLEAR"


def main():
    data = json.loads(PATH.read_text(encoding="utf-8"))
    matches = [r for r in data if isinstance(r, dict) and r.get("service_id") == SERVICE_ID]

    print(f"Total education_certificate_correction records: {len(matches)}\n")

    from collections import Counter
    combo_counter = Counter()

    for rec in matches:
        q_en = rec.get("_orig_question_en") or ""
        q_bn = rec.get("_orig_question_bn") or ""
        probe = q_en + " " + (rec.get("subtopic") or "") + " " + (rec.get("topic") or "")
        level = guess_level(probe)
        field = guess_field(probe)
        combo_counter[(level, field)] += 1
        short_q = q_en[:90].replace("\n", " ")
        print(f"{rec.get('chunk_id')}\t{level}\t{field}\t{short_q}")

    print("\n--- Counts by (level, field) ---")
    for combo, n in sorted(combo_counter.items()):
        print(f"{combo}: {n}")


if __name__ == "__main__":
    main()
