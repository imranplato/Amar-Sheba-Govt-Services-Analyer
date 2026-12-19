# -*- coding: utf-8 -*-
"""Income Tax FAQ (tax year 2025-2026): the "show me all Income Tax questions" list
(data/income_tax_faq/questions.json) and the intent matcher for the 100 questions
(data/income_tax_faq/tax_faq_100.json, built by scripts/build_tax_faq_dataset.py,
answers = the owner's, verbatim).

Same engine as the NID, driving-license, Online GD and Education matchers
(app/retrieval/nid_faq.FaqMatcher) with the Income Tax concept lexicon
(app/retrieval/tax_lexicon.py). On top of the engine:

  * money amounts are rewritten to tokens before matching (rewrite_amounts), so
    "50 lakh", "৫০ লক্ষ টাকা" and "50,00,000" are the same thing;
  * the worked examples are only answered for THEIR numbers -- Q24/Q25 (50 lakh,
    male / female or 65+; asked without the category -> "which one?"), Q54
    (17 lakh income + 4.3 lakh investment), Q59 (8 months Dhaka North, 4 months
    Savar; other places or months -> the general location rule, Q58);
  * "how much tax will I pay" with any other income, or a rebate question with
    amounts that are not the guide's example, gets a "need_info" reply: what
    details the exact figure depends on, plus the stored rates (Q19) or rebate
    rule (Q49) -- never an invented figure.

Routing (app/pipeline.py): a query that names income tax itself (tax, আয়কর, return,
rebate, surcharge, TIN, e-Return ...) is matched FIRST -- before the Education
FAQ, which would otherwise take "savings CERTIFICATE" / "TIN CERTIFICATE" /
"English-medium SCHOOL" questions. Tax topics without a tax word (house rent
income, gold at market value, Dhaka North / Savar ...) are matched LAST, after
the other FAQs, and only answered when the match is complete. Land development
tax / khajna is never an Income Tax question.
"""
from __future__ import annotations

import json
import re
from functools import lru_cache

from app.config import DATA_DIR
from app.retrieval import tax_lexicon
from app.retrieval.dl_typos import correct_typos
from app.retrieval.nid_faq import FaqMatcher, NidMatch, is_banglish, reply_language
from app.retrieval.nid_lexicon import normalize

DATA_PATH = DATA_DIR / "income_tax_faq" / "questions.json"
FAQ_PATH = DATA_DIR / "income_tax_faq" / "tax_faq_100.json"
TAX_SERVICES = {"ereturn", "vehicle_ownership_tax"}

_ALL_QUESTIONS_RE = re.compile(
    r"all\s+(?:[\w/]+\s+){0,3}questions?|question\s+list|list\s+of\s+(?:all\s+)?questions|faq"
    r"|সব\s*প্রশ্ন|সকল\s*প্রশ্ন|প্রশ্নের\s*তালিকা|প্রশ্নগুলো"
    r"|(shob|sob|sokol|all)\s+(prosno|proshno|prashno|prosnogulo|question)"
)
# "income tax", "tax", "e-return", "আয়কর", "ট্যাক্স", "ই-রিটার্ন", "ayokor"
_TAX_MENTION_RE = re.compile(
    r"(?<![a-z])(income\s*tax|incometax|tax|taxes|e\s*return|ereturn|ayokor|aykor|ay\s*kor)(?![a-z])"
    r"|আয়কর|আয়কর|ট্যাক্স|ই\s*রিটার্ন|আয়কর\s*রিটার্ন"
)

_HEADER = {
    "en": "Please specify which Income Tax topic you'd like to know about, and ask again:",
    "bn": "আয়কর সম্পর্কে আপনি ঠিক কোন বিষয়ে জানতে চান, তা নির্দিষ্ট করে আবার জিজ্ঞাসা করুন:",
}


@lru_cache(maxsize=1)
def _doc() -> dict:
    return json.loads(DATA_PATH.read_text(encoding="utf-8"))


def is_all_questions_query(query: str) -> bool:
    q = normalize(query)
    return bool(_ALL_QUESTIONS_RE.search(q) and _TAX_MENTION_RE.search(q))


