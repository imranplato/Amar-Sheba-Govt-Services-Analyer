# -*- coding: utf-8 -*-
"""Parent's-name answers for the Education FAQ, PSC / JSC / SSC / HSC.

data/education_faq/source/answers_father_levels.txt holds the project owner's
four father's-name answers (English + Bangla each), verbatim:
    PSC -> Q66, JSC -> Q67, SSC -> Q68, HSC -> Q69

The owner asked for the mother's-name answers (Q70-Q73) to be the same text with
"father" replaced by "mother" ("answer e fathers er jaygay mothers ta diye diba").
That is done here by word replacement only -- nothing else in the text changes --
and every derived answer is checked to contain no father word.

Called by scripts/parse_edu_answers.py; returns {id: text} for "en" and "bn".
"""
import re
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "data" / "education_faq" / "source" / "answers_father_levels.txt"

FATHER_ID = {"PSC": 66, "JSC": 67, "SSC": 68, "HSC": 69}
MOTHER_ID = {"PSC": 70, "JSC": 71, "SSC": 72, "HSC": 73}

# (old, new) -- applied in order
EN_SWAP = [("father's", "mother's"), ("Father's", "Mother's"), ("his correct name", "her correct name")]
BN_SWAP = [("বাবার", "মায়ের")]
FATHER_WORDS = re.compile(r"father|Father|\bhis\b|বাবা|পিতা")


def _blocks(text):
    parts = re.split(r"(?m)^\*\*English Question:", text)
    return ["**English Question:" + p for p in parts[1:]]


def parse():
    en, bn = {}, {}
    for block in _blocks(SRC.read_text(encoding="utf-8")):
        lines = block.strip().splitlines()
        level = re.search(r"\b(PSC|JSC|SSC|HSC)\b", lines[0]).group(1)
        body = "\n".join(lines[1:])
        en_part, rest = body.split("**বাংলা প্রশ্ন:", 1)
        rest_lines = rest.splitlines()[1:]                     # drop the rest of the Bangla question line
        bn_part = "\n".join(rest_lines)
        bn_part, source = bn_part.rsplit("**Source:**", 1)
        source = "**Source:**" + source.rstrip()
        en_text = f"{en_part.strip()}\n\n{source}"
        bn_text = f"{bn_part.strip()}\n\n{source}"
        fid, mid = FATHER_ID[level], MOTHER_ID[level]
        en[fid], bn[fid] = en_text, bn_text
        m_en, m_bn = en_text, bn_text
        for a, b in EN_SWAP:
            m_en = m_en.replace(a, b)
        for a, b in BN_SWAP:
            m_bn = m_bn.replace(a, b)
        assert not FATHER_WORDS.search(m_en), (level, FATHER_WORDS.findall(m_en))
        assert not FATHER_WORDS.search(m_bn), (level, FATHER_WORDS.findall(m_bn))
        en[mid], bn[mid] = m_en, m_bn
    assert sorted(en) == list(range(66, 74)), sorted(en)
    # Q38 "father's name on an academic certificate" (owner's text) -> Q39 the mother's version
    g_en, g_bn = _parse_general(SRC_GENERAL.read_text(encoding="utf-8"))
    en[38], bn[38] = g_en, g_bn
    en[39], bn[39] = _to_mother(g_en, EN_SWAP), _to_mother(g_bn, BN_SWAP)
    # own name per level (owner's text): SSC -> Q36, HSC -> Q37, JSC -> Q107, PSC -> Q108
    own = SRC.parent / "answers_own_name_levels.txt"
    for block in re.split(r"(?m)^### ", own.read_text(encoding="utf-8"))[1:]:
        level, body = block.split("\n", 1)
        e, b = body.split("\n---BN---\n", 1)
        qid = OWN_NAME_ID[level.strip()]
        en[qid], bn[qid] = e.strip(), b.strip()
    # date of birth per level (owner's text). Each part starts with its own bold question line:
    # that line becomes the answer heading (data/education_faq/answers_headings.json), the rest
    # is the answer. SSC -> Q51 and Q76 (same question twice in the bank), HSC -> Q52 and Q77.
    dob_text = "\n".join((SRC.parent / name).read_text(encoding="utf-8")
                         for name in ("answers_dob_levels.txt", "answers_dob_all_certificates.txt"))
    for block in re.split(r"(?m)^@@@ ", dob_text)[1:]:
        level, body = block.split("\n", 1)
        e, b = body.split("\n---BN---\n", 1)
        (e_head, e_body), (b_head, b_body) = _split_heading(e), _split_heading(b)
        for qid in DOB_ID[level.strip()]:
            en[qid], bn[qid] = e_body, b_body
            HEADINGS[qid] = {"en": e_head, "bn": b_head}
    return en, bn


OWN_NAME_ID = {"SSC": 36, "HSC": 37, "JSC": 107, "PSC": 108}
DOB_ID = {"SSC": [51, 76], "HSC": [52, 77], "PSC": [74], "JSC": [75], "ALL": [110]}   # ALL = every certificate
HEADINGS: dict = {}


def _split_heading(text):
    """"**<question>**\\n\\n<answer>" -> (question, answer)."""
    first, rest = text.strip().split("\n", 1)
    m = re.fullmatch(r"\*\*(.+)\*\*", first.strip())
    assert m, first
    return m.group(1).strip(), rest.strip()


OWN_NAME_ID = {"SSC": 36, "HSC": 37, "JSC": 107, "PSC": 108}


SRC_GENERAL = SRC.parent / "answers_father_general.txt"


def _parse_general(text):
    """"**<question>**  /  English Answer :  /  <text>  /  বাংলা উত্তর  /  <text>" -> (en, bn)."""
    en_part, bn_part = re.split(r"(?m)^\s*বাংলা উত্তর\s*:?\s*$", text, maxsplit=1)
    en_part = re.split(r"(?m)^\s*English Answer\s*:?\s*$", en_part, maxsplit=1)[1]
    norm = lambda s: re.sub(r"\n{3,}", "\n\n", s.strip())
    return norm(en_part), norm(bn_part)


def _to_mother(text, swaps):
    for a, b in swaps:
        text = text.replace(a, b)
    assert not FATHER_WORDS.search(text), FATHER_WORDS.findall(text)
    return text


if __name__ == "__main__":
    e, b = parse()
    for k in sorted(e):
        print(k, len(e[k]), len(b[k]))
