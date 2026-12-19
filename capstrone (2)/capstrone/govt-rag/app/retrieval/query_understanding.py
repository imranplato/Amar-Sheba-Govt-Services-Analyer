# -*- coding: utf-8 -*-
"""Query understanding. Rule-based and deliberately conservative:
'Do NOT over-classify when uncertain' -- ambiguous service detection
retrieves broadly rather than forcing a guess.

v2 fixes (from the technical audit):
 - keyword matching now uses word boundaries, so short English keywords
   like "tin" no longer match substrings of unrelated words ("getTINg",
   "setTINg").
 - added `banglish` as a third detected language/script, with a small
   Banglish marker-word lexicon. Previously any Latin-script Banglish
   query was silently classified as English, which fed into a refusal
   gate that only understood Bangla/English content.
 - added service keywords/aliases for the two new post-audit service
   ids (land_mutation_records, vehicle_ownership_tax) and a first pass
   of Banglish keyword variants for the original 7 services.
 - when nid_correction matches, nid_registration is dropped from the
   match set -- "NID correction" was matching both NID keyword groups.

v3 fix (found in real testing): Bengali keywords no longer need a word
boundary AFTER them. Bangla attaches case endings directly to the noun
(পাসপোর্টের, লাইসেন্সের, খাজনার), so requiring a boundary after the keyword
made every inflected form miss and the question got no service at all.
Latin keywords keep the two-sided boundary.

v7 fix (found in real testing): "NID হারালে GD করতে হয় কি?" used হারালে
("if lost"), a different conjugation of the same verb as হারিয়ে ("having
lost") -- the reissue keyword list only had the latter. Also added বাতিল/
rejected-style words, নষ্ট (damaged), duplicate/ডুপ্লিকেট, and জিডি/GD.

v8 fix (found in real testing): adding জিডি/GD above made "NID হারালে GD
করতে হয় কি?" match BOTH nid_registration (bare "nid") and online_gd (bare
"জিডি" -- a real, pre-existing keyword for the separate police-report
service), so the single-service override below never fired. v8b fix
(found while testing v8 itself): a naive whole-sentence co-occurrence
check wrongly pulled in a genuinely different question -- "my PHONE is
lost, how do I file a GD using my NID number" -- since it also happens
to contain both a loss word and "nid" somewhere in the sentence. The fix
requires the loss/damage word to be ADJACENT to "nid"/"card", not just
present anywhere, so only a question actually about a lost/damaged NID
resolves to nid_correction; the phone-loss case correctly stays
ambiguous between nid_registration/online_gd rather than being
force-guessed either way.

v9 fix (found in real testing): "NID অ্যাকাউন্টের পাসওয়ার্ড ভুলে গেলে কী
করব?" (what if I FORGET my password?) was wrongly treated as a correction
question, because bare "ভুল" (wrong) is also the root of "ভুলে যাওয়া/গেলে"
("to forget") -- a completely different meaning. Excludes that specific
compound-verb continuation.

v10 fix (found in real testing): "I lost my phone, what should I do?" and
"What is the police emergency number?" matched NO service at all -- the
only existing online_gd triggers required the word "GD"/"জিডি" itself to
appear. Added "police"/"emergency"/"999" (safe -- no other service touches
these) plus targeted phone/item-loss compound phrases.

v11 fix (found in real testing): v10's targeted phrases still missed any
item not explicitly listed -- "I lost my laptop", "I lost my ATM card", "I
lost my motorcycle", "I lost my gold" all still matched nothing, and the
next untested item would always repeat this. Generalizes instead of
listing every possible item: if NOTHING else matched at all, and the
question mentions loss/theft, it is an online_gd question by elimination.
This is safe specifically BECAUSE it only fires on an empty match: "my
passport is lost" already matches epassport via "passport", so this rule
never touches it; only genuinely unclaimed "I lost my X" questions (any
X) fall through to here.
"""
import re
from dataclasses import dataclass, field

BENGALI_RANGE = re.compile(r"[\u0980-\u09FF]")
WORD_CHAR = r"[\w\u0980-\u09FF]"


def _kw_pattern(kw: str) -> re.Pattern:
    """Keyword match. Latin keywords need a word boundary on both sides (so "tin"
    does not match inside "getting"). Bengali keywords only need a boundary
    BEFORE them: Bangla attaches case endings directly to the noun (পাসপোর্টের,
    লাইসেন্সের, খাজনার), so a trailing boundary made every inflected form miss."""
    escaped = re.escape(kw.lower())
    if BENGALI_RANGE.search(kw):
        return re.compile(rf"(?<!{WORD_CHAR}){escaped}")
    return re.compile(rf"(?<!{WORD_CHAR}){escaped}(?!{WORD_CHAR})")


