# -*- coding: utf-8 -*-
"""Builds data/income_tax_faq/questions.json -- the Income Tax question bank
supplied by the project owner, English + Bangla, verbatim from:

  source/questions_part1_q001_q065.md   "Segment-wise Question Bank" Q001-Q065,
                                        Segments 1-6 (Segment 6 = online return
                                        filing & tax payment, Q051-Q065)
  source/questions_part2_q051_q100.md   "Income Tax Guide 2025-2026" Q051-Q100,
                                        Segments 5-10

Both files number questions Q051-Q065 -- for different questions. The owner
removed part 1's Q051-Q065 (its Segment 6, online return filing) from the bank
(2026-11-14), so: part 1 gives Q001-Q050 (Segments 1-5), part 2 gives Q051-Q100
(Segments 5-10) with its own numbers. Both files have a Segment 5 "Investment
Tax Rebate" (part 1 Q048-Q050, part 2 Q051-Q055): they form one Segment 5.

    python scripts/build_tax_question_bank.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "data" / "income_tax_faq"
SRC = OUT_DIR / "source"
PARTS = ["questions_part1_q001_q065.md", "questions_part2_q051_q100.md"]
REMOVED = {"questions_part1_q001_q065.md": set(range(51, 66))}   # owner removed these (part 1 Segment 6)
_BN_DIGITS = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")
_EN_DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")


def _parse_half(text):
    """-> [(segment_no, segment_name, [(qno, question), ...]), ...] for one language half."""
    segs = []
    for line in text.splitlines():
        line = line.strip()
        if m := re.match(r"^###\s+(?:Segment|বিভাগ)\s+([0-9০-৯]+)\s*:\s*(.+?)\s*\(Q\d+\s*[–-]\s*Q\d+\)\s*$", line):
            segs.append((int(m.group(1).translate(_EN_DIGITS)), m.group(2).strip(), []))
        elif m := re.match(r"^Q?0*(\d+)\.\s+(.+)$", line):
            segs[-1][2].append((int(m.group(1)), m.group(2).strip()))
    return segs


def main():
    by_code: dict[int, dict] = {}
    for name in PARTS:
        text = (SRC / name).read_text(encoding="utf-8")
        en_text, bn_text = re.split(r"(?m)^---\s*$", text, maxsplit=1)
        en, bn = _parse_half(en_text), _parse_half(bn_text)
        assert [(s, [q for q, _ in qs]) for s, _n, qs in en] == [(s, [q for q, _ in qs]) for s, _n, qs in bn], f"{name}: English and Bangla do not line up"
        removed = REMOVED.get(name, set())
        for (seg, title_en, qs_en), (_seg, title_bn, qs_bn) in zip(en, bn):
            qs = [{"id": q, "en": e, "bn": b} for (q, e), (_q, b) in zip(qs_en, qs_bn) if q not in removed]
            if not qs:
                continue
            cat = by_code.setdefault(seg, {"code": str(seg), "name_en": title_en, "name_bn": title_bn, "questions": []})
            cat["questions"] += qs          # same segment in both files (Segment 5) -> one segment
    cats = []
    for seg in sorted(by_code):
        c = by_code[seg]
        rng = f"(Q{c['questions'][0]['id']:03d}–Q{c['questions'][-1]['id']:03d})"
        cats.append({"code": c["code"], "title_en": f"Segment {seg}: {c['name_en']} {rng}",
                     "title_bn": f"বিভাগ {str(seg).translate(_BN_DIGITS)}: {c['name_bn']} {rng}", "questions": c["questions"]})
    ids = [q["id"] for c in cats for q in c["questions"]]
    assert ids == list(range(1, len(ids) + 1)), "question numbers must run 1..N without gaps"
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    doc = {"description": f"Bangladesh Income Tax question bank ({len(ids)} questions, {len(cats)} segments), supplied by the project "
                          "owner; English and Bangla verbatim. Part 1 Q051-Q065 (online filing) removed by the owner.",
           "num_questions": len(ids), "bangla_available": sum(1 for c in cats for q in c["questions"] if q["bn"]), "categories": cats}
    (OUT_DIR / "questions.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"wrote {len(ids)} questions in {len(cats)} segments: " + ", ".join(f"{c['code']}={len(c['questions'])}" for c in cats))


if __name__ == "__main__":
    main()
