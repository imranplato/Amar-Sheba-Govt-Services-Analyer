# -*- coding: utf-8 -*-
""""Show me all Land Service questions" list for the Land Service question bank
(data/land_faq/questions.json, built by scripts/build_land_question_bank.py).

Only the list for now -- answers and an intent matcher come once the project owner has
supplied the answers.

Triggers:
  * the land service name on its own -- "Land Tax", "land service", "bhumi tax",
    "bhumi kor", "ভূমি কর", "ভূমি সেবা", "জমির খাজনা" ...;
  * or an "all questions" request that names land -- "land all questions",
    "ভূমি সেবার সব প্রশ্ন", "bhumi kor er sob prosno" ...
A real question ("how do I pay land tax online?") is not a list request.
Bangla and Banglish requests are answered in Bangla, English in English.
"""
from __future__ import annotations

import json
import re
from functools import lru_cache

from app.config import DATA_DIR
from app.retrieval.nid_faq import reply_language
from app.retrieval.nid_lexicon import normalize

DATA_PATH = DATA_DIR / "land_faq" / "questions.json"

_ALL_QUESTIONS_RE = re.compile(
    r"all\s+(?:[\w/]+\s+){0,3}questions?|question\s+list|list\s+of\s+(?:all\s+)?questions|faq"
    r"|সব\s*প্রশ্ন|সকল\s*প্রশ্ন|সমস্ত\s*প্রশ্ন|প্রশ্নের\s*তালিকা|প্রশ্নগুলো|প্রশ্ন\s*সমূহ|প্রশ্নসমূহ"
    r"|(shob|sob|sokol|somosto|all)\s+(prosno|proshno|prashno|prosnogulo|proshnogulo|question)\w*"
    r"|(prosno|proshno|prashno)\s*(gulo|gula|er\s*list|talika)"
)
# land / জমি / ভূমি / khajna / namjari / mutation / khatian (any land-service word)
_LAND_MENTION_RE = re.compile(
    r"(?<![a-z])(lands?|jomi|jomir|zomi|bhumi|vumi|bhoomi|bhumir|vumir|khajna|khazna|khajona|namjari|namjaari|mutation|khatian|khotian|porcha|ldtax|dlrms|eporcha)(?![a-z])"
    r"|জমি|ভূমি|ভুমি|খাজনা|নামজারি|খতিয়ান|পর্চা"
)
# the service name on its own (optionally followed by "questions" / "list" / "প্রশ্ন")
_LAND = r"(lands?|bhumi|vumi|bhoomi|bhumir|vumir|ভূমি|ভুমি|ভূমির|ভুমির)"
_SERVICE_NAME = (
    r"(" + _LAND + r"\s*(development\s*)?(tax|taxes|kor|kar|seba|sheba|sheva|seva|service|services|unnoyon\s*kor|উন্নয়ন\s*কর|কর|সেবা)"
    r"|ভূমিসেবা|ভুমিসেবা|ভূমিকর|bhumiseba|bhumikor|land|ভূমি|জমির\s*খাজনা|jomir\s*khajna|khajna|খাজনা)"
)
_BARE_RE = re.compile(r"^\s*" + _SERVICE_NAME + r"\s*(er\s*|এর\s*)?(questions?|question\s*list|list|faq|prosno|প্রশ্ন|প্রশ্নসমূহ)?\s*(,\s*)*$")
_BANGLISH_RE = re.compile(r"(?<![a-z])(bhumi|vumi|bhoomi|bhumir|vumir|kor|kar|seba|sheba|khajna|jomi|jomir|er|sob|shob|sokol|prosno|proshno|gulo|gula|dekhao)(?![a-z])")


@lru_cache(maxsize=1)
def _doc() -> dict:
    return json.loads(DATA_PATH.read_text(encoding="utf-8"))


