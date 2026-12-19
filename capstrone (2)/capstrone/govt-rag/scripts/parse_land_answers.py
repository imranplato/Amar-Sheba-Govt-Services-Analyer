# -*- coding: utf-8 -*-
"""Builds data/land_faq/answers.json from the owner's answer files
(source/answers_en.md; source/answers_bn.md once supplied), verbatim.

Layout: "N. <question?>" then the answer, which may contain numbered steps, bullet
lists and tab-separated tables, until the next question header. A line is a question
header only when its number is the NEXT expected question number and it ends with "?"
(numbered steps inside an answer never end with "?"). "Segment ..." lines and a final
"Note:" / "নোট:" line are kept apart from the answers.

Each answer's own question line is compared with the question list (questions.json);
the owner worded some of them differently, and those differences are reported.

    python scripts/parse_land_answers.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "data" / "land_faq"
_EN_DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
_Q_RE = re.compile(r"^([0-9০-৯]+)\.\s+(.+[?？])\s*$")
_SEG_RE = re.compile(r"^Segment\s+\d+\s*:")
_NOTE_RE = re.compile(r"^(Note|নোট|গুরুত্বপূর্ণ নোট|বিঃদ্রঃ|দ্রষ্টব্য)\s*[:：]")


def parse(path: Path):
    """-> (title line, {qid: (question line, answer text)}, final note or None)"""
    lines = path.read_text(encoding="utf-8").splitlines()
    # an optional title line before "Segment 1"
    title = lines[0].strip() if not (_SEG_RE.match(lines[0].strip()) or _Q_RE.match(lines[0].strip())) else None
    if title:
        lines = lines[1:]
    out, note = {}, None
    qid, question, body = None, None, []

    def flush():
        if qid is not None:
            out[qid] = (question, "\n".join(body).strip())

    for raw in lines:
        line = raw.rstrip()
        s = line.strip()
        m = _Q_RE.match(s)
        if m and int(m.group(1).translate(_EN_DIGITS)) == (qid or 0) + 1:
            flush()
            qid, question, body = int(m.group(1).translate(_EN_DIGITS)), m.group(2).strip(), []
            continue
        if _SEG_RE.match(s):
            continue
        if _NOTE_RE.match(s) and qid == 50:
            note = s
            continue
        if qid is not None:
            body.append(line)
    flush()
    return title, out, note


def main():
    bank = {q["id"]: q for c in json.loads((DIR / "questions.json").read_text(encoding="utf-8"))["categories"] for q in c["questions"]}
    answers, notes, differ = {}, {}, []
    for lang in ("en", "bn"):
        path = DIR / "source" / f"answers_{lang}.md"
        if not path.exists():
            continue
        _title, parsed, note = parse(path)
        assert sorted(parsed) == sorted(bank), f"{lang}: answers for {sorted(set(bank) - set(parsed))} missing"
        for qid, (question, answer) in parsed.items():
            assert answer, f"{lang} Q{qid}: empty answer"
            answers.setdefault(qid, {})[lang] = answer
            answers[qid][f"question_{lang}"] = question
            if question != bank[qid][lang]:
                differ.append((lang, qid, bank[qid][lang], question))
        if note:
            notes[lang] = note
    doc = {"description": "Land Service answers supplied by the project owner, verbatim. question_<lang> is the owner's own "
                          "question line above each answer (some are worded differently from the question list).",
           "num_answers": {lang: sum(1 for a in answers.values() if lang in a) for lang in ("en", "bn")},
           "note": notes, "answers": {str(q): answers[q] for q in sorted(answers)}}
    (DIR / "answers.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"wrote answers: {doc['num_answers']}; final note: {sorted(notes) or 'none'}")
    print(f"{len(differ)} answer headings worded differently from the question list:")
    for lang, qid, listed, own in differ:
        print(f"  {lang} Q{qid}: list  {listed!r}\n           answer {own!r}")


if __name__ == "__main__":
    main()
