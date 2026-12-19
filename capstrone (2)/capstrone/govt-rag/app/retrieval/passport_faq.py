# -*- coding: utf-8 -*-
""""Show me all Passport questions" list for the Passport question bank
(data/passport_faq/questions.json, built by scripts/build_passport_question_bank.py).

Only the list for now -- answers and an intent matcher come once the project owner
has supplied them. The owner has supplied the Bangla questions only: an English
request shows the Bangla list with a short English note until the English list is
added (then it is shown automatically).

Triggers: "passport all questions", "e-passport all question", "পাসপোর্টের সব প্রশ্ন",
"passport er sob prosno" ... -- Bangla and Banglish requests are answered in Bangla.
"""
from __future__ import annotations

import json
import re
from functools import lru_cache

from app.config import DATA_DIR
from app.retrieval.nid_faq import reply_language
from app.retrieval.nid_lexicon import normalize

DATA_PATH = DATA_DIR / "passport_faq" / "questions.json"

_ALL_QUESTIONS_RE = re.compile(
    r"all\s+(?:[\w/]+\s+){0,3}questions?|question\s+list|list\s+of\s+(?:all\s+)?questions|faq"
    r"|সব\s*প্রশ্ন|সকল\s*প্রশ্ন|সমস্ত\s*প্রশ্ন|প্রশ্নের\s*তালিকা|প্রশ্নগুলো|প্রশ্ন\s*সমূহ|প্রশ্নসমূহ"
    r"|(shob|sob|sokol|somosto|all)\s+(prosno|proshno|prashno|prosnogulo|proshnogulo|question)\w*"
    r"|(prosno|proshno|prashno)\s*(gulo|gula|er\s*list|talika)"
)
# passport / e-passport / পাসপোর্ট / ই-পাসপোর্ট (and common misspellings)
_PASSPORT_RE = re.compile(r"(?<![a-z])(e\s*)?(passport|pasport|passpot|passprot|paspot|passports)(?![a-z])|পাসপোর্ট|পাসপোট|পাসর্পোট")
_BANGLISH_RE = re.compile(r"(?<![a-z])(er|sob|shob|sokol|prosno|proshno|prashno|gulo|gula|dekhao|dekhan|den|dao|chai|ki|ki\s*ki|talika)(?![a-z])")

_NOTE_EN_PENDING = "(The English version of these questions will be added soon; they are shown in Bangla for now.)"
_HEADER_EN = "Please specify which Passport topic you'd like to know about, and ask again:"


@lru_cache(maxsize=1)
def _doc() -> dict:
    return json.loads(DATA_PATH.read_text(encoding="utf-8"))


def is_all_questions_query(query: str) -> bool:
    q = normalize(query)
    return bool(_ALL_QUESTIONS_RE.search(q) and _PASSPORT_RE.search(q))


def format_all_questions(lang: str) -> str:
    doc = _doc()
    english = lang == "en" and doc.get("english_available")
    blocks = []
    for cat in doc["categories"]:
        lines = [f"**{cat['title_en'] if english else cat['title_bn']}**"]
        lines += [f"Q{q['id']:03d}. {q['en'] if english else q['bn']}" for q in cat["questions"]]
        blocks.append("\n".join(lines))
    if english:
        head = f"**{doc.get('header_en') or _HEADER_EN}**"
    else:
        head = f"**{doc['header_bn']}**"
        if lang == "en":
            head = f"{_NOTE_EN_PENDING}\n\n{head}"
    return head + "\n\n" + "\n\n".join(blocks)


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
# intent matcher for the 100 Passport FAQs
# ------------------------------------------------------------------------------------
from app.retrieval import passport_lexicon  # noqa: E402
from app.retrieval.dl_typos import correct_typos  # noqa: E402
from app.retrieval.nid_faq import FaqMatcher, NidMatch, is_banglish  # noqa: E402

FAQ_PATH = DATA_DIR / "passport_faq" / "passport_faq_100.json"
PASSPORT_SERVICES = {"epassport"}

