# -*- coding: utf-8 -*-
"""Intent matcher for the 105 Education Certificate FAQ questions
(data/education_faq/edu_faq_105.json, built by scripts/build_edu_faq_dataset.py),
plus the "show me all Education questions" list (data/education_faq/questions_105.json).

Same engine as the NID, driving-license and Online GD matchers
(app/retrieval/nid_faq.FaqMatcher) with the Education concept lexicon
(app/retrieval/edu_lexicon.py). Exam level (PSC/JSC/SSC/HSC), whose name
(own / father / mother), date of birth, birth registration, NID and the
document type are all salient, so "father's name on SSC" can never be
answered with the mother's-name, HSC or date-of-birth answer.

Routing (app/pipeline.py): runs before the driving-license / NID / Online GD
matchers when the query itself is about education certificates; a query
that names GD still goes to Online GD unless this matcher has a clean
answer (Q24 "is a GD required for a duplicate certificate"). A topic menu is
not shown here -- an education question with no specific topic keeps the
existing "which detail is wrong?" menu (app/generation/direct.py).
"""
from __future__ import annotations

import json
import re
from functools import lru_cache

from app.config import DATA_DIR
from app.retrieval import edu_lexicon
from app.retrieval.dl_typos import correct_typos
from app.retrieval.nid_faq import FaqMatcher, NidMatch, _CharNgramIndex, is_banglish, reply_language
from app.retrieval.nid_lexicon import normalize

DATA_PATH = DATA_DIR / "education_faq" / "questions_105.json"
FAQ_PATH = DATA_DIR / "education_faq" / "edu_faq_105.json"
EDU_SERVICES = {"education_certificate_correction"}

# Romanized-Bangla words: an "en" reply to a query using them goes out in Bangla.
_BANGLISH_WORDS = set("""
babar baba abbur abbu abba mayer maer ammur ammu amma nam naam namer vul bhul thik korbo korte kivabe kibhabe sonod
shonod sanad jonmo tarikh jonmotarikh nibondhon hariye haraye harano hariyeche nosto chire koto taka din lagbe lage
kagoj kagojpotro dorkar jachai sottayon bidesh bideshe chakri onubad kon koyti ache ki keno kothay kobe amar ami
tulbo tulte tola songroho alada mile milche abedon obostha pabo parbo jabe hobe hoy theke diye sathe jonno age pore
porashona sonshodhon songshodhon poriborton bondho ar er diyechi dibo debo kintu dekhay dekhacche dekhabo mot koyta koita
desh parthokko eki same naki chai lagche pacchi
""".split())


_ALL_QUESTIONS_RE = re.compile(
    r"all\s+(?:[\w/]+\s+){0,3}questions?|question\s+list|list\s+of\s+(?:all\s+)?questions|faq"
    r"|সব\s*প্রশ্ন|সকল\s*প্রশ্ন|প্রশ্নের\s*তালিকা|প্রশ্নগুলো"
    r"|(shob|sob|sokol|all)\s+(prosno|proshno|prashno|prosnogulo|question)"
)
# "education", "educational", "academic", "shikkha", "শিক্ষা" / "শিক্ষাগত" -- but
# not "শিক্ষানবিশ" (learner driving licence) or "শিক্ষার্থী" (student).
_EDU_MENTION_RE = re.compile(
    r"educat\w*|academic|shikkha|sikkha|shikha"
    r"|শিক্ষা(?!নবিশ|র্থী)|শিক্ষাগত|এডুকেশন"
)

_HEADER = {
    "en": "Please specify which Education Certificate topic you'd like to know about, and ask again:",
    "bn": "শিক্ষা সনদ সম্পর্কে আপনি ঠিক কোন বিষয়ে জানতে চান, তা নির্দিষ্ট করে আবার জিজ্ঞাসা করুন:",
}
_BN_PENDING_NOTE = "(প্রশ্নগুলোর বাংলা সংস্করণ শীঘ্রই যোগ করা হবে; আপাতত ইংরেজিতে দেখানো হলো।)"


@lru_cache(maxsize=1)
def _doc() -> dict:
    return json.loads(DATA_PATH.read_text(encoding="utf-8"))


