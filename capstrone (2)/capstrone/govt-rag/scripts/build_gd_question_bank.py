# -*- coding: utf-8 -*-
"""Builds data/online_gd_faq/questions_120.json from the project owner's two
pasted lists (data/online_gd_faq/source/questions_en.txt, questions_bn.txt):
120 Online GD questions in 12 segments, English + Bangla, paired by number.

Segment titles: English from the "Segment N: <title> (Qa–Qb)" line, Bangla
from the line right under it in the Bangla list. The one-line Bangla note
under Segment 11 in the English list is a remark, not a question, and is
skipped. Question text is kept exactly as supplied.

Run:  python scripts/build_gd_question_bank.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "online_gd_faq" / "source"
OUT = ROOT / "data" / "online_gd_faq" / "questions_120.json"

SEG = re.compile(r"^Segment\s+(\d+):\s*(.+?)\s*\(Q\d+\s*[–-]\s*Q\d+\)\s*$")
Q = re.compile(r"^([0-9০-৯]{1,3})\.\s+(.+)$")
BN_DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")


def parse(path: Path):
    segs, cur, expect_title = [], None, False
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            continue
        m = SEG.match(line)
        if m:
            cur = {"code": m.group(1), "title": m.group(2), "subtitle": None, "questions": []}
            segs.append(cur)
            expect_title = True
            continue
        m = Q.match(line)
        if m:
            cur["questions"].append((int(m.group(1).translate(BN_DIGITS)), m.group(2).strip()))
            expect_title = False
            continue
        if expect_title and cur["subtitle"] is None:
            cur["subtitle"] = line          # Bangla segment title / Segment-11 note
        expect_title = False
    return segs


def main():
    en, bn = parse(SRC / "questions_en.txt"), parse(SRC / "questions_bn.txt")
    assert [s["code"] for s in en] == [s["code"] for s in bn] == [str(i) for i in range(1, 13)]
    cats = []
    for se, sb in zip(en, bn):
        ids_en = [i for i, _ in se["questions"]]
        ids_bn = [i for i, _ in sb["questions"]]
        assert ids_en == ids_bn, (se["code"], ids_en, ids_bn)
        bn_q = dict(sb["questions"])
        cats.append({
            "code": se["code"], "title_en": se["title"], "title_bn": sb["subtitle"],
            "questions": [{"id": i, "en": q, "bn": bn_q[i]} for i, q in se["questions"]],
        })
    # questions the owner added later (source/questions_additions.json)
    extra = json.loads((SRC / "questions_additions.json").read_text(encoding="utf-8"))["questions"]
    for q in extra:
        cat = next(c for c in cats if c["code"] == q["segment"])
        cat["questions"].append({"id": q["id"], "en": q["en"], "bn": q["bn"]})
    ids = sorted(q["id"] for c in cats for q in c["questions"])
    assert ids == list(range(1, len(ids) + 1)), ids
    doc = {"description": f"{len(ids)} Online GD questions in 12 segments (Bangla + English), as supplied by the project owner. "
                          "Built by scripts/build_gd_question_bank.py. Answers are added separately.",
           "categories": cats}
    OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}: {len(ids)} questions in {len(cats)} segments (added: {[q['id'] for q in extra]})")


if __name__ == "__main__":
    main()
