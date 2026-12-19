# -*- coding: utf-8 -*-
"""Intent matcher for the 100 driving-license FAQ questions
(data/driving_license_faq/dl_faq_100.json, built by
scripts/build_dl_faq_dataset.py).

It is the NID matcher's engine (app/retrieval/nid_faq.FaqMatcher -- read
that module for the scoring/decision rules) with the driving-license concept
lexicon (app/retrieval/dl_lexicon.py), anchors and texts:

  answer / multi / partial   one clean intent (or one per clause)
  clarify                    several FAQs fit about equally, or none fully
  menu / all_questions       driving license named but no topic, or the user
                             asked for the whole question list

Also keeps the stand-alone "show me all driving license questions" helper
used before the matcher existed.
"""
from __future__ import annotations

import re
from functools import lru_cache

from app.config import DATA_DIR
from app.retrieval import dl_lexicon
from app.retrieval.dl_typos import correct_typos
from app.retrieval.nid_faq import FaqMatcher, is_banglish, reply_language
from app.retrieval.nid_lexicon import normalize

DATA_PATH = DATA_DIR / "driving_license_faq" / "questions_100.json"
FAQ_PATH = DATA_DIR / "driving_license_faq" / "dl_faq_100.json"

# Services whose presence means a bare "license" is NOT a driving license.
# (GD is filed for a lost license, and NID questions are routinely asked in a
# driving-license context, so neither blocks it.)
_NON_BLOCKING_SERVICES = {"driving_license", "online_gd", "nid_registration", "nid_correction"}


class DlFaqMatcher(FaqMatcher):
    extract = staticmethod(dl_lexicon.extract_concepts)
    concept_kind = dl_lexicon.CONCEPT_KIND
    anchors = dl_lexicon.DL_ANCHORS
    services = {"driving_license"}
    domain = "driving license"
    extra_stopwords = dl_lexicon.EXTRA_STOPWORDS
    texts = {
        "menu_header": {
            "bn": "ড্রাইভিং লাইসেন্স সম্পর্কে আপনি ঠিক কোন বিষয়ে জানতে চান, তা নির্দিষ্ট করে আবার জিজ্ঞাসা করুন:",
            "en": "Please specify which driving license topic you'd like to know about, and ask again:"},
        "menu_header_categories": {
            "bn": "ড্রাইভিং লাইসেন্স সম্পর্কে আপনি ঠিক কোন বিষয়ে জানতে চান, তা নির্দিষ্ট করে আবার জিজ্ঞাসা করুন:",
            "en": "Please specify which driving license topic you'd like to know about, and ask again:"},
        "partial_note": {
            "bn": "আপনার প্রশ্নের অন্য অংশটির জন্য ড্রাইভিং লাইসেন্স প্রশ্নোত্তরে নির্ভরযোগ্য উত্তর খুঁজে পাইনি। অংশটি আলাদা করে আরও নির্দিষ্টভাবে জিজ্ঞাসা করুন।",
            "en": "I couldn't find a reliable answer in the driving license FAQ for the other part of your question. Please ask that part separately, with a bit more detail."},
    }

    def __init__(self, data_path=FAQ_PATH):
        super().__init__(data_path)

    def preprocess(self, text_norm: str) -> str:
        return correct_typos(text_norm, banglish=is_banglish(text_norm))

    def is_anchored(self, concepts: dict, services: list[str]) -> bool:
        if set(concepts) & dl_lexicon.DL_ANCHORS:
            return True
        # analyze_query() files any "...certificate" question under education
        # certificates; a medical/birth certificate in a license question isn't.
        if set(concepts) & {"MEDICAL", "BIRTH_CERT"}:
            services = [s for s in services if s != "education_certificate_correction"]
        # A bare "license"/"লাইসেন্স" means driving license unless the query is
        # about some other service.
        return (bool(set(concepts) & dl_lexicon.WEAK_ANCHORS) and not set(concepts) & dl_lexicon.NOT_DL
                and all(s in _NON_BLOCKING_SERVICES for s in services))


_MATCHER: DlFaqMatcher | None = None


def get_matcher() -> DlFaqMatcher:
    global _MATCHER
    if _MATCHER is None:
        _MATCHER = DlFaqMatcher()
    return _MATCHER