def mentions_education(query: str) -> bool:
    return bool(_EDU_MENTION_RE.search(normalize(query)))


def is_all_questions_query(query: str) -> bool:
    q = normalize(query)
    return bool(_ALL_QUESTIONS_RE.search(q) and _EDU_MENTION_RE.search(q))


def format_all_questions(lang: str) -> str:
    bn = lang == "bn"
    blocks = []
    for cat in _doc()["categories"]:
        lines = [f"**{(cat['title_bn'] if bn else None) or cat['title_en']}**"]
        sub = None
        for q in cat["questions"]:
            if q["subheading_en"] and q["subheading_en"] != sub:
                sub = q["subheading_en"]
                lines.append(f"*{(q['subheading_bn'] if bn else None) or sub}*")
            lines.append(f"{q['id']}. {(q['bn'] if bn else None) or q['en']}")
        blocks.append("\n".join(lines))
    head = f"**{_HEADER['bn' if bn else 'en']}**"
    if bn and not _doc().get("bangla_available"):
        head += f"\n\n{_BN_PENDING_NOTE}"
    return head + "\n\n" + "\n\n".join(blocks)


def respond_all_questions(query: str, query_language: str | None = None,
                          answer_language: str | None = None) -> dict | None:
    if not is_all_questions_query(query):
        return None
    lang = answer_language or reply_language(query, query_language)
    return {"answer": format_all_questions(lang), "language": lang}


# ------------------------------------------------------------------------------------
# intent matcher
# ------------------------------------------------------------------------------------
class EduFaqMatcher(FaqMatcher):
    extract = staticmethod(edu_lexicon.extract_concepts)
    concept_kind = edu_lexicon.CONCEPT_KIND
    anchors = edu_lexicon.EDU_ANCHORS
    services = EDU_SERVICES
    domain = "Education certificate"
    extra_stopwords = edu_lexicon.EXTRA_STOPWORDS
    texts = {
        "menu_header": {"bn": _HEADER["bn"], "en": _HEADER["en"]},
        "menu_header_categories": {"bn": _HEADER["bn"], "en": _HEADER["en"]},
        "partial_note": {
            "bn": "আপনার প্রশ্নের অন্য অংশটির জন্য শিক্ষা সনদ প্রশ্নোত্তরে নির্ভরযোগ্য উত্তর খুঁজে পাইনি। অংশটি আলাদা করে আরও নির্দিষ্টভাবে জিজ্ঞাসা করুন।",
            "en": "I couldn't find a reliable answer in the Education Certificate FAQ for the other part of your question. Please ask that part separately, with a bit more detail."},
    }

    def __init__(self, data_path=FAQ_PATH):
        super().__init__(data_path)
        self.duplicate_of = {f["id"]: f["duplicate_of"] for f in self.faqs.values() if f.get("duplicate_of")}
        # The semantic layer (tie-break + near-copy rescue) must only hold phrasings of each
        # question's REAL meaning. Where the Bangla bank list asks something else for that
        # number, its text is left out -- otherwise typing that Bangla question would be taken
        # as a near-copy of this one and get this (unrelated) answer.
        self._bank = {fid: [f["question_en"], f["question_bn"] if f["question_bn_same_meaning"] else f["answer_heading_bn"],
                            *f["alt_expressions"]["en"], *f["alt_expressions"]["bn"], *f["alt_expressions"]["banglish"]]
                      for fid, f in self.faqs.items()}
        self._char = _CharNgramIndex(self._bank)

    def preprocess(self, text_norm: str) -> str:
        return correct_typos(text_norm, banglish=is_banglish(text_norm), domain="edu")

    def is_anchored(self, concepts: dict, services: list[str]) -> bool:
        found = set(concepts)
        if found & edu_lexicon.EDU_ANCHORS:
            return True
        # correcting the date of birth in the birth registration itself (Q101) -- no other FAQ has it
        if {"BIRTH_REG", "DOB"} <= found and "NIDCARD" not in found:
            return True
        # "...on my certificate" with no birth registration in it and nothing asking to fix /
        # register the NID itself: the certificate is the academic one, whatever service the
        # query analysis guessed
        # (a birth registration counts only when it is being compared with the certificates)
        if "CERTIFICATE" in found and "NID_TARGET" not in found and ("BIRTH_REG" not in found or "MISMATCH" in found):
            return True
        # "certificate", "attest", "student" ...: education when the query analysis also sees
        # education (or sees no service at all)
        return bool(found & edu_lexicon.WEAK_ANCHORS) and (not services or any(s in EDU_SERVICES for s in services))

    def question(self, fid: int, lang: str) -> str:
        # Bangla options show the Bangla wording of THIS question's meaning (the bank's
        # Bangla list asks something else for some numbers -- see the dataset builder).
        f = self.faqs[fid]
        return f["answer_heading_bn"] if lang == "bn" else f["question_en"]

    def _match(self, query: str, services: list[str], query_language: str | None) -> NidMatch:
        # Only a question that is itself about education certificates is answered here --
        # "what documents are needed for name correction?" alone is the NID question.
        concepts = self.extract(self.preprocess(normalize(query)), banglish=is_banglish(query, query_language))
        if not self.is_anchored(concepts, services):
            return NidMatch(None, concepts=concepts, reason="not an education certificate question")
        res = super()._match(query, services, query_language)
        # Q76/Q77 repeat Q51/Q52 word for word: never ask the user to choose between those two.
        # (Only for a real pair -- a one-option clarification stays a clarification.)
        if res.kind == "clarify" and len(res.faq_ids) >= 2:
            canon = {self.duplicate_of.get(i, i) for i in res.faq_ids}
            if len(canon) == 1:
                res = NidMatch("answer", res.faq_ids[:1], 0.75, res.concepts, "repeated question in the bank",
                               candidates=res.candidates)
        # A question's forbidden concept rules it out even when the query looks like one of its
        # stored phrasings ("I am a teacher, how can I correct MY OWN certificate?" is not the
        # student-procedure question). The engine's near-copy rescue does not check forbids.
        if res.kind in ("answer", "clarify"):
            ok_ids = [i for i in res.faq_ids if not (self._specs[i][2] & set(res.concepts))]
            if not ok_ids:
                return NidMatch(None, concepts=res.concepts, reason="forbidden concept present", candidates=res.candidates)
            if res.kind == "answer" and ok_ids != res.faq_ids:
                return NidMatch(None, concepts=res.concepts, reason="forbidden concept present", candidates=res.candidates)
            if res.kind == "clarify" and ok_ids != res.faq_ids:
                res = NidMatch("clarify", ok_ids, res.confidence, res.concepts, res.reason, candidates=res.candidates)
        return res