def is_all_questions_query(query: str) -> bool:
    q = normalize(query)
    if _BARE_RE.match(q):
        return True
    return bool(_ALL_QUESTIONS_RE.search(q) and _LAND_MENTION_RE.search(q))


def format_all_questions(lang: str) -> str:
    doc = _doc()
    bn = lang == "bn"
    blocks = []
    for cat in doc["categories"]:
        lines = [f"**{cat['title_bn'] if bn else cat['title_en']}**"]
        lines += [f"{q['id']}. {q['bn'] if bn else q['en']}" for q in cat["questions"]]
        blocks.append("\n".join(lines))
    return f"**{doc['header_bn'] if bn else doc['header_en']}**\n\n" + "\n\n".join(blocks)


def _language(query: str, query_language: str | None) -> str:
    if re.search(r"[ঀ-৿]", query):
        return "bn"
    if _BANGLISH_RE.search(query.lower()):
        return "bn"
    return reply_language(query, query_language)


def respond_all_questions(query: str, query_language: str | None = None,
                          answer_language: str | None = None) -> dict | None:
    if not is_all_questions_query(query):
        return None
    lang = answer_language or _language(query, query_language)
    return {"answer": format_all_questions(lang), "language": lang}


# ------------------------------------------------------------------------------------
# intent matcher for the 50 Land Services FAQs
# ------------------------------------------------------------------------------------
from app.retrieval import land_lexicon  # noqa: E402
from app.retrieval.dl_typos import correct_typos  # noqa: E402
from app.retrieval.nid_faq import FaqMatcher, NidMatch, is_banglish  # noqa: E402

FAQ_PATH = DATA_DIR / "land_faq" / "land_faq_50.json"
LAND_SERVICES = {"land_development_tax", "land_mutation_records"}
_HEADER = {"en": "Please specify which Land Service topic you'd like to know about, and ask again:",
           "bn": "ভূমিসেবার কোন বিষয়ে জানতে চান, তা নির্দিষ্ট করে আবার জিজ্ঞাসা করুন:"}


class LandFaqMatcher(FaqMatcher):
    extract = staticmethod(land_lexicon.extract_concepts)
    concept_kind = land_lexicon.CONCEPT_KIND
    anchors = land_lexicon.LAND_ANCHORS
    services = LAND_SERVICES
    domain = "Land Services"
    extra_stopwords = land_lexicon.EXTRA_STOPWORDS
    texts = {
        "menu_header": _HEADER, "menu_header_categories": _HEADER,
        "partial_note": {
            "bn": "আপনার প্রশ্নের অন্য অংশটির জন্য ভূমিসেবা প্রশ্নোত্তরে নির্ভরযোগ্য উত্তর খুঁজে পাইনি। অংশটি আলাদা করে আরও নির্দিষ্টভাবে জিজ্ঞাসা করুন।",
            "en": "I couldn't find a reliable answer in the Land Services FAQ for the other part of your question. Please ask that part separately, with a bit more detail."},
    }

    def __init__(self, data_path=FAQ_PATH):
        super().__init__(data_path)

    def preprocess(self, text_norm: str) -> str:
        return correct_typos(text_norm, banglish=is_banglish(text_norm), domain="land")

    def concepts_of(self, query: str, query_language: str | None = None) -> dict:
        return self.extract(self.preprocess(normalize(query)), banglish=is_banglish(query, query_language))

    def anchor_strength(self, concepts: dict, query_norm: str = "") -> str | None:
        # the land word is checked on the text too: compounds such as "land development tax"
        # or "land registration" consume it during concept extraction
        if set(concepts) & land_lexicon.LAND_ANCHORS or _LAND_MENTION_RE.search(query_norm):
            return "strong"
        return None

    def strength_of(self, query: str, query_language: str | None = None) -> str | None:
        return self.anchor_strength(self.concepts_of(query, query_language), normalize(query))

    def is_anchored(self, concepts: dict, services: list[str]) -> bool:
        return True   # decided per query in _match (needs the text, see anchor_strength)

    def _match(self, query: str, services: list[str], query_language: str | None) -> NidMatch:
        concepts = self.concepts_of(query, query_language)
        if self.anchor_strength(concepts, normalize(query)) is None:
            return NidMatch(None, concepts=concepts, reason="not a land services question")
        res = super()._match(query, services, query_language)
        found = set(res.concepts)
        words = re.findall(r"[a-z]+|[ঀ-৿]+", normalize(query))
        if res.kind == "answer" and res.reason.startswith("near-duplicate") and len(words) <= 2:
            ids = [c[0] for c in res.candidates][:3]
            return NidMatch("clarify", ids, 0.35, res.concepts, "bare topic word: which question?", candidates=res.candidates)
        if res.kind == "clarify" and len(words) <= 2:
            res = NidMatch("clarify", res.faq_ids, res.confidence, res.concepts, "bare topic word: which question?",
                           candidates=res.candidates)
        # a forbidden concept rules a question out, also for a near-copy phrasing
        if res.kind in ("answer", "clarify"):
            ok_ids = [i for i in res.faq_ids if not (self._specs[i][2] & found)]
            if res.kind == "answer" and ok_ids != res.faq_ids:
                return NidMatch(None, concepts=res.concepts, reason="forbidden concept present", candidates=res.candidates)
            if res.kind == "clarify" and ok_ids != res.faq_ids:
                return (NidMatch("clarify", ok_ids, res.confidence, res.concepts, res.reason, candidates=res.candidates) if ok_ids
                        else NidMatch(None, concepts=res.concepts, reason="forbidden concept present", candidates=res.candidates))
        return res


