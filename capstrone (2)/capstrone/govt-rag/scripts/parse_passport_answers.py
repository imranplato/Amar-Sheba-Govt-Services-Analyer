# -*- coding: utf-8 -*-
"""Builds data/passport_faq/answers.json from the owner's answer files
(source/answers_bn.md; source/answers_en.md once supplied), verbatim, and checks
every answer's question line against the question bank (questions.json).

Layout: "Q001. <question>" then "উত্তর: <answer>" ("Answer:" in English); an answer
may continue over several lines (numbered steps) until the next question.

    python scripts/parse_passport_answers.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "data" / "passport_faq"
_Q_RE = re.compile(r"^Q0*(\d+)\.\s+(.+)$")
_A_RE = re.compile(r"^(?:উত্তর|Answer)\s*:\s*(.*)$")


def parse(path: Path) -> dict[int, tuple[str, str]]:
    out, qid, question, lines = {}, None, None, None

    def flush():
        if qid is not None:
            assert lines is not None, f"Q{qid}: no answer"
            assert qid not in out, f"Q{qid} answered twice"
            out[qid] = (question, "\n".join(lines).strip())

    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.rstrip()
        if m := _Q_RE.match(line.strip()):
            flush()
            qid, question, lines = int(m.group(1)), m.group(2).strip(), None
        elif m := _A_RE.match(line.strip()):
            lines = [m.group(1).strip()] if m.group(1).strip() else []
        elif lines is not None and line.strip():
            lines.append(line.strip())
    flush()
    return out


def main():
    bank = {q["id"]: q for c in json.loads((DIR / "questions.json").read_text(encoding="utf-8"))["categories"] for q in c["questions"]}
    answers, problems = {}, []
    for lang in ("bn", "en"):
        path = DIR / "source" / f"answers_{lang}.md"
        if not path.exists():
            continue
        for qid, (question, answer) in parse(path).items():
            if qid not in bank:
                problems.append(f"Q{qid:03d}: not in the question bank")
                continue
            if bank[qid][lang] and question != bank[qid][lang]:
                problems.append(f"Q{qid:03d} {lang}: answer file says {question!r}, bank says {bank[qid][lang]!r}")
            answers.setdefault(qid, {})[lang] = answer
    missing = {lang: [q for q in bank if lang not in answers.get(q, {})] for lang in ("bn", "en")}
    doc = {"description": "Passport answers supplied by the project owner, verbatim.",
           "num_answers": {lang: len(bank) - len(missing[lang]) for lang in missing},
           "answers": {str(q): answers[q] for q in sorted(answers)}}
    (DIR / "answers.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"wrote answers: {doc['num_answers']}; missing bn: {missing['bn'] or 'none'}; "
          f"missing en: {'all' if len(missing['en']) == len(bank) else missing['en'] or 'none'}")
    print("question-text mismatches:" if problems else "all question texts match the bank", *problems, sep="\n")


if __name__ == "__main__":
    main()