def format_all_questions(lang: str) -> str:
    bn = lang == "bn"
    blocks = []
    for cat in _doc()["categories"]:
        lines = [f"**{(cat['title_bn'] if bn else None) or cat['title_en']}**"]
        lines += [f"Q{q['id']:03d}. {(q['bn'] if bn else None) or q['en']}" for q in cat["questions"]]
        blocks.append("\n".join(lines))
    return f"**{_HEADER['bn' if bn else 'en']}**\n\n" + "\n\n".join(blocks)


def respond_all_questions(query: str, query_language: str | None = None,
                          answer_language: str | None = None) -> dict | None:
    if not is_all_questions_query(query):
        return None
    lang = answer_language or reply_language(query, query_language)
    return {"answer": format_all_questions(lang), "language": lang}


# ------------------------------------------------------------------------------------
# money amounts -> tokens
# ------------------------------------------------------------------------------------
_BN_DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
_UNIT_RE = re.compile(r"(?<![\d.,])(\d+(?:\.\d+)?)\s*(lakhs?|lacs?|lokkho|lokho|lakh|লক্ষ|লাখ|crores?|koti|কোটি)(?![a-z])", re.IGNORECASE)
_NUM_RE = re.compile(r"(?<![\d.,])(\d{1,2}(?:,\d{2})+,\d{3}|\d{1,3}(?:,\d{3})+|[1-9]\d{5,})(?!\d)(?!,\d)(?!\s*(?:cc|sq|square|বর্গ|সিসি))",
                     re.IGNORECASE)
_TAKA_RE = re.compile(r"(?<![\d.,])(\d+)\s*(?=(?:taka|tk|টাকা|৳))", re.IGNORECASE)
_TOKENS = {5_000_000: "xamtfiftylakh", 1_700_000: "xamtseventeenlakh", 430_000: "xamtfourthreelakh"}


def _token(value: float) -> str:
    return f" {_TOKENS.get(round(value), 'xamtother')} "


def rewrite_amounts(text: str) -> str:
    """'income 17 lakh, investment ৪.৩ লক্ষ' -> 'income xamtseventeenlakh , investment xamtfourthreelakh'."""
    t = text.translate(_BN_DIGITS)

    def unit(m):
        mult = 10_000_000 if m.group(2).lower() in ("crore", "crores", "koti", "কোটি") else 100_000
        return _token(float(m.group(1)) * mult)

    t = _UNIT_RE.sub(unit, t)
    t = _NUM_RE.sub(lambda m: _token(float(m.group(1).replace(",", ""))), t)
    t = _TAKA_RE.sub(lambda m: _token(float(m.group(1))), t)
    return t


_MONTHS_RE = re.compile(r"(?<![a-z0-9])(\d+)\s*(?:months?|mash|mas|maas|মাস)")
_DNCC_RE = re.compile(r"dhaka\s*(north|uttar|uttor)|dncc|ঢাকা\s*উত্তর|ঢাকা\s*নর্থ|north\s*city")
_SAVAR_RE = re.compile(r"savar|shavar|sabhar|সাভার")


def _q59_example_matches(qn: str) -> bool:
    """Q59's answer is for 8 months in Dhaka North and 4 in Savar. With other months
    (or Savar the longer stay) the general rule (Q58) applies instead."""
    months = [(m.start(), int(m.group(1))) for m in _MONTHS_RE.finditer(qn)]
    if not months:
        return True
    places = [(m.start(), "dncc") for m in _DNCC_RE.finditer(qn)] + [(m.start(), "savar") for m in _SAVAR_RE.finditer(qn)]
    if not places:
        return False
    # pair places and month counts in the order they appear ("8 months in Dhaka North and 4 in
    # Savar" and "Dhaka North e 8 mash, Savar e 4 mash" both pair 1st-1st, 2nd-2nd)
    order, seen = [], set()
    for _pos, name in sorted(places):
        if name not in seen:
            seen.add(name)
            order.append(name)
    stay = {}
    if len(order) == len(months):
        for name, (_pos, n) in zip(order, months):
            stay[name] = stay.get(name, 0) + n
    else:
        for pos, n in months:
            place = min(places, key=lambda p: abs(p[0] - pos))[1]
            stay[place] = stay.get(place, 0) + n
    if "dncc" in stay and "savar" in stay:
        return stay["dncc"] > stay["savar"]
    return "savar" not in stay