_MATCHER: LandFaqMatcher | None = None


def get_matcher() -> LandFaqMatcher:
    global _MATCHER
    if _MATCHER is None:
        _MATCHER = LandFaqMatcher()
    return _MATCHER


def mentions_land(query: str, query_language: str | None = None) -> bool:
    return get_matcher().strength_of(query, query_language) == "strong"


# Romanized-Bangla words: a query using them is answered in Bangla.
_REPLY_BANGLISH = set("""
ki koto kivabe kibhabe kothay kobe keno kon kono koyta ache nai nei hobe hoy lagbe lage dite dibo debo nibo pabo parbo jabe jay
korbo korte kore korle kora thakle amar ami apni apnar theke er te ta ti gulo gula diye niye sathe jonno din dine
jomi jomir kagoj kagojpotro tottho taka khoroch vul bhul thik batil obostha
hariye geche gechi mara gele baba bhai bon bhag dekhbo kine kinechi kenar age bikri ghush ovijog
shimana kintu pai paini dilam chaile chay dewa jachai asol naki tahole jodi chai bolun bolo
""".split())


def reply_language_for(query: str, query_language: str | None = None) -> str:
    """Bangla script -> bn; Banglish (romanized Bangla) -> bn; English -> en."""
    if re.search(r"[ঀ-৿]", query):
        return "bn"
    if any(t in _REPLY_BANGLISH for t in re.findall(r"[a-z]+", query.lower())):
        return "bn"
    return reply_language(query, query_language)


def respond(query: str, query_services: list[str] | None = None, query_language: str | None = None,
            answer_language: str | None = None) -> dict | None:
    """Same contract as nid_faq.respond / passport_faq.respond. None when the query is
    not a land services question (or nothing in the FAQ fits) -- the knowledge base
    then answers."""
    m = get_matcher()
    res = m.match(query, query_services, query_language)
    if res.kind in (None, "all_questions"):
        return None
    lang = answer_language or reply_language_for(query, query_language)
    return {"kind": res.kind, "answer": m.render(res, lang), "language": lang, "faq_ids": res.faq_ids,
            "confidence": res.confidence, "reason": res.reason, "concepts": sorted(res.concepts),
            "candidates": res.candidates}