def _has_any(q_lower: str, keywords: list[str]) -> bool:
    return any(_kw_pattern(kw).search(q_lower) for kw in keywords)


SERVICE_KEYWORDS = {
    "driving_license": [
        "driving license", "driving licence", "ড্রাইভিং লাইসেন্স", "brta", "বিআরটিএ",
        "learner license", "লার্নার", "bsp", "smart card driving", "dl application",
        "driving licen", "gari chalanor license",
        "ড্রাইভিং license", "ড্রাইভিং licence", "driving লাইসেন্স",
        "driving licenses", "driving licences", "driving test",
    ],
    "nid_registration": [
        "nid", "national id", "এনআইডি", "জাতীয় পরিচয়পত্র", "new nid", "nid card",
        "voter registration", "nid korte", "nid banate",
        "ভোটার", "ভোটার আইডি", "ভোটার কার্ড", "ভোটার নিবন্ধন", "voter id", "voter card",
    ],
    "nid_correction": [
        "nid correction", "এনআইডি সংশোধন", "correct my nid", "nid সংশোধন", "nid vul",
        "nid thik", "nid update", "nid songsohon",
        "এনআইডি ভুল", "এনআইডিতে ভুল", "এনআইডিতে নাম ভুল", "এনআইডির ভুল", "এনআইডি পরিবর্তন",
        "এনআইডি ঠিক", "এনআইডিতে জন্ম তারিখ ভুল", "এনআইডির ঠিকানা পরিবর্তন",
    ],
    "epassport": [
        "passport", "পাসপোর্ট", "e-passport", "ই-পাসপোর্ট", "epassport",
        "mrp", "biometric enrolment", "pasport",
    ],
    "online_gd": [
        "gd", "জিডি", "general diary", "police diary", "online gd", "gd korte",
        "harano", "lost item report",
        "police", "emergency", "999", "চুরি", "theft", "stolen", "threat",
        "threatening", "threatened", "হুমকি",
        "lost phone", "phone lost", "lost my phone", "stolen phone", "phone stolen",
        "lost mobile", "mobile lost", "lost my mobile", "lost wallet", "lost bag",
        "lost item", "missing person", "নিখোঁজ",
        "মোবাইল হারি", "মোবাইল হারা", "ফোন হারি", "ফোন হারা", "জিনিস হারি", "জিনিস হারা",
        "মোবাইল চুরি", "ফোন চুরি",
    ],
    "ereturn": [
        "e-return", "ereturn", "ই-রিটার্ন", "income tax return", "আয়কর", "tin number",
        "টিআইএন", "nbr", "e-tax", "etax", "tax return", "return joma",
    ],
    "vehicle_ownership_tax": [
        "environment surcharge", "পরিবেশ সারচার্জ", "advance tax", "অগ্রিম কর",
        "vehicle ownership tax", "car tax nbr",
    ],
    "education_certificate_correction": [
        "certificate correction", "সনদ সংশোধন", "transcript", "ট্রান্সক্রিপ্ট", "eiin",
        "ssc certificate", "hsc certificate", "name correction certificate",
        "সার্টিফিকেট এ নাম ভুল",
        "এসএসসি", "এইচএসসি", "সার্টিফিকেট সংশোধন", "সার্টিফিকেটে নাম", "সার্টিফিকেটের নাম",
        "ডুপ্লিকেট সার্টিফিকেট", "মার্কশিট", "শিক্ষা বোর্ড",
        # v14 fix (found in real testing): PSC and JSC had NO keywords at all --
        # "PSC certificate কী?" matched zero services. Also added bare
        # "certificate"/"সার্টিফিকেট" (a plain "What is a PSC certificate?" has
        # no other trigger word), the madrasah-system equivalents (Dakhil=SSC,
        # Alim=HSC, JDC=JSC), and Banglish "shongshodhon"/"songshodhon".
        # v14b fix (found in real testing): bare "দাখিল" collided with "দাখিলা"
        # (a land-tax receipt -- a completely unrelated word that happens to
        # start with the same letters), breaking "জমির খাজনার দাখিলা কিভাবে
        # পাব?" by pulling it into education_certificate_correction too.
        # Dropped from SERVICE ROUTING; kept in direct.py's ranking category
        # (safe there -- it only runs within education-service evidence,
        # which a land-tax question never reaches). "সার্টিফিকেট" alone still
        # catches most Dakhil-certificate questions.
        "psc", "jsc", "পিএসসি", "জেএসসি", "jdc", "dakhil", "alim", "আলিম",
        "certificate", "সার্টিফিকেট", "সনদ", "shongshodhon", "songshodhon",
    ],
    "land_development_tax": [
        "land tax", "land development tax", "ভূমি উন্নয়ন কর", "dakhila", "দাখিলা",
        "khajna", "খাজনা", "lsg", "land.gov.bd", "jomir kor",
    ],
    "land_mutation_records": [
        "mutation", "namjari", "নামজারি", "খতিয়ান", "khatian", "mouza map",
        "মৌজা", "e-porcha", "jl number", "land record",
    ],
}