def mentions_driving_license(query: str, query_services: list[str] | None = None) -> bool:
    """True when the query names driving licenses (BRTA, learner, "license"
    without another service...). Used to keep the NID matcher away from
    driving-license questions that merely mention an NID ("can I apply for a
    driving license without an NID?")."""
    m = get_matcher()
    qn = normalize(query)
    qn = correct_typos(qn, banglish=is_banglish(qn))
    concepts = dl_lexicon.extract_concepts(qn, banglish=False)
    return m.is_anchored(concepts, list(query_services or []))


# Romanized-Bangla words that never occur in English: one is enough to know a
# Latin-script driving-license question is Banglish ("driving license haraye
# feli" -> Bangla answer), even when the general detector sees too few of its
# own marker words.
_BANGLISH_WORDS = set("""
haray harai hariye haraye harie harano haraise haraisi feli fela fele felechi felsi felse fellam felbo
korbo korte korle korechi korsi kivabe kibhabe kemne lagbe lage lagche dorkar parbo parben jabe jay hobe hoy
nobayon nobayan meyad mead sesh ses porikkha porikha poriksha likhito vul bhul thik songshodhon poriborton
kagoj kagojpotro taka koto ki keno kothay kobe ekhon ekhono amar ami apnar jonno theke diye niye sathe
abedon obostha joma ferot pai paini asheni chalano chalate gari nosto chire churi
""".split())


def _has_banglish_words(query: str) -> bool:
    if re.search(r"[ঀ-৿]", query):
        return False
    return any(t in _BANGLISH_WORDS for t in re.findall(r"[a-z]+", query.lower()))


def respond(query: str, query_services: list[str] | None = None, query_language: str | None = None,
            answer_language: str | None = None) -> dict | None:
    """Pipeline-facing helper (same contract as nid_faq.respond): None when
    the query isn't a driving-license FAQ question at all; otherwise a dict
    with kind/answer/language/faq_ids/confidence/reason."""
    m = get_matcher()
    res = m.match(query, query_services, query_language)
    if res.kind is None:
        return None
    lang = answer_language or reply_language(query, query_language)
    if lang == "en" and _has_banglish_words(query):
        lang = "bn"
    return {"kind": res.kind, "answer": m.render(res, lang), "language": lang, "faq_ids": res.faq_ids,
            "confidence": res.confidence, "reason": res.reason, "concepts": sorted(res.concepts),
            "candidates": res.candidates}


# ------------------------------------------------------------------------------------
# "show me all driving license questions"
# ------------------------------------------------------------------------------------
_ALL_QUESTIONS_RE = re.compile(
    r"all\s+(?:[\w/]+\s+){0,3}questions?|question\s+list|list\s+of\s+(?:all\s+)?questions|faq"
    r"|সব\s*প্রশ্ন|সকল\s*প্রশ্ন|প্রশ্নের\s*তালিকা|প্রশ্নগুলো"
    r"|(shob|sob|sokol|all)\s+(prosno|proshno|prashno|prosnogulo|question)"
)
_DL_MENTION_RE = re.compile(
    r"driving\s*licen[cs]e|driving\s*lisen[cs]e|drivin\s*licen[cs]e|ড্রাইভিং\s*লাইসেন্স|ড্রাইভিং|লাইসেন্স"
    r"|(?<![a-z])(brta|dl)(?![a-z])|বিআরটিএ"
)


@lru_cache(maxsize=1)
def _categories() -> list[dict]:
    import json
    return json.loads(DATA_PATH.read_text(encoding="utf-8"))["categories"]


def is_all_questions_query(query: str) -> bool:
    q = normalize(query)
    return bool(_ALL_QUESTIONS_RE.search(q) and _DL_MENTION_RE.search(q))


def format_all_questions(lang: str) -> str:
    bn = lang == "bn"
    header = ("ড্রাইভিং লাইসেন্স সম্পর্কে আপনি ঠিক কোন বিষয়ে জানতে চান, তা নির্দিষ্ট করে আবার জিজ্ঞাসা করুন:" if bn else
              "Please specify which driving license topic you'd like to know about, and ask again:")
    blocks = []
    for cat in _categories():
        lines = [f"**{cat['title_bn'] if bn else cat['title_en']}**"]
        lines += [f"{q['id']}. {q['bn'] if bn else q['en']}" for q in cat["questions"]]
        blocks.append("\n".join(lines))
    return f"**{header}**\n\n" + "\n\n".join(blocks)


def respond_all_questions(query: str, query_language: str | None = None,
                          answer_language: str | None = None) -> dict | None:
    if not is_all_questions_query(query):
        return None
    lang = answer_language or reply_language(query, query_language)
    return {"answer": format_all_questions(lang), "language": lang}
