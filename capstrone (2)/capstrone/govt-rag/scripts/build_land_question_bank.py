# -*- coding: utf-8 -*-
"""Builds data/land_faq/questions.json -- the Land Service question bank supplied by the
project owner (50 questions, 7 segments), English and Bangla verbatim from
data/land_faq/source/questions_en.md and questions_bn.md.

    python scripts/build_land_question_bank.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "data" / "land_faq"
SRC = OUT_DIR / "source"
_EN_DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
_SEG_RE = re.compile(r"^Segment\s+(\d+)\s*:\s*(.+?)\s*$")
_Q_RE = re.compile(r"^([0-9০-৯]+)\.\s+(.+)$")
_RANGE_RE = re.compile(r"\((?:Questions|প্রশ্ন)\s*([0-9০-৯]+)\s*[–-]\s*([0-9০-৯]+)\)")


def parse(path: Path):
    """-> header line, [(segment_no, title_line, [(qno, question), ...]), ...]"""
    header, segs = None, []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        if m := _SEG_RE.match(line):
            segs.append((int(m.group(1)), line, []))
        elif m := _Q_RE.match(line):
            segs[-1][2].append((int(m.group(1).translate(_EN_DIGITS)), m.group(2).strip()))
        elif header is None and not segs:
            header = line
    return header, segs


def main():
    header_en, en = parse(SRC / "questions_en.md")
    header_bn, bn = parse(SRC / "questions_bn.md")
    assert [(s, [q for q, _ in qs]) for s, _t, qs in en] == [(s, [q for q, _ in qs]) for s, _t, qs in bn], \
        "English and Bangla lists do not line up"
    cats = []
    for (seg, t_en, qs_en), (_s, t_bn, qs_bn) in zip(en, bn):
        for title in (t_en, t_bn):   # each segment title states its own range, e.g. (Questions 1–10)
            r = _RANGE_RE.search(title)
            lo, hi = (int(x.translate(_EN_DIGITS)) for x in r.groups())
            assert [q for q, _ in qs_en] == list(range(lo, hi + 1)), title
        cats.append({"code": str(seg), "title_en": t_en, "title_bn": t_bn,
                     "questions": [{"id": q, "en": e, "bn": b} for (q, e), (_q, b) in zip(qs_en, qs_bn)]})
    ids = [q["id"] for c in cats for q in c["questions"]]
    assert ids == list(range(1, len(ids) + 1)), "question numbers must run 1..N without gaps"
    doc = {"description": f"Bangladesh Land Service question bank ({len(ids)} questions, {len(cats)} segments), supplied by "
                          "the project owner; English and Bangla verbatim.",
           "header_en": header_en, "header_bn": header_bn, "num_questions": len(ids), "categories": cats}
    (OUT_DIR / "questions.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"wrote {len(ids)} questions in {len(cats)} segments")


if __name__ == "__main__":
    main()