# Minimal Banglish (romanized Bangla) marker lexicon. Not exhaustive --
# a small, high-precision list is safer here than a large, noisy one,
# since a false "banglish" classification just triggers one extra LLM
# rewrite call (cheap), while a false "en" classification silently
# fails Banglish users (the bug this fixes).
BANGLISH_MARKERS = [
    "ki", "kivabe", "kibhabe", "koto", "kotota", "korte", "korbo", "korle", "kore",
    "lage", "lagbe", "dorkar", "hobe", "hoye", "amar", "amake", "ami", "apni", "tumi",
    "kothay", "kobe", "kono", "vul", "thik", "songsohon", "joma", "taka", "naki",
    "chai", "chaile", "pabo", "hocche", "hoyeche",
]

INTENT_KEYWORDS = {
    "overview": ["how do i", "process", "কিভাবে", "কীভাবে", "প্রক্রিয়া", "সম্পূর্ণ প্রক্রিয়া", "step by step", "kivabe", "kibhabe"],
    "eligibility": ["eligible", "যোগ্যতা", "কারা", "who can", "who must", "kara", "বয়স", "কত বছর", "boyos", "age", "minimum age"],
    "documents": ["documents needed", "required document", "কি কি লাগবে", "কাগজপত্র",
                   "প্রয়োজনীয় কাগজ", "ki ki lage", "ki lagbe", "kagoj",
                   "কি কি লাগে", "কী কী লাগে", "কি কাগজ", "কী কাগজ", "কাগজ লাগে",
                   "কী লাগে", "কি লাগে", "documents", "প্রমাণপত্র", "কাগজপত্র"],
    "fees": ["fee", "ফি", "cost", "কত টাকা", "price", "খরচ", "koto taka", "taka lage"],
    "processing_time": ["how long", "কত দিন", "কতদিন", "processing time", "সময় লাগে", "koto din"],
    "status": ["status", "স্ট্যাটাস", "track", "ট্র্যাক"],
    "correction": ["correct", "সংশোধন", "fix", "change", "songsohon", "vul thik", "পরিবর্তন"],
    "renewal": ["renew", "নবায়ন", "nobayon"],
    "complaint": ["complaint", "অভিযোগ", "appeal", "আপিল"],
    "contact": ["hotline", "phone number", "যোগাযোগ", "contact", "নম্বর", "কোথায়"],
    "reissue": ["lost", "damaged", "reissue", "re-issue", "replace", "হারিয়ে", "হারালে", "হারানো",
               "ক্ষতিগ্রস্ত", "নষ্ট", "পুনরায় ইস্যু", "harano", "harale", "nosto", "duplicate",
               "ডুপ্লিকেট", "জিডি", r"\bgd\b", "general diary", "বাতিল", "প্রত্যাখ্যান", "reject",
               "rejected", "rejection", "batil"],
    "account": ["password", "login", "log in", "পাসওয়ার্ড", "লগইন", "account", "অ্যাকাউন্ট"],
    # v9 fix (found in real testing): "সার্টিফিকেট উত্তোলনের ফি কত এবং
    # কীভাবে সংগ্রহ করব?" (collection fee AND how to collect) only
    # matched the generic "overview" keyword ("কীভাবে"), which
    # _GENERIC_INTENTS then deprioritizes -- "collection" was never
    # recognized as its own specific intent at all. Narrow,
    # high-precision keyword set (same reasoning as the
    # BANGLISH_MARKERS comment above: a missed match here just falls
    # back to the old overview/correction behavior, which is safe).
    "collection": ["collect", "collection", "pick up", "picking up",
                   "সংগ্রহ", "উত্তোলন", "withdraw", "withdrawal",
                   "সংগ্রহ করব", "উত্তোলন করব"],
}