# ---- ages -> tokens ("amar boyosh 19" -> xage18to20) -------------------------------------------
_BN_DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
_AGE_WORD = r"(?:(?<![a-z])(?:boyosh|boyos|boyoshi|bayos|boyes|age|aged)(?![a-z])|বয়স|বয়স)"
_YEARS = r"(?:years?|yrs?|bochor|bosor|bochorer|বছর|বছরের)"
# "under / above" written after the number ("বয়স ১৮-এর কম", "boyosh 20 er beshi")
_AGE_DIR = r"(\s*(?:-?এর|er|এর)?\s*(কম|নিচে|নিচের|kom|niche|beshi|besi|বেশি|ঊর্ধ্বে|উর্ধ্বে|upore|উপরে))?"
_AGE_RES = [
    re.compile(_AGE_WORD + r"\s*(?:is\s*|holo\s*|হলো\s*|of\s*|:\s*|matro\s*)?(\d{1,2})(?:\s*" + _YEARS + r")?(?:\s*old)?" + _AGE_DIR, re.IGNORECASE),
    re.compile(r"(?<![\d.])(\d{1,2})\s*" + _YEARS + r"\s*(?:old|" + _AGE_WORD + r"\w*|বয়সী|বয়সি|boyoshi)(?!\s*(?:e\s*)?(?:passport|pasport|পাসপোর্ট|ই\s*পাসপোর্ট))"
               + _AGE_DIR, re.IGNORECASE),
    # "5 বছরের শিশু", "a 3 year old child" -- a number of years right before a child word
    re.compile(r"(?<![\d.])(\d{1,2})\s*" + _YEARS + r"(?:\s*old)?(?=\s*(?:শিশু|বাচ্চা|ছেলে|মেয়ে|সন্তান|child|baby|kid|son|daughter|boy|girl|chele|meye|baccha|sontan))()",
               re.IGNORECASE),
    # "I am 25", "ami 19" (a bare number after "I am")
    re.compile(r"(?<![a-z])(?:i\s*am|i\s*m|im|ami|আমি)\s+(\d{1,2})(?!\d|[.,]\d|\s*(?:page|pages|pristha|পৃষ্ঠা|taka|tk|টাকা|lakh))(?:\s*" + _YEARS + r")?(?:\s*old)?" + _AGE_DIR,
               re.IGNORECASE),
]
_UNDER = {"কম", "নিচে", "নিচের", "kom", "niche"}


def _age_token(n: int) -> str:
    if n < 6:
        return " xageunder6 "
    if n < 18:
        return " xageunder18 "
    if n <= 20:
        return " xage18to20 "
    return " xageover20 "


def rewrite_ages(text: str) -> str:
    """'amar boyosh 19' -> 'amar xage18to20'; 'bacchar boyosh 5 bochor' -> 'bacchar xageunder6'."""
    t = text.translate(_BN_DIGITS)
    def sub(m):
        n = int(m.group(1))
        direction = (m.group(3) or "").lower() if m.re.groups >= 3 else ""
        if direction:
            n = n - 1 if direction in _UNDER else n + 1
        return _age_token(n)

    for rx in _AGE_RES:
        t = rx.sub(sub, t)
    return t


# ---- fee (Q41-Q49) and delivery-time (Q38-Q40) selection --------------------------------------
DOMESTIC_FEES = {(48, 5): 41, (48, 10): 42, (64, 5): 43, (64, 10): 44}
MISSION_FEES = {48: 46, 64: 47}
WORKER_FEES = {48: 48, 64: 49}
DELIVERY_TIME = {"REGULAR": 38, "URGENT": 39, "SUPER_URGENT": 40}
# a fee question with any of these is about paying / refunds / correction, not "how much"
_FEE_NOT_AMOUNT = {"ONLINE", "CHANGE", "MISTAKE", "EXTRA"}
_HOW_TO = {"HOW", "CAN", "WHERE"}   # "HOW can I PAY the fee" is a payment question
_FEE_NEUTRAL = {"FEE", "P48", "P64", "Y5", "Y10", "PAGES", "VALIDITY", "REGULAR", "URGENT", "SUPER_URGENT", "ABROAD", "WORKER_STUDENT"}
_TIME_NEUTRAL = {"TIME", "REGULAR", "URGENT", "SUPER_URGENT", "P48", "P64", "Y5", "Y10", "PAGES", "VALIDITY", "ENROL"}