# ------------------------------------------------------------------------------------
# intent matcher
# ------------------------------------------------------------------------------------
EXAMPLE_50_LAKH = (24, 25)          # male / female-or-65+
RATES_FAQ, REBATE_RULE_FAQ, LOCATION_RULE_FAQ, LOCATION_EXAMPLE_FAQ = 19, 49, 58, 59
_AMOUNTS = {"AMOUNT", "AMT_50L", "AMT_17L", "AMT_4_3L"}

_NEED_INFO = {
    "tax": {
        "en": "I can't give you an exact tax figure from the FAQ, because it depends on details you haven't given:\n"
              "- your taxpayer category (male; female or aged 65+; person with a disability or third-gender; war-wounded freedom fighter)\n"
              "- your eligible investments (for the tax rebate)\n"
              "- the area where you live (for the minimum tax)\n\n"
              "Please ask again with these details. Meanwhile, these are the income tax rates:",
        "bn": "এফএকিউ থেকে আপনার সঠিক করের পরিমাণ বলা সম্ভব নয়, কারণ এটি এমন কিছু তথ্যের উপর নির্ভর করে যা আপনি দেননি:\n"
              "- আপনার করদাতার শ্রেণি (পুরুষ; মহিলা বা ৬৫ বছর বা তদূর্ধ্ব; প্রতিবন্ধী বা তৃতীয় লিঙ্গ; যুদ্ধাহত মুক্তিযোদ্ধা)\n"
              "- আপনার রেয়াতযোগ্য বিনিয়োগ (কর রেয়াতের জন্য)\n"
              "- আপনি যে এলাকায় থাকেন (ন্যূনতম করের জন্য)\n\n"
              "এই তথ্যগুলোসহ আবার জিজ্ঞাসা করুন। আপাতত আয়করের হারগুলো নিচে দেওয়া হলো:",
    },
    "rebate": {
        "en": "To work out your rebate, both your total income and your eligible investment amount are needed. "
              "Please ask again with both. This is how the rebate is calculated:",
        "bn": "আপনার কর রেয়াত হিসাব করতে মোট আয় এবং অনুমোদনযোগ্য বিনিয়োগের পরিমাণ — দুটিই প্রয়োজন। "
              "দুটি তথ্যসহ আবার জিজ্ঞাসা করুন। রেয়াত যেভাবে হিসাব করা হয়:",
    },
}