# v9 fix: explicit-conjunction detector for compound-intent queries
# (see the compound_intents block in analyze_query() below).
# Deliberately narrow -- only a real conjunction word, never just
# two keyword lists happening to both match.
_COMPOUND_CONJUNCTION_RE = re.compile(
    r"(?:^|\s)(এবং|ও)(?:\s|$)|\band\b",
    re.IGNORECASE,
)

# Services whose keyword sets legitimately overlap; when both match,
# prefer the more specific one and drop the broader one.
SERVICE_PRIORITY_OVERRIDE = {
    frozenset({"nid_registration", "nid_correction"}): "nid_correction",
}


# Domain-noun expansion for Banglish queries: BM25 cannot match a
# Latin-script token against Bangla content no matter how the query is
# tokenized, and the mock embedder used in this sandbox has no real
# cross-script semantics either (a production bge-m3 embedder would
# help here, but shouldn't be the ONLY fix -- see the technical audit's
# note that Banglish handling must not depend entirely on swapping in
# a better embedder). This is a small, verified-against-the-corpus
# dictionary (see scripts/audit/exp_banglish.py) of the domain nouns
# that actually appear in the Bangla content, used to AUGMENT a
# Banglish query for retrieval only -- the augmented text is never
# shown to the user or sent to the LLM as the question.
BANGLISH_DOMAIN_MAP = {
    "license": "লাইসেন্স", "licence": "লাইসেন্স", "fee": "ফি", "fees": "ফি",
    "gd": "জিডি", "passport": "পাসপোর্ট", "pasport": "পাসপোর্ট",
    "tax": "কর", "khajna": "খাজনা", "songsohon": "সংশোধন", "correction": "সংশোধন",
    "certificate": "সার্টিফিকেট", "sartificate": "সার্টিফিকেট",
    "documents": "কাগজপত্র", "document": "কাগজপত্র", "kagoj": "কাগজপত্র",
    "renew": "নবায়ন", "nobayon": "নবায়ন", "driving": "ড্রাইভিং",
    "return": "রিটার্ন", "nid": "এনআইডি", "naam": "নাম", "name": "নাম",
    "thikana": "ঠিকানা", "address": "ঠিকানা", "mobile": "মোবাইল",
    "jonmo": "জন্ম", "birth": "জন্ম",
}


def expand_query_for_retrieval(query: str, qa: "QueryAnalysis") -> str:
    """Only used to build the text passed to BM25/embedding retrieval.
    The original `query` (unexpanded) is still what's shown to the
    user, sent to the LLM, and used for intent/service detection."""
    extra = []

    if qa.language == "banglish":
        tokens = re.findall(r"[a-zA-Z]+", query.lower())
        extra.extend(
            BANGLISH_DOMAIN_MAP[t]
            for t in tokens
            if t in BANGLISH_DOMAIN_MAP
        )

    # সনদ (native Bangla) and সার্টিফিকেট (English loanword) both mean
    # "certificate", but share no lexical overlap, so a query using one
    # word gets zero BM25 credit against a record that only uses the
    # other -- confirmed bug: an SSC date-of-birth question using
    # সার্টিফিকেট never retrieved the one correct SSC-only DOB record,
    # because that record only ever says সনদ, losing to unrelated
    # cross-level records that happened to say সার্টিফিকেট instead.
    # Adding the other spelling makes records using either word
    # reachable regardless of which one the query happens to use.
    if "সার্টিফিকেট" in query and "সনদ" not in query:
        extra.append("সনদ")
    elif "সনদ" in query and "সার্টিফিকেট" not in query:
        extra.append("সার্টিফিকেট")

    return query if not extra else query + " " + " ".join(extra)