def _fee_choice(found: set) -> list[int]:
    """The fee question(s) that fit what the user said (48 / 64 pages, 5 / 10 years,
    inside Bangladesh / mission abroad, worker or student)."""
    pages = [p for p, c in ((48, "P48"), (64, "P64")) if c in found] or [48, 64]
    years = [y for y, c in ((5, "Y5"), (10, "Y10")) if c in found] or [5, 10]
    if "WORKER_STUDENT" in found:
        return [WORKER_FEES[p] for p in pages]
    if "ABROAD" in found:
        return [MISSION_FEES[p] for p in pages]
    return [DOMESTIC_FEES[(p, y)] for p in pages for y in years]


_HEADER_FEE = {
    "en": "The passport fee depends on the page count (48 or 64), the validity (5 or 10 years) and whether you apply inside Bangladesh "
          "or from a mission abroad. Which one do you mean?",
    "bn": "পাসপোর্টের ফি নির্ভর করে পৃষ্ঠা সংখ্যা (৪৮ বা ৬৪), মেয়াদ (৫ বা ১০ বছর) এবং দেশ থেকে নাকি বিদেশস্থ মিশন থেকে আবেদন করছেন তার উপর। আপনি কোনটি জানতে চান?",
}
_HEADER_TIME = {
    "en": "Delivery time depends on the delivery type (regular, urgent or super urgent). Which one do you mean?",
    "bn": "ডেলিভারির সময় নির্ভর করে ডেলিভারির ধরনের (নিয়মিত, জরুরী বা অতীব জরুরী) উপর। আপনি কোনটি জানতে চান?",
}
_HEADER_BN = "অনুগ্রহ করে পাসপোর্টের কোন বিষয়ে জানতে চান তা উল্লেখ করে আবার জিজ্ঞাসা করুন:"