_MATCHER: EduFaqMatcher | None = None


def get_matcher() -> EduFaqMatcher:
    global _MATCHER
    if _MATCHER is None:
        _MATCHER = EduFaqMatcher()
    return _MATCHER


def is_education_query(query: str) -> bool:
    """The query itself is about education certificates (exam level, academic
    certificate, education board, marksheet, transcript ...)."""
    m = get_matcher()
    return bool(set(m.extract(m.preprocess(normalize(query)), banglish=is_banglish(query))) & edu_lexicon.EDU_ANCHORS)


def _reply_language(query: str, query_language: str | None) -> str:
    """bn for Bangla and Banglish. A sentence that mixes Bangla and English words
    ("duplicate certificate এর fee কত?") is answered in Bangla -- the same rule
    app/pipeline.py applies to "mixed" queries."""
    if re.search(r"[ঀ-৿]", query):
        return "bn"
    lang = reply_language(query, query_language)
    if lang == "en" and _has_banglish_words(query):
        return "bn"
    return lang


def _has_banglish_words(query: str) -> bool:
    if re.search(r"[ঀ-৿]", query):
        return False
    return any(t in _BANGLISH_WORDS for t in re.findall(r"[a-z]+", query.lower()))


def respond(query: str, query_services: list[str] | None = None, query_language: str | None = None,
            answer_language: str | None = None) -> dict | None:
    """Same contract as nid_faq.respond / dl_faq.respond / gd_faq.respond. A topic
    menu (education question with no specific topic) is returned as None so the
    pipeline keeps its existing behaviour for those."""
    m = get_matcher()
    res = m.match(query, query_services, query_language)
    if res.kind in (None, "menu", "all_questions"):
        return None
    lang = answer_language or _reply_language(query, query_language)
    src = m.faqs[res.faq_ids[0]]["answer_source"] if res.kind == "answer" else None
    answer = m.render(res, lang)
    if res.kind == "answer" and res.faq_ids[0] == FULL_FORM_FAQ:
        # only the abbreviation(s) the user asked about, in their order
        answer = full_forms_text(abbreviations_asked(query), lang)
    return {"kind": res.kind, "answer": answer, "language": lang, "faq_ids": res.faq_ids,
            "confidence": res.confidence, "reason": res.reason, "concepts": sorted(res.concepts),
            "candidates": res.candidates, "answer_source": src,
            # set when the answer is an existing knowledge-base record shown with its citation
            "kb_record": m.faqs[res.faq_ids[0]].get("kb_record") if res.kind == "answer" else None}