class TaxFaqMatcher(FaqMatcher):
    extract = staticmethod(tax_lexicon.extract_concepts)
    concept_kind = tax_lexicon.CONCEPT_KIND
    anchors = tax_lexicon.TAX_ANCHORS
    services = TAX_SERVICES
    domain = "Income Tax"
    extra_stopwords = tax_lexicon.EXTRA_STOPWORDS | frozenset({"taka", "tk", "টাকা"})
    texts = {
        "menu_header": {"bn": _HEADER["bn"], "en": _HEADER["en"]},
        "menu_header_categories": {"bn": _HEADER["bn"], "en": _HEADER["en"]},
        "partial_note": {
            "bn": "আপনার প্রশ্নের অন্য অংশটির জন্য আয়কর প্রশ্নোত্তরে নির্ভরযোগ্য উত্তর খুঁজে পাইনি। অংশটি আলাদা করে আরও নির্দিষ্টভাবে জিজ্ঞাসা করুন।",
            "en": "I couldn't find a reliable answer in the Income Tax FAQ for the other part of your question. Please ask that part separately, with a bit more detail."},
    }

    def __init__(self, data_path=FAQ_PATH):
        super().__init__(data_path)
        self._sem_query: str | None = None

    def preprocess(self, text_norm: str) -> str:
        text_norm = re.sub(r"(?<![a-z])(tex|taxe)(?![a-z])", "tax", text_norm)   # 3-letter typo the corrector leaves alone
        return correct_typos(text_norm, banglish=is_banglish(text_norm), domain="tax")

    def concepts_of(self, query: str, query_language: str | None = None) -> dict:
        return self.extract(self.preprocess(normalize(rewrite_amounts(query))), banglish=is_banglish(query, query_language))

    def anchor_strength(self, concepts: dict) -> str | None:
        found = set(concepts)
        if found & tax_lexicon.NOT_TAX:
            return None
        if found & tax_lexicon.TAX_ANCHORS:
            return "strong"
        if found & tax_lexicon.WEAK_ANCHORS:
            return "weak"
        return None

    def is_anchored(self, concepts: dict, services: list[str]) -> bool:
        strength = self.anchor_strength(concepts)
        if strength == "strong":
            return True
        return strength == "weak" and (not services or any(s in TAX_SERVICES for s in services))

    def _semantic(self, query: str) -> dict[int, float]:
        # the semantic layer compares the user's own words (not the amount tokens)
        return super()._semantic(self._sem_query or query)

    def _match(self, query: str, services: list[str], query_language: str | None) -> NidMatch:
        rq = rewrite_amounts(query)
        concepts = self.concepts_of(query, query_language)
        if not self.is_anchored(concepts, services):
            return NidMatch(None, concepts=concepts, reason="not an income tax question")
        self._sem_query = query
        try:
            res = super()._match(rq, services, query_language)
        finally:
            self._sem_query = None
        found = set(res.concepts)

        # A forbidden concept rules a question out even when the query looks like one of its
        # stored phrasings (the engine's near-copy rescue does not check forbids).
        if res.kind in ("answer", "clarify"):
            ok_ids = [i for i in res.faq_ids if not (self._specs[i][2] & found)]
            if res.kind == "answer" and ok_ids != res.faq_ids:
                res = NidMatch(None, concepts=res.concepts, reason="forbidden concept present", candidates=res.candidates)
            elif res.kind == "clarify" and ok_ids != res.faq_ids:
                res = (NidMatch("clarify", ok_ids, res.confidence, res.concepts, res.reason, candidates=res.candidates) if ok_ids
                       else NidMatch(None, concepts=res.concepts, reason="forbidden concept present", candidates=res.candidates))

        # Q59 is a worked example for ITS months; other figures -> the general rule (Q58)
        if res.kind == "answer" and res.faq_ids == [LOCATION_EXAMPLE_FAQ] and not _q59_example_matches(normalize(rq)):
            return NidMatch("answer", [LOCATION_RULE_FAQ], 0.75, res.concepts, "location example with other figures -> general rule",
                            candidates=res.candidates)
        if res.kind in ("answer", "multi", "partial"):
            return res

        # 50 lakh asked without saying male or female / 65+: the two worked examples differ
        if "AMT_50L" in found and not found & {"MALE", "WOMEN", "SENIOR", "GENDER"}:
            return NidMatch("clarify", list(EXAMPLE_50_LAKH), 0.5, res.concepts, "scenario: taxpayer category missing",
                            candidates=res.candidates)
        # "how much tax will I pay?" -- the exact figure needs details the user hasn't given
        if "TAX_DUE" in found:
            return NidMatch("need_info", [RATES_FAQ], 0.6, res.concepts, "need_info: tax amount depends on missing details",
                            candidates=res.candidates)
        if found & {"REBATE", "INVESTMENT"} and found & _AMOUNTS:
            return NidMatch("need_info", [REBATE_RULE_FAQ], 0.6, res.concepts, "need_info: rebate needs income and investment",
                            candidates=res.candidates)
        return res

    def render(self, m: NidMatch, lang: str) -> str | None:
        if m.kind == "need_info":
            topic = "tax" if m.faq_ids == [RATES_FAQ] else "rebate"
            return f"{_NEED_INFO[topic]['bn' if lang == 'bn' else 'en']}\n\n{self.answer(m.faq_ids[0], lang)}"
        return super().render(m, lang)


_MATCHER: TaxFaqMatcher | None = None


def get_matcher() -> TaxFaqMatcher:
    global _MATCHER
    if _MATCHER is None:
        _MATCHER = TaxFaqMatcher()
    return _MATCHER


def defers_to_driving_license(query: str, query_services: list[str] | None = None) -> bool:
    """The driving-license FAQ keeps the query when it names a DRIVING licence (driving
    licence / BRTA / learner). A bare "license" next to a tax word ("which licences need a
    tax return?", Q9) is a trade / import / firearms licence -- an Income Tax question."""
    from app.retrieval import dl_faq, dl_lexicon
    if not dl_faq.mentions_driving_license(query, query_services):
        return False
    dl = set(dl_lexicon.extract_concepts(correct_typos(normalize(query), banglish=is_banglish(query)), banglish=False))
    return bool(dl & dl_lexicon.DL_ANCHORS) or anchor_strength(query) != "strong"