@dataclass
class QueryAnalysis:
    raw_query: str
    language: str          # "bn" | "en" | "banglish" | "mixed"
    likely_services: list[str] = field(default_factory=list)
    intent: str | None = None
    is_ambiguous: bool = True
    # v6: WHO the correction is about (father_name/mother_name/name/date_of_birth/
    # address), detected independently of the correction/service keywords below.
    # See detect_correction_entity() -- this is what lets a paraphrase like
    # "আমার NID-তে বাবার নাম ভুল আছে, এটা কীভাবে ঠিক করব?" (no "সংশোধন" or
    # "পরিবর্তন" anywhere) still resolve to the specific father-name record.
    correction_entity: str | None = None
    # v9: queries that join two distinct specific intents with an
    # explicit conjunction (এবং/ও/and), e.g. "ফি কত এবং কীভাবে
    # সংগ্রহ করব?" (fee AND how to collect). Empty for every
    # ordinary single-intent query -- only populated by the narrow
    # conjunction check in analyze_query() below, so existing
    # single-intent behavior is unchanged whenever this is empty.
    compound_intents: list[str] = field(default_factory=list)


def detect_language(text: str) -> str:
    bn_chars = len(BENGALI_RANGE.findall(text))
    total_alpha = sum(c.isalpha() for c in text)
    if total_alpha == 0:
        return "en"
    ratio = bn_chars / total_alpha
    if ratio > 0.7:
        return "bn"
    if ratio > 0.15:
        return "mixed"
    # Latin-script dominant: decide en vs banglish by marker-word hits.
    tokens = re.findall(r"[a-zA-Z]+", text.lower())
    if tokens:
        hits = sum(1 for t in tokens if t in BANGLISH_MARKERS)
        if hits >= 1 and hits / len(tokens) >= 0.15:
            return "banglish"
    return "en"


_CORRECTION_SIGNAL_RE = re.compile(
    r"সংশোধন|পরিবর্তন|বদল(াও|ে)?|ঠিক\s*(করা|করব|করতে|কর)?"
    r"|ভুল(?!ে\s*(গেলে|গেছে|যান|যাবে|গিয়ে|যাওয়া|গেলো))"
    r"|\b(cor+ect(ion)?|fix(ed)?|chang(e|ing)|updat(e|ing)|amend(ment)?|wrong|incorrect|mistake(n)?)\b"
    r"|\b(songsohon|poriborton|bod+?ol|(v|bh)ul|t?hik)\b",
    re.IGNORECASE,
)

# Each entity is one compact regex covering its own spelling family, so a new
# spelling variant is one pattern edit, not a new list entry per combination.
_ENTITY_PATTERNS = [
    ("father_name", re.compile(r"বাবা(র)?|পিতা(র)?|\bbaba(r)?\b|\bfather'?s?\b", re.IGNORECASE)),
    ("mother_name", re.compile(r"মা(য়ের|র)?|মাতা(র)?|\bma+(yer|r)?\b|\bmother'?s?\b", re.IGNORECASE)),
    ("date_of_birth", re.compile(r"জন্ম\s*তারিখ|জন্মতারিখ|\bdob\b|\bdate\s+of\s+birth\b"
                                 r"|\bbirth\s*date\b|\bjonmo\s*tarikh\b", re.IGNORECASE)),
    ("address", re.compile(r"ঠিকানা|\baddress\b|\bthikana\b", re.IGNORECASE)),
    # "own name" is deliberately checked LAST and only matches generic name
    # words -- father_name/mother_name above already claimed anything that also
    # mentions a parent, so this only fires for a name question with no parent
    # mentioned (e.g. "নিজের নাম", "NID-এর নাম পরিবর্তন করতে...").
    ("name", re.compile(r"নাম|\bname\b|\bnaam\b", re.IGNORECASE)),
]

_ENTITY_PATTERN_MAP = dict(_ENTITY_PATTERNS)

# v10 fix (found in real testing): a question can ask to correct BOTH
# parents' names at once -- "আমার বাবা ও মায়ের নাম ভুল", "correct both my
# father's and mother's name", or simply "parents' name" / "পিতামাতার নাম".
# Fires either on an explicit "parents" word, or when the father_name AND
# mother_name patterns above both match the same question -- covering any
# order/wording ("father and mother", "mother and father", "বাবা ও মা",
# "মা ও বাবা") without duplicating those patterns here.
_BOTH_PARENTS_RE = re.compile(
    r"পিতামাতা|বাবা[-\s]?মা|মা[-\s]?বাবা|\bparents?\b|\bparent'?s\b",
    re.IGNORECASE,
)


