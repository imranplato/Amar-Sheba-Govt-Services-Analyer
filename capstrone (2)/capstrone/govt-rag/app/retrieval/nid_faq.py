# -*- coding: utf-8 -*-
"""Intent-based matcher for the 100 NID/Voter FAQ questions.

Why this exists: the previous NID routing (app/generation/direct.py
_NID_TOPIC_PATTERNS) answered from ONE regex keyword per topic -- e.g. any
NID question containing "download"/"print" got the download answer, and any
containing "fee" got the new-registration fee answer, even "how much is the
father's-name CORRECTION fee". It also only knew 23 of the 100 questions.

Pipeline (per query):
  1. normalize()           NFC, lowercase, Bangla digits -> 0-9, ী/ূ vowel folding
  2. extract_concepts()    Bangla/English/Banglish surface forms -> concepts
                           (app/retrieval/nid_lexicon.py)
  3. rule scoring          every FAQ: required slots, optional concepts, forbidden
                           concepts, and a penalty for SALIENT query concepts the
                           FAQ doesn't account for
  4. semantic similarity   bge-m3 cosine against each FAQ's question bank (both
                           languages + alternative phrasings) when the real
                           embedder is loaded; character n-gram TF-IDF otherwise.
                           Used to break ties / rank clarification options --
                           never to answer on its own unless it is a near-copy
                           of a known phrasing (RESCUE threshold).
  5. decision              answer / multi-intent answer / partial answer +
                           note / clarification / topic menu / not-handled

A "clean" match = all required slots satisfied, nothing forbidden present, and
every salient concept in the query explained by the FAQ. Only clean matches
are answered directly; anything else asks the user (or, when it isn't really
an FAQ question at all, falls through to the normal KB retrieval pipeline).
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from app.config import DATA_DIR
from app.retrieval.nid_lexicon import (
    BN_CHAR, CONCEPT_KIND, NID_ANCHORS, extract_concepts, normalize,
)

DEFAULT_DATA_PATH = DATA_DIR / "nid_faq" / "nid_faq_100.json"
NID_SERVICES = {"nid_registration", "nid_correction"}

# --- scoring weights -----------------------------------------------------------
W_REQUIRED_SLOT = 2.0
W_OPTIONAL = 0.5          # per matched optional S/M concept (generic ones give nothing)
P_SALIENT = 1.5           # per salient query concept the FAQ doesn't explain
P_SEMI = 0.5              # per semi query concept the FAQ doesn't explain
SCORE_MARGIN = 1.0        # clean candidates closer than this are "tied" -> semantic decides
# --- semantic thresholds (embedding cosine / char-ngram cosine) -------------------
SEM_GAP = {"embedding": 0.03, "char": 0.05}
SEM_RESCUE = {"embedding": 0.92, "char": 0.82}
MAX_CLARIFY_OPTIONS = 3

_CONJ_RE = re.compile(
    r"(?<![a-zঀ-৿])(and|also|plus|as well as|ar|abong|ebong|এবং|ও|আর|এছাড়া|এছাড়াও|পাশাপাশি|সাথে|সঙ্গে)(?![a-zঀ-৿])|,"
)
_ALL_QUESTIONS_RE = re.compile(
    r"all\s+(?:[\w/]+\s+){0,3}questions?|question\s+list|list\s+of\s+(?:all\s+)?questions|faq"
    r"|সব\s*প্রশ্ন|সকল\s*প্রশ্ন|প্রশ্নের\s*তালিকা|প্রশ্নগুলো|shob\s+prosno|sob\s+prosno|sob\s+proshno|shob\s+proshno",
    re.IGNORECASE,
)
_ACRONYMS = {"nid", "otp", "pdf", "ssc", "hsc", "jsc", "gd", "id", "sim", "sms", "ec", "dob", "nidw", "md", "bd", "gov", "www", "https", "http"}
_EXTRA_BANGLISH = {"er", "te", "theke", "dite", "hobe", "kivabe", "korbo", "korte", "chai", "ache", "nai", "nei", "jabe",
                   "parbo", "hoyeche", "geche", "gechi", "lagbe", "lage", "kono", "amar", "ki", "kore", "hole", "dibo", "pabo",
                   "sob", "shob", "sokol", "prosno", "proshno", "prashno", "dekhao", "dekhan", "bolo", "bolen"}


@dataclass
class Candidate:
    faq: dict
    eligible: bool
    score: float
    core: set            # query concepts that satisfied a required slot
    unexplained: set     # salient query concepts the FAQ does not account for
    matched_req: int
    n_req: int
    vocab: set
    sem: float = 0.0

    @property
    def id(self) -> int:
        return self.faq["id"]


@dataclass
class NidMatch:
    kind: str | None                      # answer | multi | partial | clarify | menu | all_questions | None
    faq_ids: list[int] = field(default_factory=list)
    confidence: float = 0.0
    concepts: dict = field(default_factory=dict)
    reason: str = ""
    menu_categories: list[str] | None = None
    unanswered: list[str] = field(default_factory=list)
    candidates: list = field(default_factory=list)   # (id, eligible, score, sem, unexplained) for debugging/tests


# ------------------------------------------------------------------------------------
# semantic layers
# ------------------------------------------------------------------------------------
class _CharNgramIndex:
    """Character 2-4 gram TF-IDF. A lexical-fuzzy fallback for when the real
    embedder isn't loaded (tests, mock mode) -- it handles spelling variation
    within a script, NOT meaning, and not cross-script (Bangla vs Banglish)."""

    def __init__(self, texts_by_faq: dict[int, list[str]]):
        self.docs = [(fid, self._grams(t)) for fid, ts in texts_by_faq.items() for t in ts]
        df = Counter(g for _fid, gs in self.docs for g in set(gs))
        n = len(self.docs)
        self.idf = {g: math.log((n + 1) / (c + 1)) + 1 for g, c in df.items()}
        self.vecs = [(fid, self._vec(gs)) for fid, gs in self.docs]

    @staticmethod
    def _grams(text: str) -> Counter:
        t = normalize(text).replace(",", " ")
        t = re.sub(r"\s+", " ", t)
        return Counter(t[i:i + n] for n in (2, 3, 4) for i in range(len(t) - n + 1) if t[i:i + n].strip())

    def _vec(self, grams: Counter) -> dict:
        v = {g: c * self.idf.get(g, 0.0) for g, c in grams.items() if g in self.idf}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1.0
        return {g: x / norm for g, x in v.items()}

    def similarities(self, query: str) -> dict[int, float]:
        q = self._vec(self._grams(query))
        best: dict[int, float] = {}
        for fid, v in self.vecs:
            s = sum(w * v.get(g, 0.0) for g, w in q.items())
            if s > best.get(fid, -1.0):
                best[fid] = s
        return best


class _EmbeddingIndex:
    def __init__(self, embedder, texts_by_faq: dict[int, list[str]], cache_dir: Path):
        self.embedder = embedder
        self.ids, texts = [], []
        for fid, ts in texts_by_faq.items():
            for t in ts:
                self.ids.append(fid)
                texts.append(t)
        model_tag = getattr(getattr(embedder, "model", None), "_model_card_vars", {}) or type(embedder).__name__
        key = hashlib.sha256(("\n".join(texts) + str(model_tag) + type(embedder).__name__).encode("utf-8")).hexdigest()[:16]
        cache = cache_dir / f".bank_embeddings_{key}.npy"
        if cache.exists():
            self.mat = np.load(cache)
        else:
            self.mat = np.asarray(embedder.encode(texts), dtype=np.float32)
            try:
                np.save(cache, self.mat)
            except OSError:
                pass
        self.mat = self.mat / (np.linalg.norm(self.mat, axis=1, keepdims=True) + 1e-9)

    def similarities(self, query: str) -> dict[int, float]:
        q = np.asarray(self.embedder.encode([query])[0], dtype=np.float32)
        q = q / (np.linalg.norm(q) + 1e-9)
        sims = self.mat @ q
        best: dict[int, float] = {}
        for fid, s in zip(self.ids, sims):
            if s > best.get(fid, -1.0):
                best[fid] = float(s)
        return best


# ------------------------------------------------------------------------------------
# matcher
# ------------------------------------------------------------------------------------
class FaqMatcher:
    """Domain-independent intent matcher. A domain supplies its concept
    extractor + concept kinds (a lexicon module), the concepts that anchor a
    query to the domain, the service ids analyze_query() uses for it, and
    its user-facing texts. NidFaqMatcher (below) and
    app/retrieval/dl_faq.DlFaqMatcher are the two domains."""

    extract = staticmethod(extract_concepts)
    concept_kind = CONCEPT_KIND
    anchors = NID_ANCHORS
    services = NID_SERVICES
    domain = "NID/voter"
    texts = {
        "menu_header": {
            "bn": "আপনি ভোটার আইডি কার্ড/NID সম্পর্কে ঠিক কোন বিষয়ে জানতে চান, তা নির্দিষ্ট করে আবার জিজ্ঞাসা করুন:",
            "en": "Please specify which Voter ID Card/NID topic you'd like to know about, and ask again:"},
        "menu_header_categories": {
            "bn": "আপনি এনআইডির কোন তথ্য সংশোধন বা পরিবর্তন করতে চান, তা নির্দিষ্ট করে আবার জিজ্ঞাসা করুন:",
            "en": "Please tell me which NID detail you want to correct or change, and ask again:"},
        "partial_note": {
            "bn": "আপনার প্রশ্নের অন্য অংশটির জন্য NID প্রশ্নোত্তরে নির্ভরযোগ্য উত্তর খুঁজে পাইনি। অংশটি আলাদা করে আরও নির্দিষ্টভাবে জিজ্ঞাসা করুন।",
            "en": "I couldn't find a reliable answer in the NID FAQ for the other part of your question. Please ask that part separately, with a bit more detail."},
    }

    extra_stopwords: frozenset = frozenset()   # domain words that are not a topic of their own

    def menu_categories(self, concepts: dict) -> list[str] | None:
        """Which categories the topic menu should list (None = all)."""
        return None

    def preprocess(self, text_norm: str) -> str:
        """Hook to clean the normalized query before concept extraction
        (the driving-license matcher fixes typos here). NID: unchanged."""
        return text_norm

    def is_anchored(self, concepts: dict, services: list[str]) -> bool:
        """Does the query itself name this domain?"""
        return bool(set(concepts) & self.anchors)

    def __init__(self, data_path: Path | str = DEFAULT_DATA_PATH):
        self.data_path = Path(data_path)
        doc = json.loads(self.data_path.read_text(encoding="utf-8"))
        self.categories = doc["categories"]
        self.faqs = {f["id"]: f for f in doc["faqs"]}
        self._specs = {}
        for fid, f in self.faqs.items():
            req = [set(slot) for slot in f["match"]["required"]]
            opt = set(f["match"]["optional"])
            self._specs[fid] = (req, opt, set(f["match"]["forbid"]), set().union(*req) | opt)
        self._weak = {fid: all(self.concept_kind[c] == "G" for slot in spec[0] for c in slot)
                      for fid, spec in self._specs.items()}
        self._bank = {fid: [f["question_en"], f["question_bn"], *f["alt_expressions"]["en"],
                            *f["alt_expressions"]["bn"], *f["alt_expressions"]["banglish"]]
                      for fid, f in self.faqs.items()}
        self._char = _CharNgramIndex(self._bank)
        self._emb: _EmbeddingIndex | None = None
        self._cache: dict[tuple, NidMatch] = {}

    # -- semantic ---------------------------------------------------------------
    def attach_embedder(self, embedder) -> bool:
        """Use a real sentence embedder (bge-m3) for the semantic layer. The
        hashing MockHashEmbedder carries no meaning, so it is ignored."""
        if embedder is None or type(embedder).__name__ == "MockHashEmbedder":
            return False
        self._emb = _EmbeddingIndex(embedder, self._bank, self.data_path.parent)
        self._cache.clear()
        return True

    @property
    def semantic_mode(self) -> str:
        return "embedding" if self._emb is not None else "char"

    def _semantic(self, query: str) -> dict[int, float]:
        return (self._emb or self._char).similarities(query)

    # -- scoring ----------------------------------------------------------------
    def _score(self, fid: int, concepts: dict) -> Candidate:
        req, opt, forbid, vocab = self._specs[fid]
        q = set(concepts)
        slot_hits = [slot & q for slot in req]
        matched = sum(1 for h in slot_hits if h)
        eligible = matched == len(req) and not (forbid & q)
        core = set().union(*slot_hits) if slot_hits else set()
        kind = self.concept_kind
        unexplained = {c for c in q if kind[c] == "S" and c not in vocab}
        semi_unexpl = {c for c in q if kind[c] == "M" and c not in vocab}
        bonus = sum(1 for c in (opt & q) if kind[c] != "G")
        score = (W_REQUIRED_SLOT * matched + W_OPTIONAL * bonus
                 - P_SALIENT * len(unexplained) - P_SEMI * len(semi_unexpl))
        return Candidate(self.faqs[fid], eligible, score, core, unexplained, matched, len(req), vocab)

    # -- main entry ---------------------------------------------------------------
    def match(self, query: str, query_services: list[str] | None = None,
              query_language: str | None = None) -> NidMatch:
        key = (query, tuple(query_services or ()), query_language)
        if key in self._cache:
            return self._cache[key]
        result = self._match(query, query_services or [], query_language)
        if len(self._cache) > 512:
            self._cache.clear()
        self._cache[key] = result
        return result

    def _match(self, query: str, services: list[str], query_language: str | None) -> NidMatch:
        qn = self.preprocess(normalize(query))
        banglish = is_banglish(query, query_language)
        covered: list = []
        concepts = self.extract(qn, banglish=banglish, covered=covered)
        unknown_words = _unknown_content_words(qn, covered, self.extra_stopwords)
        anchored = self.is_anchored(concepts, services)

        if _ALL_QUESTIONS_RE.search(qn) and anchored:
            return NidMatch("all_questions", concepts=concepts, confidence=1.0, reason="explicit all-questions request")

        other_services = [s for s in services if s not in self.services]
        own_service = any(s in self.services for s in services)
        if not anchored and (other_services or not own_service):
            return NidMatch(None, concepts=concepts, reason=f"not a {self.domain} question")

        sem = self._semantic(query)
        cands = [self._score(fid, concepts) for fid in self.faqs]
        for c in cands:
            c.sem = sem.get(c.id, 0.0)
        mode = self.semantic_mode
        salient = {c for c in concepts if self.concept_kind[c] == "S"}
        debug = sorted(((c.id, c.eligible, round(c.score, 2), round(c.sem, 3), sorted(c.unexplained))
                        for c in cands if c.eligible or c.matched_req), key=lambda x: (-x[1], -x[2], -x[3]))[:8]

        def done(kind, ids, conf, reason, **kw):
            return NidMatch(kind, ids, conf, concepts, reason, candidates=debug, **kw)

        # 1. clean matches -------------------------------------------------------
        # A "weak" FAQ is one whose required evidence is entirely generic
        # (overview = what-is + NID; online_apply = online + apply). Words the
        # lexicon doesn't recognise could be the real topic ("NID card er
        # COLOR ki?"), so such an FAQ is only answered when nothing in the
        # query is left unexplained.
        clean = sorted((c for c in cands if c.eligible and not c.unexplained
                        and not (unknown_words and self._weak[c.id])), key=lambda c: (-c.score, -c.sem))
        if clean:
            best = clean[0]
            tied = [c for c in clean[1:] if best.score - c.score < SCORE_MARGIN]
            if not tied:
                return done("answer", [best.id], 0.9, "single clean intent match")
            pool = sorted([best, *tied], key=lambda c: -c.sem)
            if pool[0].sem - pool[1].sem >= SEM_GAP[mode]:
                return done("answer", [pool[0].id], 0.75, f"tie broken by {mode} similarity")
            return done("clarify", [c.id for c in pool[:MAX_CLARIFY_OPTIONS]], 0.4, "several equally good intents")

        # 2. multiple intents, each explained by a different FAQ ----------------------
        clause_of = _clause_index(qn)
        multi = self._try_multi(cands, salient, concepts, clause_of)
        if multi:
            return done("multi", [c.id for c in multi], 0.8, "multi-intent query")

        # 3. one part answerable, another part (in a separate clause) is not -----------
        part = self._try_partial(cands, concepts, clause_of)
        if part:
            best, rest = part
            return done("partial", [best.id], 0.7, "one clause answered, remainder unanswered", unanswered=sorted(rest))

        # 4. near-copy of a known phrasing (semantic rescue) ------------------------
        top = max(cands, key=lambda c: c.sem)
        if top.sem >= SEM_RESCUE[mode] and (top.eligible or top.matched_req >= 1) and len(top.unexplained) <= 1:
            return done("answer", [top.id], 0.7, f"near-duplicate of a known phrasing ({mode} {top.sem:.2f})")

        # 5. nothing specific asked -> topic menu -----------------------------------
        if not salient:
            return done("menu", [], 0.5, f"{self.domain} question without a specific topic",
                        menu_categories=self.menu_categories(concepts))

        # 6. clarification among the FAQs that cover what the user mentioned ---------
        ranked = []
        for c in cands:
            overlap = len(c.vocab & salient)
            if overlap == 0 or c.matched_req == 0:
                continue
            ranked.append((overlap, c.eligible, c.matched_req / c.n_req, c.sem, c))
        ranked.sort(key=lambda x: (-x[0], -x[1], -x[2], -x[3]))
        if ranked:
            return done("clarify", [r[-1].id for r in ranked[:MAX_CLARIFY_OPTIONS]], 0.35,
                        "no FAQ fully covers the question")
        return done(None, [], 0.0, f"{self.domain} question outside the 100-FAQ set")

    def _try_multi(self, cands, salient, concepts, clause_of):
        if len(set(clause_of(concepts[c]) for c in salient)) < 2:
            return None
        elig = sorted((c for c in cands if c.eligible), key=lambda c: (len(c.unexplained), -c.score, -c.sem))
        picked, remaining = [], set(salient)
        for c in elig:
            core_sal = c.core & salient
            if not core_sal or not (core_sal & remaining):
                continue
            if any(core_sal <= p.core for p in picked):
                continue
            picked.append(c)
            remaining -= c.vocab
            if not remaining or len(picked) == 3:
                break
        if len(picked) < 2 or remaining:
            return None
        clause_sets = [{clause_of(concepts[k]) for k in (p.core & salient)} for p in picked]
        for i in range(len(clause_sets)):
            for j in range(i + 1, len(clause_sets)):
                if clause_sets[i] == clause_sets[j]:
                    return None
        return sorted(picked, key=lambda p: min(concepts[k] for k in p.core & salient))

    def _try_partial(self, cands, concepts, clause_of):
        elig = sorted((c for c in cands if c.eligible and c.unexplained and (c.core & set(c.unexplained) == set())),
                      key=lambda c: (len(c.unexplained), -c.score, -c.sem))
        for c in elig[:3]:
            core_sal = {k for k in c.core if self.concept_kind[k] == "S"}
            if not core_sal:
                continue
            core_clauses = {clause_of(concepts[k]) for k in core_sal}
            rest_clauses = {clause_of(concepts[k]) for k in c.unexplained}
            if core_clauses.isdisjoint(rest_clauses):
                return c, c.unexplained
        return None

    # -- formatting -----------------------------------------------------------
    def question(self, fid: int, lang: str) -> str:
        return self.faqs[fid]["question_bn" if lang == "bn" else "question_en"]

    def answer(self, fid: int, lang: str) -> str:
        return self.faqs[fid]["answer_bn" if lang == "bn" else "answer_en"]

    def format_menu(self, lang: str, categories: list[str] | None = None) -> str:
        bn = lang == "bn"
        header = self.texts["menu_header_categories" if categories else "menu_header"]["bn" if bn else "en"]
        blocks = []
        for cat in self.categories:
            if categories and cat["code"] not in categories:
                continue
            lines = [f"**{cat['title_bn'] if bn else cat['title_en']}**"]
            lines += [f"{fid}. {self.question(fid, lang)}" for fid in cat["question_ids"]]
            blocks.append("\n".join(lines))
        return f"**{header}**\n\n" + "\n\n".join(blocks)

    def format_clarification(self, ids: list[int], lang: str) -> str:
        bn = lang == "bn"
        head = ("আপনার প্রশ্নটি ঠিক কোন বিষয়ে, তা আমি নিশ্চিত হতে পারছি না। নিচের কোনটি জানতে চান? যেটি প্রযোজ্য, সেটি লিখে আবার জিজ্ঞাসা করুন:"
                if bn else "I'm not sure exactly which of these you mean. Which one would you like to know? Please ask the one that fits:")
        items = "\n".join(f"{i}. {self.question(fid, lang)}" for i, fid in enumerate(ids, 1))
        tail = ("এর কোনোটিই না হলে, প্রশ্নটি আরও নির্দিষ্ট করে লিখুন।" if bn else
                "If none of these fits, please rephrase your question with more detail.")
        return f"**{head}**\n\n{items}\n\n{tail}"

    def render(self, m: NidMatch, lang: str) -> str | None:
        if m.kind == "answer":
            return self.answer(m.faq_ids[0], lang)
        if m.kind == "multi":
            return "\n\n---\n\n".join(self.answer(fid, lang) for fid in m.faq_ids)
        if m.kind == "partial":
            note = self.texts["partial_note"]["bn" if lang == "bn" else "en"]
            return f"{self.answer(m.faq_ids[0], lang)}\n\n---\n\n{note}"
        if m.kind == "clarify":
            return self.format_clarification(m.faq_ids, lang)
        if m.kind in ("menu", "all_questions"):
            return self.format_menu(lang, m.menu_categories)
        return None


class NidFaqMatcher(FaqMatcher):
    """The 100 NID/Voter FAQs (class defaults above are the NID domain)."""

    # "ki vabe" written as two words: "vabe" is part of "how", not a topic word
    extra_stopwords = frozenset({"vabe", "bhabe", "babe"})

    def menu_categories(self, concepts: dict) -> list[str] | None:
        # "I want to correct my NID" with no field named -> the correction categories
        return ["1.6", "1.7", "2.5", "2.6"] if "CORRECT" in concepts else None

    def _match(self, query, services, query_language):
        res = super()._match(query, services, query_language)
        # never offer a question whose forbidden concept is in the query as a clarification option
        # ("open a bank ACCOUNT with my NID" is not new registration, Q3)
        if res.kind == "clarify":
            ok = [i for i in res.faq_ids if not (self._specs[i][2] & set(res.concepts))]
            if ok and ok != res.faq_ids:
                res = NidMatch("clarify", ok, res.confidence, res.concepts, res.reason, candidates=res.candidates)
        return res


# Function words that carry no topic (en / bn / Banglish). Anything else that
# no lexicon form covered counts as an "unknown content word".
_STOPWORDS = set("""
a an the is are am was were be been i im my me mine you your we our it its this that these those there what which who whom
whose how can could do does did to for of in on at with and or but if so as by from about please tell want wanted know need
get got any some will would should shall may might must just also very really bd bangladesh bangladeshi thing things one
কী কি কে আমি আমার আমাকে আপনি আপনার তুমি এটা এটি এই ওই সেই কোন কোনো কোনটি করে করা করব করবো করতে করি জানতে জানাবেন চাই এবং ও বা আর
হয় হবে হলে হয়েছে আছে না নয় আসলে আসল এর একটি একটা কিভাবে কীভাবে জন্য সম্পর্কে বিষয়ে দয়া করে প্লিজ তাহলে তো যে যদি থেকে দিয়ে নিয়ে ভাই আপু
ami amar amake apni apnar tumi ta ti er r e te ke ki kore kora korbo korte kori chai jante janaben hobe hoy hole ache
na noy ekta ekti kivabe kibhabe jonno somporke doya plz pls bhai vai apu tahole to je jodi theke diye niye naki bolen bolun
""".split())
_STOPWORDS = {normalize(w).strip() for w in _STOPWORDS}


def _unknown_content_words(qn: str, covered: list, extra_stopwords=frozenset()) -> list[str]:
    mask = [False] * len(qn)
    for a, b in covered:
        for i in range(a, min(b, len(qn))):
            mask[i] = True
    out = []
    for m in re.finditer(r"[a-z0-9ঀ-৿]+", qn):
        if any(mask[m.start():m.end()]):
            continue
        w = m.group(0)
        if w in _STOPWORDS or w in extra_stopwords or w.isdigit() or len(w) == 1:
            continue
        out.append(w)
    return out


def _clause_index(qn: str):
    cuts = [m.start() for m in _CONJ_RE.finditer(qn)]
    return lambda pos: sum(1 for c in cuts if c < pos)


def is_banglish(query: str, query_language: str | None = None) -> bool:
    if BN_CHAR.search(query):
        return False
    if query_language == "banglish":
        return True
    toks = re.findall(r"[a-z]+", query.lower())
    return sum(t in _EXTRA_BANGLISH for t in toks) >= 2


def reply_language(query: str, query_language: str | None = None) -> str:
    """bn for Bangla and Banglish; mixed-script goes to whichever script
    dominates once acronyms (NID, OTP, PDF, SSC...) are ignored."""
    if query_language == "bn" or is_banglish(query, query_language):
        return "bn"
    bn_letters = len(BN_CHAR.findall(query))
    if bn_letters == 0:
        return "en"
    latin = sum(len(t) for t in re.findall(r"[a-zA-Z]+", query) if t.lower() not in _ACRONYMS)
    if bn_letters >= latin:
        return "bn"
    return "bn" if is_banglish(re.sub(r"[ঀ-৿]+", " ", query)) else "en"


_MATCHER: NidFaqMatcher | None = None


def get_matcher() -> NidFaqMatcher:
    global _MATCHER
    if _MATCHER is None:
        _MATCHER = NidFaqMatcher()
    return _MATCHER


def respond(query: str, query_services: list[str] | None = None, query_language: str | None = None,
            answer_language: str | None = None) -> dict | None:
    """Pipeline-facing helper. Returns None when the query isn't handled by the
    NID FAQ at all; otherwise a dict with kind/answer/language/faq_ids/confidence."""
    m = get_matcher()
    res = m.match(query, query_services, query_language)
    if res.kind is None:
        return None
    lang = answer_language or reply_language(query, query_language)
    return {"kind": res.kind, "answer": m.render(res, lang), "language": lang, "faq_ids": res.faq_ids,
            "confidence": res.confidence, "reason": res.reason, "concepts": sorted(res.concepts),
            "candidates": res.candidates}