def defers_to_education(query: str) -> bool:
    """The query names an exam level / board / academic certificate, so the Education
    FAQ keeps it. "দাখিল" / "dakhil" alone does not count: next to a tax return it is
    "submit" (রিটার্ন দাখিল), not the madrasa Dakhil exam."""
    from app.retrieval import edu_faq, edu_lexicon
    em = edu_faq.get_matcher()
    edu = set(em.extract(em.preprocess(normalize(query)), banglish=is_banglish(query))) & edu_lexicon.EDU_ANCHORS
    if edu - {"DAKHIL"}:
        return True
    return bool(edu) and not ({"RETURN", "E_RETURN", "REVISED", "FILE"} & set(get_matcher().concepts_of(query)))


def anchor_strength(query: str, query_language: str | None = None) -> str | None:
    """'strong' -- the query names income tax itself; 'weak' -- only a tax topic
    (house rent income, gold, pension ...); None -- not an income tax question."""
    m = get_matcher()
    return m.anchor_strength(m.concepts_of(query, query_language))


# Romanized-Bangla words: an "en" reply to a query using them goes out in Bangla.
_BANGLISH_WORDS = set("""
aykor ayokor ay aay ayer kor kordata korjoggo kormukto reyat binyog biniyog sompod shompod beton betan chakri chakrir vara bhara bari
gari garir jomi sanchayapatra sonchoypotro ferot jorimana mohila purush protibondhi muktijoddha sontan bou shami dan khoroch
ki koto kivabe kibhabe kothay kobe keno kon kono koyta koita ache nai nei hobe hoy lagbe lage dite dibo debo nibo pabo parbo jabe
korbo korte kore korle kora thakle amar ami apni apnar theke er te ta ti gulo gula diye niye sathe jonno upor porjonto
dekhabo dekhate dekhaite joma dakhil somoy deri tarikh sesh bochor mash mas pore abar notun proti online e hisab hishab
bolte bujhay mane jinis somporke jante chai bolun bolo dorkar proyojon nite kinte khulte korar sorkari bikash
kinle dile dewa deya paoa pawa jay hocche korche lagche thik vul bhul ase keu kar kake kemon eta oita eita sei ei bochore
ekhon jodi tahole naki hoye geche gechi kotodin kototuku amake amader tader tomar
""".split())
_ENGLISH_ONLY = {"e", "a", "i", "to", "tax", "return", "online", "register", "income"}


def _has_banglish_words(query: str) -> bool:
    if re.search(r"[ঀ-৿]", query):
        return False
    toks = re.findall(r"[a-z]+", query.lower())
    return any(t in _BANGLISH_WORDS and t not in _ENGLISH_ONLY for t in toks)


def reply_language_for(query: str, query_language: str | None = None) -> str:
    """Bangla script -> bn; Banglish (romanized Bangla) -> bn; English -> en.
    A sentence that mixes Bangla and English words is answered in Bangla."""
    if re.search(r"[ঀ-৿]", query):
        return "bn"
    if _has_banglish_words(query):
        return "bn"
    return reply_language(query, query_language)


def respond(query: str, query_services: list[str] | None = None, query_language: str | None = None,
            answer_language: str | None = None, strength: str = "strong") -> dict | None:
    """Same contract as nid_faq.respond / edu_faq.respond. strength="strong" only
    handles queries that name income tax itself; strength="weak" handles the rest
    (tax topics without a tax word) -- the pipeline calls that one last, and only
    keeps complete answers from it."""
    m = get_matcher()
    found = anchor_strength(query, query_language)
    if found is None or (strength == "strong" and found != "strong") or (strength == "weak" and found != "weak"):
        return None
    res = m.match(query, query_services, query_language)
    if res.kind in (None, "all_questions"):
        return None
    lang = answer_language or reply_language_for(query, query_language)
    return {"kind": res.kind, "answer": m.render(res, lang), "language": lang, "faq_ids": res.faq_ids,
            "confidence": res.confidence, "reason": res.reason, "concepts": sorted(res.concepts),
            "candidates": res.candidates, "anchor": found}