def detect_correction_entity(text_lower: str) -> str | None:
    """WHO the correction concerns (father/mother/both parents/self-name/
    DOB/address), or None if the question does not mention a correctable
    field at all."""
    if _BOTH_PARENTS_RE.search(text_lower) or (
        _ENTITY_PATTERN_MAP["father_name"].search(text_lower)
        and _ENTITY_PATTERN_MAP["mother_name"].search(text_lower)
    ):
        return "both_parents_name"

    for entity, pattern in _ENTITY_PATTERNS:
        if pattern.search(text_lower):
            return entity
    return None


# v11: fires only when NOTHING else matched -- see the module docstring.
_GENERIC_LOST_STOLEN_RE = re.compile(
    r"\b(lost|stolen|missing|theft|robbed)\b"
    r"|হারি|হারা|চুরি|নষ্ট|খোয়া",
    re.IGNORECASE,
)


def analyze_query(query: str) -> QueryAnalysis:
    q_lower = query.lower()
    language = detect_language(query)

    matched_services = [svc for svc, kws in SERVICE_KEYWORDS.items() if _has_any(q_lower, kws)]
    for override_set, keep in SERVICE_PRIORITY_OVERRIDE.items():
        if override_set.issubset(set(matched_services)):
            matched_services = [s for s in matched_services if s not in override_set or s == keep]

    # v11 fix: see module docstring. Placed immediately after the initial
    # service-keyword pass and BEFORE every NID-specific override below, so
    # it never interferes with them -- it only ever changes an EMPTY match
    # into ["online_gd"], and every NID override below only runs when
    # nid_registration (or nid_registration+online_gd) already matched,
    # which is never the empty case this rule targets.
    if not matched_services and _GENERIC_LOST_STOLEN_RE.search(q_lower):
        matched_services = ["online_gd"]

    # v5 fix (found in real testing): "NID কার্ড হারিয়ে গেলে কীভাবে নতুন কার্ড পাব?"
    # matches BOTH "overview" (কীভাবে = "how") and "reissue" (হারিয়ে = "lost"), and
    # taking only the first dict-order match always picked "overview" -- since
    # almost every process question also contains a "how" word, this silently
    # hid every more specific intent (fees, documents, reissue, status, account,
    # ...) whenever the question also asked "how". Now: collect every matched
    # intent, and if "overview" is one of several, drop it in favor of the more
    # specific one(s) -- "how do I get a lost card" is about a lost card, not a
    # generic process explanation.
    # v6b fix: "correction" is just as generic as "overview" -- almost every
    # question that reaches the entity+correction-signal routing below also
    # contains a correction word, so "correction" would otherwise win the race
    # against a genuinely more specific ask ("what DOCUMENTS", "what FEE", "an
    # application that was REJECTED"). Deprioritize both equally.
    _GENERIC_INTENTS = {"overview", "correction"}
    all_matched_intents = [intent for intent, kws in INTENT_KEYWORDS.items() if _has_any(q_lower, kws)]
    specific_intents = [i for i in all_matched_intents if i not in _GENERIC_INTENTS]
    matched_intent = specific_intents[0] if specific_intents else (all_matched_intents[0] if all_matched_intents else None)

    # v9 fix (found in real testing): a question can genuinely ask
    # about two distinct things at once, e.g. "সার্টিফিকেটের ফি কত
    # এবং কীভাবে সংগ্রহ করব?" (fee AND collection process). Picking a
    # single intent above silently drops one half of the answer
    # downstream (direct.py's MAX_RECORDS cap). Only treat a query as
    # compound when there is an EXPLICIT conjunction joining 2+
    # already-matched specific intents -- never just because two
    # keyword lists happened to both match, which would wrongly flag
    # plenty of ordinary single-topic questions as compound (same
    # "don't over-classify when uncertain" rule this module already
    # follows elsewhere, e.g. the v8b fix above).
    compound_intents = []
    if len(specific_intents) >= 2 and _COMPOUND_CONJUNCTION_RE.search(q_lower):
        compound_intents = specific_intents[:2]

    # v4 fix (found in real testing), generalized in v8c: "NID-এর নাম পরিবর্তন
    # করতে কী কী কাগজ লাগে?" and "NID-এর তথ্য ভুল হলে কী করা যায়?" (no specific
    # field named at all) only matched the generic "nid" keyword
    # (nid_registration), never any nid_correction phrase -- the correction
    # wording sits apart from the exact nid_correction phrases in
    # SERVICE_KEYWORDS. This checks directly for the broad _CORRECTION_SIGNAL_RE
    # (which includes bare "ভুল"/"wrong", not just the narrower
    # INTENT_KEYWORDS["correction"] list) anywhere in the question, independent
    # of which single intent won the race above -- a question naming NID with
    # any correction wording is about correcting an existing NID, regardless of
    # whether a specific field is named.
    if matched_services == ["nid_registration"] and _CORRECTION_SIGNAL_RE.search(q_lower):
        matched_services = ["nid_correction"]

    # v5b fix (found in real testing): "NID কার্ড হারিয়ে গেলে কীভাবে নতুন কার্ড
    # পাব?" (lost NID, how do I get a new card) correctly got intent="reissue"
    # after the v5 fix above, but the SERVICE still came back as
    # nid_registration (correct, per its own keywords) while lost/damaged-card
    # replacement content lives under nid_correction in this dataset (the
    # replacement process reuses the correction portal flow). Using the same
    # keyword-set-as-standalone-intent-marker pattern as the correction override
    # above, rather than adding bare words like "lost"/"হারিয়ে" to
    # nid_correction's own keyword list directly, which would wrongly also
    # match unrelated questions (e.g. a lost PHONE, which is an online_gd
    # matter, not an NID one) whenever they happened to mention loss at all.
    #
    # v8 fix (found in real testing): adding জিডি/GD to the reissue keyword
    # list (see INTENT_KEYWORDS above) made "NID হারালে GD করতে হয় কি?" match
    # BOTH nid_registration (bare "nid") and online_gd (bare "জিডি" -- a real,
    # pre-existing online_gd keyword for the separate police-report service),
    # so the strict "== ['nid_registration']" check never fired for this case.
    # v8b fix (found while testing v8 itself): a naive whole-sentence
    # co-occurrence check of "any loss word + nid anywhere" wrongly pulled in
    # a genuinely different question -- "my PHONE is lost, how do I file a GD
    # using my NID number" -- since it also contains both a loss word and
    # "nid" somewhere in the sentence, even though the lost item is the phone,
    # not the NID. Requires the loss/damage word to be ADJACENT to
    # "nid"/"card" (not just present anywhere), so only a question actually
    # about a lost/damaged NID resolves to nid_correction -- the phone-loss
    # case correctly stays ambiguous between nid_registration/online_gd
    # rather than being force-guessed either way, consistent with this
    # module's own stated "do not over-classify when uncertain" design.
    _NID_LOSS_PROXIMITY_RE = re.compile(
        r"(এনআইডি|nid)\S{0,4}\s*(কার্ড|card)?\s*(হারালে|হারিয়ে|হারানো|নষ্ট|ক্ষতিগ্রস্ত|harano|harale|nosto|lost|damaged)"
        r"|(হারালে|হারিয়ে|হারানো|নষ্ট|ক্ষতিগ্রস্ত|harano|harale|nosto|lost|damaged)\s*(এনআইডি|nid|কার্ড|card)",
        re.IGNORECASE)
    svc_set = set(matched_services)
    if (svc_set == {"nid_registration"} or svc_set == {"nid_registration", "online_gd"}) \
            and _has_any(q_lower, INTENT_KEYWORDS["reissue"]) and _NID_LOSS_PROXIMITY_RE.search(q_lower):
        matched_services = ["nid_correction"]
    elif matched_services == ["nid_registration"] and _has_any(q_lower, INTENT_KEYWORDS["reissue"]):
        matched_services = ["nid_correction"]

    # v6 fix: detect WHO the correction is about (father/mother/self-name/DOB/
    # address) and whether the question signals correction at all via the
    # broadened _CORRECTION_SIGNAL_RE (which now also catches "ঠিক করা"/"fix"
    # and bare "ভুল"/"wrong" -- see the block above analyze_query for the real
    # failing paraphrases this fixes). If an entity is named and a correction
    # signal is present, route to nid_correction even when the older, narrower
    # SERVICE_KEYWORDS-based check above didn't catch it.
    correction_entity = detect_correction_entity(q_lower)
    has_correction_signal = bool(_CORRECTION_SIGNAL_RE.search(q_lower))
    if correction_entity and has_correction_signal and matched_services in ([], ["nid_registration"]):
        matched_services = ["nid_correction"]

    is_ambiguous = len(matched_services) != 1
    return QueryAnalysis(raw_query=query, language=language, likely_services=matched_services,
                          intent=matched_intent, is_ambiguous=is_ambiguous,
                          correction_entity=correction_entity if matched_services == ["nid_correction"] else None,
                          compound_intents=compound_intents)