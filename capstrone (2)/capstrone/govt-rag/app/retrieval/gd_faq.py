# -*- coding: utf-8 -*-
"""Intent matcher for the 120 Online GD FAQ questions
(data/online_gd_faq/gd_faq_120.json, built by scripts/build_gd_faq_dataset.py),
plus the "show me all Online GD questions" list.

Same engine as the NID and driving-license matchers (app/retrieval/nid_faq.
FaqMatcher) with the Online GD concept lexicon (app/retrieval/gd_lexicon.py).

Routing (app/pipeline.py): a query that names GD / জিডি / general diary goes
to this matcher FIRST (so "lost driving license, how do I file a GD" is the
GD question, not the driving-license one). Otherwise the driving-license and
NID matchers go first and this one takes loss / theft / missing-person /
threat / 999 questions nobody else claimed.

Emergency guard: if the query describes immediate danger (attack, violence,
fire, accident, threat to life...) but the matched FAQ is a routine one, the
reply starts with the 999 guidance instead of only showing a procedure.
"""
from __future__ import annotations

import json
import re
from functools import lru_cache

from app.config import DATA_DIR
from app.retrieval import gd_lexicon
from app.retrieval.dl_typos import correct_typos
from app.retrieval.nid_faq import FaqMatcher, is_banglish, reply_language
from app.retrieval.nid_lexicon import normalize

DATA_PATH = DATA_DIR / "online_gd_faq" / "questions_120.json"
FAQ_PATH = DATA_DIR / "online_gd_faq" / "gd_faq_120.json"

# Services that do not stop a bare loss/theft/police question from being an
# Online GD question (a lost passport / NID / licence is reported by GD).
_NON_BLOCKING_SERVICES = {"online_gd", "epassport", "nid_registration", "nid_correction", "driving_license",
                          "education_certificate_correction"}

EMERGENCY_NOTE = {
    "bn": "**জরুরি পরিস্থিতি হলে Online GD-এর জন্য অপেক্ষা করবেন না — এখনই ৯৯৯ নম্বরে কল করুন অথবা নিকটস্থ থানায় যোগাযোগ করুন।**",
    "en": "**If this is an emergency, do not wait for an Online GD — call 999 now or contact the nearest police station.**",
}


class GdFaqMatcher(FaqMatcher):
    extract = staticmethod(gd_lexicon.extract_concepts)
    concept_kind = gd_lexicon.CONCEPT_KIND
    anchors = gd_lexicon.GD_ANCHORS
    services = {"online_gd"}
    domain = "Online GD"
    extra_stopwords = gd_lexicon.EXTRA_STOPWORDS
    texts = {
        "menu_header": {
            "bn": "অনলাইন জিডি সম্পর্কে আপনি ঠিক কোন বিষয়ে জানতে চান, তা নির্দিষ্ট করে আবার জিজ্ঞাসা করুন:",
            "en": "Please specify which Online GD topic you'd like to know about, and ask again:"},
        "menu_header_categories": {
            "bn": "অনলাইন জিডি সম্পর্কে আপনি ঠিক কোন বিষয়ে জানতে চান, তা নির্দিষ্ট করে আবার জিজ্ঞাসা করুন:",
            "en": "Please specify which Online GD topic you'd like to know about, and ask again:"},
        "partial_note": {
            "bn": "আপনার প্রশ্নের অন্য অংশটির জন্য অনলাইন জিডি প্রশ্নোত্তরে নির্ভরযোগ্য উত্তর খুঁজে পাইনি। অংশটি আলাদা করে আরও নির্দিষ্টভাবে জিজ্ঞাসা করুন।",
            "en": "I couldn't find a reliable answer in the Online GD FAQ for the other part of your question. Please ask that part separately, with a bit more detail."},
    }

    def __init__(self, data_path=FAQ_PATH):
        super().__init__(data_path)

    def preprocess(self, text_norm: str) -> str:
        return correct_typos(text_norm, banglish=is_banglish(text_norm), domain="gd")

    def is_anchored(self, concepts: dict, services: list[str]) -> bool:
        if set(concepts) & gd_lexicon.GD_ANCHORS:
            return True
        return bool(set(concepts) & gd_lexicon.WEAK_ANCHORS) and all(s in _NON_BLOCKING_SERVICES for s in services)


