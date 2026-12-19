# -*- coding: utf-8 -*-
"""Parses the pasted Online GD answers (data/online_gd_faq/source/) and pairs
them with the 120-question bank (data/online_gd_faq/questions_120.json).

  answers_<lang>_batch*.txt    the full answer set ("Q12. <question>" + "Answer:" / "উত্তর:")
  answers_<lang>_updates.txt   updated answers that REPLACE the batch answer for
                               the same question (the replaced one is kept in
                               answers_<lang>_superseded.json)

Writes data/online_gd_faq/answers_<lang>.json {id: answer} (the active answers).
The answer text is kept as supplied; only line breaks are normalised (one
blank line between paragraphs, list items kept together).

Run:  python scripts/parse_gd_answers.py en
"""
import glob
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GD = ROOT / "data" / "online_gd_faq"
Q_LINE = re.compile(r"^Q\s*([0-9০-৯]{1,3})\s*[.:।]\s*(.+)$")
A_PREFIX = re.compile(r"^(Answer|উত্তর|English Answer|বাংলা উত্তর)\s*[:：]\s*")
SKIP = re.compile(r"^(Segment\s+\d+|Updated\s+Q\s*\d+|সেগমেন্ট\s|আপডেট)")
BN_DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
ITEM = re.compile(r"^(- |\d+\. )")


def format_body(lines):
    out = ""
    for i, line in enumerate(lines):
        if i == 0:
            out = line
            continue
        prev = lines[i - 1]
        # list items stay together and sit right under the line introducing
        # them; anything after a list starts a new paragraph (in Markdown a
        # line directly under a bullet would be glued onto that bullet)
        tight = bool(ITEM.match(line)) and (bool(ITEM.match(prev)) or prev.endswith(":"))
        out += ("\n" if tight else "\n\n") + line
    return out


def parse(path):
    items, cur, buf = [], None, []
    for raw in Path(path).read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        m = Q_LINE.match(line)
        if m:
            if cur:
                items.append((*cur, format_body(buf)))
            cur, buf = (int(m.group(1).translate(BN_DIGITS)), m.group(2).strip()), []
            continue
        if not line or SKIP.match(line) or cur is None:
            continue
        line = A_PREFIX.sub("", line)
        if line:
            buf.append(line)
    if cur:
        items.append((*cur, format_body(buf)))
    return items


def norm(t):
    return re.sub(r"[^\w]+", "", t.lower())


def main(lang):
    bank = {q["id"]: q for c in json.loads((GD / "questions_120.json").read_text(encoding="utf-8"))["categories"]
            for q in c["questions"]}   # (file name kept; it also holds questions added later)
    answers, superseded, mismatched = {}, {}, []
    for path in sorted(glob.glob(str(GD / "source" / f"answers_{lang}_batch*.txt"))):
        for qid, q, body in parse(path):
            if norm(q) != norm(bank[qid][lang]):
                mismatched.append((qid, q))
            answers[qid] = body
    updated = []
    up = GD / "source" / f"answers_{lang}_updates.txt"
    if up.exists():
        for qid, q, body in parse(up):
            if norm(q) != norm(bank[qid][lang]):
                mismatched.append((qid, q))
            if qid in answers:
                superseded[qid] = answers[qid]
            answers[qid] = body
            updated.append(qid)
    (GD / f"answers_{lang}.json").write_text(
        json.dumps({str(k): answers[k] for k in sorted(answers)}, ensure_ascii=False, indent=1), encoding="utf-8")
    (GD / f"answers_{lang}_superseded.json").write_text(
        json.dumps({str(k): superseded[k] for k in sorted(superseded)}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{lang}: {len(answers)} answers, updated (active = new version): {updated}")
    print("question text differs from the bank:", mismatched or "none")
    print("bank questions without an answer:", [i for i in sorted(bank) if i not in answers] or "none")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "en")
