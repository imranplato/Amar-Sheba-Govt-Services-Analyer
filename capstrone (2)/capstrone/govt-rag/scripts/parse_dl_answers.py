# -*- coding: utf-8 -*-
"""Parses pasted driving-license answer batches (data/driving_license_faq/source/
answers_<lang>_batch*.txt) and matches each answer to the 100-question bank
(data/driving_license_faq/questions_100.json) BY QUESTION TEXT -- the numbers
in a pasted batch are not trusted (the first Bangla batch labels the learner
download question "17" although it is question 13 in the bank).

Writes data/driving_license_faq/answers_<lang>.json  {bank_id: answer_body}
and prints which bank questions are answered, missing, or overlap with the 16
answers that already exist in app/generation/direct.py.

Run:  python scripts/parse_dl_answers.py bn
"""
import glob
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DL = ROOT / "data" / "driving_license_faq"

Q_LINE = re.compile(r"^[০-৯0-9]{1,3}\.\s*(প্রশ্ন|Question|Q)\s*[:：]\s*(.+)$")
A_PREFIX = re.compile(r"^(উত্তর|Answer|A)\s*[:：]\s*")
BN_DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
JUNK = re.compile(r"^(সেগমেন্ট|Segment)\s|^.{0,60}\+\d+$")


def key(text: str) -> str:
    t = unicodedata.normalize("NFC", text).lower()
    t = t.replace("ী", "ি").replace("ূ", "ু")
    return re.sub(r"[^\wঀ-৿]+", "", t)


def format_body(lines):
    out = ""
    for i, line in enumerate(lines):
        if i == 0:
            out = line
            continue
        prev = lines[i - 1]
        is_item = bool(re.match(r"^(- |\d+\. )", line))
        tight = is_item and (bool(re.match(r"^(- |\d+\. )", prev)) or prev.endswith(":"))
        out += ("\n" if tight else "\n\n") + line
    return out


def parse(paths):
    items, cur_q, cur_label, buf = [], None, None, []
    for path in paths:
        for raw in Path(path).read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            m = Q_LINE.match(line)
            if m:
                if cur_q:
                    items.append((cur_label, cur_q, format_body(buf)))
                cur_label = int(line.split(".")[0].translate(BN_DIGITS))
                cur_q, buf = m.group(2).strip(), []
                continue
            if not line or JUNK.match(line):
                continue
            buf.append(A_PREFIX.sub("", line))
    if cur_q:
        items.append((cur_label, cur_q, format_body(buf)))
    return items


C_Q_LINE = re.compile(r"^Q(\d{1,3})\.\s*(.+)$")
C_SECTION = {"English Answer:": "en", "বাংলা উত্তর:": "bn"}
C_JUNK = re.compile(r"^Official verification:")


def parse_combined(paths, lang):
    """Batches pasted as 'Q2. <English question>' followed by an
    'English Answer:' and a 'বাংলা উত্তর:' section. Matched by the English
    question text. Returns (label, english_question, body) for `lang`."""
    items = []
    for path in paths:
        cur_q = cur_label = section = None
        bufs = {}

        def flush():
            if cur_q and bufs.get(lang):
                items.append((cur_label, cur_q, format_body(bufs[lang])))

        for raw in Path(path).read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            m = C_Q_LINE.match(line)
            if m:
                flush()
                cur_label, cur_q, section, bufs = int(m.group(1)), m.group(2).strip(), None, {}
                continue
            if line in C_SECTION:
                section = C_SECTION[line]
                continue
            if not line or section is None or JUNK.match(line) or C_JUNK.match(line):
                continue
            bufs.setdefault(section, []).append(line)
        flush()
    return items


def main(lang):
    bank = json.loads((DL / "questions_100.json").read_text(encoding="utf-8"))
    by_key = {}
    existing = {}
    for cat in bank["categories"]:
        for q in cat["questions"]:
            by_key[key(q[lang])] = q["id"]
            if q.get("existing_answer_key"):
                existing[q["id"]] = q["existing_answer_key"]
    items = parse(sorted(glob.glob(str(DL / "source" / f"answers_{lang}_batch*.txt"))))
    # Paste label -> bank id, learned from the OTHER language's batch (matched by
    # its own question text). Used when this batch rewords a question.
    other = "en" if lang == "bn" else "bn"
    other_by_key = {key(q[other]): q["id"] for c in bank["categories"] for q in c["questions"]}
    label_to_id = {}
    for label, q, _b in parse(sorted(glob.glob(str(DL / "source" / f"answers_{other}_batch*.txt")))):
        if key(q) in other_by_key:
            label_to_id[label] = other_by_key[key(q)]
    answers, unmatched, by_label, conflicts = {}, [], [], []
    for label, q, body in items:
        qid = by_key.get(key(q))
        if qid is None and label in label_to_id:
            qid = label_to_id[label]
            by_label.append((label, qid))
        elif qid is not None and label in label_to_id and label_to_id[label] != qid:
            conflicts.append((label, qid, label_to_id[label]))
        if qid is None:
            unmatched.append(q)
        else:
            answers[qid] = body
    # Combined en+bn batches: matched by ENGLISH question text. They never
    # overwrite an answer already taken from a per-language batch.
    en_by_key = {key(q["en"]): q["id"] for c in bank["categories"] for q in c["questions"]}
    combined_added, combined_dupe = [], []
    for label, q, body in parse_combined(sorted(glob.glob(str(DL / "source" / "answers_combined_batch*.txt"))), lang):
        qid = en_by_key.get(key(q))
        if qid is None:
            unmatched.append(q)
        elif qid in answers:
            combined_dupe.append((label, qid))
        else:
            answers[qid] = body
            combined_added.append((label, qid))
    out = DL / f"answers_{lang}.json"
    out.write_text(json.dumps({str(k): answers[k] for k in sorted(answers)}, ensure_ascii=False, indent=1), encoding="utf-8")
    all_ids = sorted(q["id"] for c in bank["categories"] for q in c["questions"])
    missing = [i for i in all_ids if i not in answers]
    print(f"parsed {len(items)} answers -> {len(answers)} matched to bank questions, wrote {out.relative_to(ROOT)}")
    print("unmatched question texts:", unmatched or "none")
    print(f"matched via the {other} batch's numbering (reworded questions):", [f"#{l}->Q{i}" for l, i in by_label] or "none")
    print("text match disagrees with numbering:", conflicts or "none")
    print("combined batch: added", [f"#{l}->Q{i}" for l, i in combined_added] or "none")
    print("combined batch: skipped, question already answered:", [f"#{l}->Q{i}" for l, i in combined_dupe] or "none")
    print("bank questions WITHOUT an answer in this language:", missing)
    print("of those, already answered in direct.py:", [i for i in missing if i in existing])
    print("still needing an answer:", [i for i in missing if i not in existing])
    print("new answer supplied for a question that already had one:", sorted(i for i in answers if i in existing))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "bn")