class PassportFaqMatcher(FaqMatcher):
    extract = staticmethod(passport_lexicon.extract_concepts)
    concept_kind = passport_lexicon.CONCEPT_KIND
    anchors = passport_lexicon.PASSPORT_ANCHORS
    services = PASSPORT_SERVICES
    domain = "Passport"
    extra_stopwords = passport_lexicon.EXTRA_STOPWORDS
    texts = {
        "menu_header": {"bn": _HEADER_BN, "en": _HEADER_EN},
        "menu_header_categories": {"bn": _HEADER_BN, "en": _HEADER_EN},
        "partial_note": {
            "bn": "আপনার প্রশ্নের অন্য অংশটির জন্য পাসপোর্ট প্রশ্নোত্তরে নির্ভরযোগ্য উত্তর খুঁজে পাইনি। অংশটি আলাদা করে আরও নির্দিষ্টভাবে জিজ্ঞাসা করুন।",
            "en": "I couldn't find a reliable answer in the Passport FAQ for the other part of your question. Please ask that part separately, with a bit more detail."},
    }

    def __init__(self, data_path=FAQ_PATH):
        super().__init__(data_path)
        self._sem_query: str | None = None

    def preprocess(self, text_norm: str) -> str:
        return correct_typos(text_norm, banglish=is_banglish(text_norm), domain="passport")

    def concepts_of(self, query: str, query_language: str | None = None) -> dict:
        return self.extract(self.preprocess(normalize(rewrite_ages(query))), banglish=is_banglish(query, query_language))

    def anchor_strength(self, concepts: dict, query_norm: str = "") -> str | None:
        found = set(concepts)
        if "NO_PASSPORT" in found:
            # "can I register for NID without a passport?" is about the other thing
            return None
        # the word itself, checked on the text: compounds such as "regional passport office" or
        # "old passport" consume it during concept extraction
        if found & passport_lexicon.PASSPORT_ANCHORS or _PASSPORT_RE.search(query_norm):
            return "strong"
        if found & passport_lexicon.WEAK_ANCHORS or any(p <= found for p in passport_lexicon.WEAK_ANCHOR_PAIRS):
            return "weak"
        return None

    def strength_of(self, query: str, query_language: str | None = None) -> str | None:
        return self.anchor_strength(self.concepts_of(query, query_language), normalize(query))

    def is_anchored(self, concepts: dict, services: list[str]) -> bool:
        return True   # decided per query in _match (needs the text, see anchor_strength)

    def _semantic(self, query: str) -> dict[int, float]:
        # compare the user's own words (not the age tokens)
        return super()._semantic(self._sem_query or query)

    def _match(self, query: str, services: list[str], query_language: str | None) -> NidMatch:
        rq = rewrite_ages(query)
        concepts = self.concepts_of(query, query_language)
        if self.anchor_strength(concepts, normalize(query)) is None:
            return NidMatch(None, concepts=concepts, reason="not a passport question")
        found = set(concepts)
        salient = {c for c in found if self.concept_kind[c] == "S"}
        # fee questions: page count x validity x inside / abroad x applicant category
        if "FEE" in found and salient <= _FEE_NEUTRAL and not found & _FEE_NOT_AMOUNT \
                and not ("PAY" in found and found & _HOW_TO):
            ids = _fee_choice(found)
            if len(ids) == 1:
                return NidMatch("answer", ids, 0.9, concepts, "fee: page count / validity / applicant matched")
            return NidMatch("clarify", ids, 0.5, concepts, "scenario: fee needs page count / validity")
        # "amar NID nai, passport korte parbo?" -- which ID is needed by age answers it (Q63)
        if salient == {"NO_NID"}:
            return NidMatch("answer", [63], 0.75, concepts, "no NID: the ID needed depends on age")
        # "what documents do I need for a passport?" with nothing more specific -> which situation?
        if salient == {"DOCUMENTS"}:
            return NidMatch("clarify", [70, 63, 1], 0.5, concepts, "documents for a passport: which situation")
        # delivery time: regular / urgent / super urgent
        # ("passport urgent korte chai" -- a delivery type with nothing else asked is the same question)
        if salient <= _TIME_NEUTRAL and ("TIME" in found or (found & {"REGULAR", "URGENT"} and not found & {"SUPER_URGENT", "FEE"})):
            kinds = [DELIVERY_TIME[k] for k in ("REGULAR", "URGENT", "SUPER_URGENT") if k in found]
            if len(kinds) == 1:
                return NidMatch("answer", kinds, 0.9, concepts, "delivery time: category matched")
            return NidMatch("clarify", kinds or [38, 39, 40], 0.5, concepts, "scenario: delivery time needs the delivery type")
        self._sem_query = query
        try:
            res = super()._match(rq, services, query_language)
        finally:
            self._sem_query = None
        # a forbidden concept rules a question out, also for a near-copy phrasing
        if res.kind in ("answer", "clarify"):
            ok_ids = [i for i in res.faq_ids if not (self._specs[i][2] & found)]
            if res.kind == "answer" and ok_ids != res.faq_ids:
                return NidMatch(None, concepts=res.concepts, reason="forbidden concept present", candidates=res.candidates)
            if res.kind == "clarify" and ok_ids != res.faq_ids:
                return (NidMatch("clarify", ok_ids, res.confidence, res.concepts, res.reason, candidates=res.candidates) if ok_ids
                        else NidMatch(None, concepts=res.concepts, reason="forbidden concept present", candidates=res.candidates))
        return res

    def format_clarification(self, ids: list[int], lang: str, reason: str = "") -> str:
        if reason.startswith("scenario: fee") or reason.startswith("scenario: delivery"):
            head = (_HEADER_FEE if "fee" in reason else _HEADER_TIME)["bn" if lang == "bn" else "en"]
            items = "\n".join(f"{i}. {self.question(fid, lang)}" for i, fid in enumerate(ids, 1))
            return f"**{head}**\n\n{items}"
        return super().format_clarification(ids, lang)

    def render(self, m: NidMatch, lang: str) -> str | None:
        if m.kind == "clarify":
            return self.format_clarification(m.faq_ids, lang, m.reason or "")
        return super().render(m, lang)


