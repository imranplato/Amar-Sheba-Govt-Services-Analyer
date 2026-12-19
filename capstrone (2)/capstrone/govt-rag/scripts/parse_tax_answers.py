# -*- coding: utf-8 -*-
"""Builds data/income_tax_faq/answers.json from the owner's answer batches
(source/answers_q*.txt), verbatim, and checks every answer's question text
against the question bank (questions.json) -- English and Bangla.

    python scripts/parse_tax_answers.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "data" / "income_tax_faq"
LABELS = {"Question (English):": "q_en", "Answer (English):": "en", "প্রশ্ন (বাংলা):": "q_bn", "উত্তর (বাংলা):": "bn"}


def parse(text):
    out, cur = {}, None
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if re.fullmatch(r"\d{3}", line):
            cur = out.setdefault(int(line), {})
            continue
        for label, key in LABELS.items():
            if line.startswith(label):
                assert key not in cur, f"duplicate {key} in Q{line}"
                cur[key] = line[len(label):].strip()
                break
        else:
            raise ValueError(f"unexpected line: {line[:80]}")
    return out


def main():
    bank = {q["id"]: q for c in json.loads((DIR / "questions.json").read_text(encoding="utf-8"))["categories"] for q in c["questions"]}
    answers = {}
    for f in sorted((DIR / "source").glob("answers_q*.txt")):
        for qid, rec in parse(f.read_text(encoding="utf-8")).items():
            assert qid not in answers, f"Q{qid} answered twice"
            assert set(rec) == set(LABELS.values()), f"Q{qid} incomplete: {sorted(rec)}"
            answers[qid] = rec
    problems = []
    for qid, rec in sorted(answers.items()):
        if qid not in bank:
            problems.append(f"Q{qid:03d}: not in the question bank")
            continue
        for lang in ("en", "bn"):
            if rec[f"q_{lang}"].replace("–", "-") != bank[qid][lang].replace("–", "-"):   # en dash vs hyphen only
                problems.append(f"Q{qid:03d} {lang}: answer file says {rec[f'q_{lang}']!r}, bank says {bank[qid][lang]!r}")
    missing = sorted(set(bank) - set(answers))
    doc = {"description": "Income Tax answers supplied by the project owner, English and Bangla, verbatim.",
           "num_answers": len(answers),
           "answers": {str(q): {"en": r["en"], "bn": r["bn"]} for q, r in sorted(answers.items())}}
    (DIR / "answers.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"wrote {len(answers)} answers; missing: {missing or 'none'}")
    print("question-text mismatches:" if problems else "all question texts match the bank", *problems, sep="\n")


if __name__ == "__main__":
    main()
