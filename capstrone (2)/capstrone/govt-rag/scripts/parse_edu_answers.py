# -*- coding: utf-8 -*-
"""Parses the owner-supplied Education Certificate answers
(data/education_faq/source/answers_<lang>_batch*.txt) into
data/education_faq/answers_<lang>.json  ({"<id>": "<answer text>"}).

The answer text is kept verbatim, except:
  - the "Answer:" / "উত্তর:" / "বাংলা উত্তর:" labels are dropped;
  - a section-title or "Part N: ..." line directly before a "Q<n>." line
    is dropped (it is a heading, not the end of the previous answer);
  - copy-paste citation chips from the source tool ("শিক্ষা মন্ত্রণালয়+1",
    "পররাষ্ট্র মন্ত্রণালয়+1", "Laws of Bangladesh+2") are removed -- they are
    link badges, not part of the answer.
A block holding both languages ("বাংলা উত্তর:" ... "English Answer:" ...)
is split: the part after "English Answer:" goes to the English answers.
A later batch replaces an earlier answer for the same question.

    python scripts/parse_edu_answers.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "data" / "education_faq"
SRC = DIR / "source"

_Q = re.compile(r"^Q(\d+)\.\s*(.+)$")
_LABEL = re.compile(r"^(Answer|উত্তর|বাংলা উত্তর)\s*:\s*$")
_EN_SPLIT = re.compile(r"^English Answer\s*:\s*$")
_HEADING = re.compile(r"^((\d+|[০-৯]+)\.\s+\S|Part\s+\d+\s*:)")
_CHIP = re.compile(r"^\s*[^\n]{1,40}\+\d+\s*$")


def _clean(lines):
    body = "\n".join(lines).strip()
    return re.sub(r"\n{3,}", "\n\n", body)


def parse(text):
    """-> (answers in the file's language, English answers split out of bilingual blocks)"""
    main, extra_en = {}, {}
    cur, buf, en_buf = None, [], None

    def flush():
        if cur is None:
            return
        main[cur] = _clean(buf)
        if en_buf is not None:
            extra_en[cur] = _clean(en_buf)

    for line in text.splitlines():
        s = line.strip()
        if m := _Q.match(s):
            # drop a heading line sitting just before this question
            tgt = en_buf if en_buf is not None else buf
            while tgt and not tgt[-1].strip():
                tgt.pop()
            if tgt and _HEADING.match(tgt[-1].strip()):
                tgt.pop()
            flush()
            cur, buf, en_buf = int(m.group(1)), [], None
            continue
        if cur is None or _LABEL.match(s) or _CHIP.match(line):
            continue
        if _EN_SPLIT.match(s):
            en_buf = []
            continue
        (en_buf if en_buf is not None else buf).append(line.rstrip())
    flush()
    return main, extra_en


def main():
    ans = {"en": {}, "bn": {}}
    for lang in ("en", "bn"):
        for p in sorted(SRC.glob(f"answers_{lang}_batch*.txt")):
            got, extra_en = parse(p.read_text(encoding="utf-8"))
            ans[lang].update(got)
            ans["en"].update(extra_en)
    # the owner's father's-name answers (Q66-69) and their mother's-name versions (Q70-73)
    from parse_edu_parent_answers import HEADINGS, parse as parse_parents
    p_en, p_bn = parse_parents()
    ans["en"].update(p_en)
    ans["bn"].update(p_bn)
    # the owner's own question lines that came with some answers (used as answer headings)
    (DIR / "answers_headings.json").write_text(
        json.dumps({str(k): HEADINGS[k] for k in sorted(HEADINGS)}, ensure_ascii=False, indent=1), encoding="utf-8")
    for lang, d in ans.items():
        (DIR / f"answers_{lang}.json").write_text(
            json.dumps({str(k): d[k] for k in sorted(d)}, ensure_ascii=False, indent=1), encoding="utf-8")
        print(lang, len(d), sorted(d))


if __name__ == "__main__":
    main()