_MATCHER: PassportFaqMatcher | None = None


def get_matcher() -> PassportFaqMatcher:
    global _MATCHER
    if _MATCHER is None:
        _MATCHER = PassportFaqMatcher()
    return _MATCHER


def anchor_strength(query: str, query_language: str | None = None) -> str | None:
    """'strong' -- the query names a passport; 'weak' -- only a passport topic (mission
    abroad, A-Challan, activation email ...); None -- not a passport question."""
    return get_matcher().strength_of(query, query_language)


def defers_to_driving_license(query: str, query_services: list[str] | None = None) -> bool:
    """The driving-license FAQ keeps a query that names a DRIVING licence (driving
    licence / BRTA / learner), even if it also says passport."""
    from app.retrieval import dl_faq, dl_lexicon
    if not dl_faq.mentions_driving_license(query, query_services):
        return False
    dl = set(dl_lexicon.extract_concepts(correct_typos(normalize(query), banglish=is_banglish(query)), banglish=False))
    return bool(dl & dl_lexicon.DL_ANCHORS)


def mentions_passport(query: str, query_language: str | None = None) -> bool:
    return anchor_strength(query, query_language) == "strong"


# Romanized-Bangla words: a query using them is answered in Bangla.
_BANGLISH_WORDS = set("""
ki koto kivabe kibhabe kothay kobe keno kon kono koyta ache nai nei hobe hoy lagbe lage dite dibo debo nibo pabo parbo jabe jay
korbo korte kore korle kora thakle amar ami apni apnar theke er te ta ti gulo gula diye niye sathe jonno porjonto din dine
notun abedon niyom bochor bochorer boyosh boyos baba mar bou chobi thikana jela dam taka vul bhul thik shongshodhon songshodhon
hariye churi geche gechi meyad pristha kagoj kagojpotro tottho jonmo nibondhon tarikh ghore bose bari
tulbo onno keu bacchar baccha sontan pesha biye naki tahole jodi chai bolun bolo dorkar ase ashe asheni pai paini pawa
korar korechi dekhabo dekhte likhbo puron jog bodlate dhorte perechi dekhao bidesh deshe sorkari chakri sromik chatro
""".split())


def reply_language_for(query: str, query_language: str | None = None) -> str:
    """Bangla script -> bn; Banglish (romanized Bangla) -> bn; English -> en."""
    if re.search(r"[ঀ-৿]", query):
        return "bn"
    if any(t in _BANGLISH_WORDS for t in re.findall(r"[a-z]+", query.lower())):
        return "bn"
    return reply_language(query, query_language)


def respond(query: str, query_services: list[str] | None = None, query_language: str | None = None,
            answer_language: str | None = None, strength: str = "strong") -> dict | None:
    """Same contract as nid_faq.respond / tax_faq.respond. strength="strong" handles queries
    that name a passport; strength="weak" the rest (passport topics without the word) --
    the pipeline calls that one last and keeps only complete answers. None when the
    query is not a passport question (the knowledge base then answers)."""
    m = get_matcher()
    if anchor_strength(query, query_language) != strength:
        return None
    if strength == "weak":
        from app.retrieval import dl_faq
        if dl_faq.mentions_driving_license(query, query_services):   # "renew my driving licence" is not Q71
            return None
    res = m.match(query, query_services, query_language)
    if res.kind in (None, "all_questions"):
        return None
    lang = answer_language or reply_language_for(query, query_language)
    return {"kind": res.kind, "answer": m.render(res, lang), "language": lang, "faq_ids": res.faq_ids,
            "confidence": res.confidence, "reason": res.reason, "concepts": sorted(res.concepts),
            "candidates": res.candidates}