# ------------------------------------------------------------------------------------
# Q106 "full meanings of SSC, HSC, JSC and PSC" -- the reply names ONLY the
# abbreviation(s) the user asked about, in the order asked (the owner's text).
# ------------------------------------------------------------------------------------
FULL_FORM_FAQ = 106
FULL_FORMS = {
    "SSC": {"en": "SSC stands for Secondary School Certificate (মাধ্যমিক স্কুল সার্টিফিকেট).",
            "bn": "SSC-এর পূর্ণরূপ হলো Secondary School Certificate (মাধ্যমিক স্কুল সার্টিফিকেট)।"},
    "HSC": {"en": "HSC stands for Higher Secondary Certificate (উচ্চ মাধ্যমিক সার্টিফিকেট).",
            "bn": "HSC-এর পূর্ণরূপ হলো Higher Secondary Certificate (উচ্চ মাধ্যমিক সার্টিফিকেট)।"},
    "JSC": {"en": "JSC stands for Junior School Certificate (জুনিয়র স্কুল সার্টিফিকেট).",
            "bn": "JSC-এর পূর্ণরূপ হলো Junior School Certificate (জুনিয়র স্কুল সার্টিফিকেট)।"},
    "PSC": {"en": "PSC stands for Primary School Certificate (প্রাথমিক স্কুল সার্টিফিকেট). It usually refers to the "
                  "Primary Education Completion Examination certificate.",
            "bn": "PSC-এর পূর্ণরূপ হলো Primary School Certificate (প্রাথমিক স্কুল সার্টিফিকেট)। এটি সাধারণত প্রাথমিক শিক্ষা "
                  "সমাপনী পরীক্ষার সার্টিফিকেট বোঝাতে ব্যবহৃত হয়।"},
}
# whole-word abbreviations in either script ("SSC", "s.s.c", "এসএসসি"), not inside other words
_ABBR_RE = re.compile(
    r"(?<![a-zA-Z0-9ঀ-৿])(?:(?P<SSC>s\.?\s?s\.?\s?c|এসএসসি)|(?P<HSC>h\.?\s?s\.?\s?c|এইচএসসি)"
    r"|(?P<JSC>j\.?\s?s\.?\s?c|জেএসসি)|(?P<PSC>p\.?\s?s\.?\s?c|পিএসসি))(?![a-zA-Z0-9])",
    re.IGNORECASE,
)


def abbreviations_asked(query: str) -> list[str]:
    """SSC / HSC / JSC / PSC in the order they appear, each once."""
    out = []
    for m in _ABBR_RE.finditer(query):
        name = m.lastgroup
        if name not in out:
            out.append(name)
    return out


def full_forms_text(abbrs: list[str], lang: str) -> str:
    key = "bn" if lang == "bn" else "en"
    lines = [FULL_FORMS[a][key] for a in (abbrs or list(FULL_FORMS))]
    return lines[0] if len(lines) == 1 else "\n".join(f"- {line}" for line in lines)


def answer_covers_gd(fid: int) -> bool:
    """The FAQ's own question is about a GD (Q24), so a GD-naming query may keep it."""
    f = get_matcher().faqs[fid]
    return "GD" in {c for slot in f["match"]["required"] for c in slot} | set(f["match"]["optional"])