_MATCHER: GdFaqMatcher | None = None


def get_matcher() -> GdFaqMatcher:
    global _MATCHER
    if _MATCHER is None:
        _MATCHER = GdFaqMatcher()
    return _MATCHER


def mentions_gd(query: str) -> bool:
    """The query itself names GD / জিডি / general diary (or 999)."""
    return bool(set(gd_lexicon.extract_concepts(normalize(query))) & gd_lexicon.GD_ANCHORS)


def respond(query: str, query_services: list[str] | None = None, query_language: str | None = None,
            answer_language: str | None = None) -> dict | None:
    """Same contract as nid_faq.respond / dl_faq.respond."""
    m = get_matcher()
    res = m.match(query, query_services, query_language)
    concepts = set(res.concepts) or set(m.extract(m.preprocess(normalize(query))))
    emergency = bool(concepts & {"DANGER", "IMMEDIATE"})
    if emergency and res.kind in (None, "menu", "clarify"):
        # Someone describing immediate danger must never be left with "which
        # service?" or a topic menu: answer with "how to reach the police in an
        # emergency" (Q112), which the note below puts under the 999 guidance.
        from app.retrieval.nid_faq import NidMatch
        res = NidMatch("answer", [112], 0.6, res.concepts, "emergency described without a matching FAQ")
    if res.kind is None:
        return None
    lang = answer_language or reply_language(query, query_language)
    answer = m.render(res, lang)
    if emergency and res.kind in ("answer", "multi", "partial", "clarify", "menu") \
            and not (res.kind == "answer" and res.faq_ids[0] in gd_lexicon.EMERGENCY_FAQS):
        answer = f"{EMERGENCY_NOTE['bn' if lang == 'bn' else 'en']}\n\n{answer}"
    return {"kind": res.kind, "answer": answer, "language": lang, "faq_ids": res.faq_ids,
            "confidence": res.confidence, "reason": res.reason, "concepts": sorted(res.concepts),
            "candidates": res.candidates, "emergency": emergency}


# ------------------------------------------------------------------------------------
# "show me all Online GD questions"
# ------------------------------------------------------------------------------------

_ALL_QUESTIONS_RE = re.compile(
    r"all\s+(?:[\w/]+\s+){0,3}questions?|question\s+list|list\s+of\s+(?:all\s+)?questions|faq"
    r"|সব\s*প্রশ্ন|সকল\s*প্রশ্ন|প্রশ্নের\s*তালিকা|প্রশ্নগুলো"
    r"|(shob|sob|sokol|all)\s+(prosno|proshno|prashno|prosnogulo|question)"
)
# "online gd", "onlinge gd", "gd", "g d", "general diary", "জিডি", "সাধারণ ডায়েরি"
_GD_MENTION_RE = re.compile(
    r"(?<![a-z])g\s?d(?![a-z])|general\s+diar(y|ies)|জিডি|জি\s*ডি|সাধারণ\s*ডায়েরি|সাধারণ\s*ডায়েরি|সাধারন\s*ডায়েরি"
)


@lru_cache(maxsize=1)
def _categories() -> list[dict]:
    return json.loads(DATA_PATH.read_text(encoding="utf-8"))["categories"]


def is_all_questions_query(query: str) -> bool:
    q = normalize(query)
    return bool(_ALL_QUESTIONS_RE.search(q) and _GD_MENTION_RE.search(q))


def format_all_questions(lang: str) -> str:
    bn = lang == "bn"
    header = ("অনলাইন জিডি সম্পর্কে আপনি ঠিক কোন বিষয়ে জানতে চান, তা নির্দিষ্ট করে আবার জিজ্ঞাসা করুন:" if bn else
              "Please specify which Online GD topic you'd like to know about, and ask again:")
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
