# -*- coding: utf-8 -*-
"""
Text normalization for ingestion (spec Section 16 -- Bengali is a
first-class language, not an afterthought translated away).
"""
import re
import unicodedata

BN_DIGIT_MAP = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
ZWJ = "\u200d"
ZWNJ = "\u200c"
BENGALI_RANGE = re.compile(r"[\u0980-\u09FF]")


def normalize_unicode(text: str) -> str:
    """NFC normalization -- collapses visually-identical but
    differently-encoded Bengali conjunct sequences to one canonical
    form, which matters for exact-match lookups and hashing."""
    if not text:
        return text
    return unicodedata.normalize("NFC", text)


def normalize_bn_digits(text: str) -> str:
    return text.translate(BN_DIGIT_MAP) if text else text


def strip_stray_joiners(text: str) -> str:
    """Remove ZWJ/ZWNJ that appear outside a real conjunct context --
    a common artifact of copy-pasting from PDFs. Conservative: only
    strips a joiner when it's adjacent to whitespace or punctuation,
    where it can't be forming a legitimate conjunct."""
    if not text:
        return text
    text = re.sub(rf"[{ZWJ}{ZWNJ}](?=\s|$)", "", text)
    text = re.sub(rf"(?<=\s)[{ZWJ}{ZWNJ}]", "", text)
    return text


def collapse_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip() if text else text


def banglish_ratio(text: str) -> float:
    """Fraction of alphabetic characters that are Latin script, in a
    string otherwise expected to be Bengali. High ratio flags content
    like 'BSP portal এ গিয়ে NID তথ্য দিয়ে registration করতে হবে' --
    heavy code-switching that hurts Bengali tokenization/BM25 matching
    and reads awkwardly to a citizen expecting pure Bengali.
    Flagging only -- NOT auto-translated, per spec Section 16
    ('do not translate everything to English as the only solution')."""
    if not text:
        return 0.0
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return 0.0
    latin = [c for c in letters if ord(c) < 128]
    return len(latin) / len(letters)


def normalize_document_text(text: str) -> str:
    if not text:
        return text
    text = normalize_unicode(text)
    text = strip_stray_joiners(text)
    text = collapse_whitespace(text)
    return text
