# -*- coding: utf-8 -*-
"""Builds data/passport_faq/questions.json -- the Passport question bank supplied by
the project owner (100 questions, 11 segments), verbatim from
data/passport_faq/source/questions_bn.md.

English questions: source/questions_en.md if the owner supplies a full English list
(same layout); otherwise the question lines of the owner's English answer file
(source/answers_en.md). The owner has not supplied English SEGMENT titles, so those
are SEGMENT_TITLES_EN below -- translations of the owner's Bangla titles, to be
replaced if the owner sends their own.

    python scripts/build_passport_question_bank.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "data" / "passport_faq"
SRC = OUT_DIR / "source"
_EN_DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
# English translations of the owner's Bangla segment titles (the owner supplied none)
SEGMENT_TITLES_EN = {
    1: "Segment 1: Application basics and online account (Q001–Q011)",
    2: "Segment 2: Passport type, personal information and address (Q012–Q020)",
    3: "Segment 3: ID documents, family information and emergency contact (Q021–Q032)",
    4: "Segment 4: Page count, validity and delivery time (Q033–Q040)",
    5: "Segment 5: Fees and payment (Q041–Q052)",
    6: "Segment 6: Super urgent service and police clearance (Q053–Q058)",
    7: "Segment 7: Required documents and photos (Q059–Q070)",
    8: "Segment 8: Re-issue, lost passport and application status (Q071–Q076)",
    9: "Segment 9: Passport correction rules and undertaking (Ongikarnama) (Q077–Q086)",
    10: "Segment 10: Passport correction documents (Q087–Q091)",
    11: "Segment 11: Passport correction fee, payment and submission (Q092–Q100)",
}
_SEG_RE = re.compile(r"^(?:সেগমেন্ট|Segment)\s+([0-9০-৯]+)\s*:\s*(.+?)\s*$")
_Q_RE = re.compile(r"^Q0*(\d+)\.\s+(.+)$")


def parse(path: Path):
    """-> header line, [(segment_no, title_line, [(qno, question), ...]), ...]"""
    header, segs = None, []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.lower() == "bot:":
            continue
        if m := _SEG_RE.match(line):
            segs.append((int(m.group(1).translate(_EN_DIGITS)), line, []))
        elif m := _Q_RE.match(line):
            segs[-1][2].append((int(m.group(1)), m.group(2).strip()))
        elif header is None and not segs:
            header = line
    return header, segs


def main():
    header_bn, bn = parse(SRC / "questions_bn.md")
    en_path = SRC / "questions_en.md"
    header_en, en = parse(en_path) if en_path.exists() else (None, None)
    if en is None and (SRC / "answers_en.md").exists():
        # English question lines from the owner's English answer file, in the Bangla segments
        en_q = dict(_Q_RE.match(l.strip()).groups() for l in (SRC / "answers_en.md").read_text(encoding="utf-8").splitlines()
                    if _Q_RE.match(l.strip()))
        en_q = {int(k): v.strip() for k, v in en_q.items()}
        assert sorted(en_q) == sorted(q for _s, _t, qs in bn for q, _ in qs), "English questions do not line up with the Bangla list"
        en = [(seg, SEGMENT_TITLES_EN[seg], [(q, en_q[q]) for q, _ in qs]) for seg, _t, qs in bn]
    if en is not None:
        assert [(s, [q for q, _ in qs]) for s, _t, qs in en] == [(s, [q for q, _ in qs]) for s, _t, qs in bn], \
            "English and Bangla lists do not line up"
    cats = []
    for i, (seg, title_bn, qs) in enumerate(bn):
        qs_en = dict(en[i][2]) if en else {}
        cats.append({"code": str(seg), "title_bn": title_bn, "title_en": en[i][1] if en else None,
                     "questions": [{"id": q, "bn": text, "en": qs_en.get(q)} for q, text in qs]})
    ids = [q["id"] for c in cats for q in c["questions"]]
    assert ids == list(range(1, len(ids) + 1)), "question numbers must run 1..N without gaps"
    for c in cats:   # every segment title states its own range, e.g. (Q001–Q011)
        rng = re.search(r"\(Q(\d+)\s*[–-]\s*Q(\d+)\)", c["title_bn"])
        assert rng and [q["id"] for q in c["questions"]] == list(range(int(rng.group(1)), int(rng.group(2)) + 1)), c["code"]
    doc = {"description": f"Bangladesh Passport question bank ({len(ids)} questions, {len(cats)} segments), supplied by the "
                          "project owner, verbatim. English questions: " + ("yes" if en else "not supplied yet") + ".",
           "header_bn": header_bn, "header_en": header_en, "num_questions": len(ids),
           "english_available": bool(en), "categories": cats}
    (OUT_DIR / "questions.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"wrote {len(ids)} questions in {len(cats)} segments; English: {'yes' if en else 'not yet'}")


if __name__ == "__main__":
    main()
