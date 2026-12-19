# -*- coding: utf-8 -*-

"""
Answer Bangla AND English questions straight from the project's own
records -- no LLM.

Why:

- CPU-only local LLM is too slow for this project.
- Stored records are safer because the system does not invent or rewrite
  factual information.
- The answer is taken directly from the best matching stored record.

What the user sees:

- One best matching stored record
- Clean readable formatting
- Source marker [E1]
- Stale-data warning where applicable
- Verification caveat where applicable
- No unrelated secondary records

Important:

- This file does NOT generate new factual content.
- It only selects and formats retrieved records.
"""

import re

from app.retrieval import dl_faq, edu_faq, gd_faq, land_faq, nid_faq, passport_faq, tax_faq
from app.generation.citations import build_citations
from app.generation.confidence import assess, apply_verification_caveat


# ---------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------

# Show only the best matching record.
# This prevents unrelated records such as correction/review information
# from appearing together with a lost/reissue answer.
MAX_RECORDS = 1

# Used only if this file is later configured to show secondary records.
MAX_SECONDARY_CHARS = 700


# ---------------------------------------------------------------------
# Formatting helpers
# ---------------------------------------------------------------------

_SUBHEADING = re.compile(
    r"(?<=[।.!?])\s+(\*\*[^*\n]{1,60}\*\*)"
)

_INLINE_ITEM = re.compile(
    r"(?<=[^\n\d])\s+(?=(?:[2-9]|1[0])\.\s)"
)


def _clip(text: str, limit: int, clipped_label: str) -> str:
    """
    Keep long secondary records readable without cutting mid-sentence.
    """

    if len(text) <= limit:
        return text

    cut = text[:limit]

    i = max(
        cut.rfind("।"),
        cut.rfind(". "),
        cut.rfind("\n"),
    )

    if i > limit * 0.5:
        cut = cut[: i + 1]
    else:
        cut = cut.rsplit(" ", 1)[0]

    return cut.rstrip() + " " + clipped_label


def _readable(text: str) -> str:
    """
    Make stored text easier to display.

    This function only changes presentation:
    - escaped \\n -> real newline
    - markdown-like headings -> separate lines
    - inline numbered items -> separate lines
    """

    if not text:
        return ""

    text = text.replace("\\r\\n", "\n")
    text = text.replace("\\n", "\n")
    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")

    text = _SUBHEADING.sub(
        r"\n\n\1",
        text,
    )

    if re.search(r"(?:^|\s)1\.\s", text):
        text = _INLINE_ITEM.sub("\n", text)

    return text.strip()


def _clean_answer_text(text: str) -> str:
    """
    Final light cleanup.

    IMPORTANT:
    This intentionally does NOT rewrite factual content.
    """

    if not text:
        return ""

    text = _readable(text)

    # Avoid excessive blank lines.
    text = re.sub(
        r"\n{3,}",
        "\n\n",
        text,
    )

    return text.strip()


# ---------------------------------------------------------------------
# Language handling
# ---------------------------------------------------------------------

_LABELS = {
    "bn": {
        "primary_intro": "**আপনার প্রশ্নের সবচেয়ে কাছের তথ্য:**",
        "more": "**আরও সংশ্লিষ্ট তথ্য:**",
        "which_service": (
            "আপনার প্রশ্ন থেকে বুঝতে পারিনি আপনি কোন সরকারি সেবা সম্পর্কে "
            "জানতে চান। দয়া করে একটি প্রশ্নে একটি সেবার নাম উল্লেখ করে "
            "প্রশ্ন করুন। আমি এই সেবাগুলো সম্পর্কে তথ্য দিতে পারি: "
        ),
        "stale": "⚠️ এই তথ্যটি পুরনো হতে পারে।",
        "date": "তথ্যের তারিখ:",
        "other_lang_only": "(এই তথ্যটি শুধু ইংরেজিতে আছে)",
        "clipped": "... (পুরো তথ্যের জন্য সূত্র দেখুন)",
        "no_info": (
            "দুঃখিত, এই প্রশ্নের নির্ভরযোগ্য উত্তর দেওয়ার মতো তথ্য "
            "আমাদের কাছে পাওয়া যায়নি। প্রশ্নে সেবার নাম ও বিষয় "
            "(যেমন ফি, প্রক্রিয়া, কাগজপত্র) উল্লেখ করে আবার চেষ্টা করুন, "
            "অথবা সংশ্লিষ্ট অফিসের সাথে যোগাযোগ করুন।"
        ),
        "note_label": "**মনে রাখবেন:**",
        "no_topic": (
            "আপনার প্রশ্ন সম্ভবত {topic} সম্পর্কে, কিন্তু এই বিষয়ে "
            "আলাদা কোনো তথ্য পাওয়া যায়নি। উপরের তথ্যে থাকলে দেখুন; "
            "না থাকলে সংশ্লিষ্ট অফিস বা অফিসিয়াল ওয়েবসাইটে যাচাই করুন।"
        ),
        "related": "**সম্পর্কিত তথ্য:**",
        "source": "**সূত্র:**",
    },

    "en": {
        "primary_intro": "**Closest information to your question:**",
        "more": "**Other related information:**",
        "which_service": (
            "I couldn't tell which government service your question is "
            "about. Please ask about one service per question. I can give "
            "information on: "
        ),
        "stale": "⚠️ This information may be outdated.",
        "date": "Date of this information:",
        "other_lang_only": "(this information is only available in Bangla)",
        "clipped": "... (see the source for the full text)",
        "no_info": (
            "I don't have reliable enough information for this question. "
            "Try again naming the service and topic (e.g. fee, process, "
            "documents), or contact the relevant office."
        ),
        "note_label": "**Note:**",
        "no_topic": (
            "Your question looks like it's about {topic}, but no separate "
            "record on that was found. Check the information above, or "
            "verify with the relevant office or website."
        ),
        "related": "**Related information:**",
        "source": "**Source:**",
    },
}


# ---------------------------------------------------------------------
# Government service list
# ---------------------------------------------------------------------

_SERVICE_LIST_BN = (
    "ড্রাইভিং লাইসেন্স, এনআইডি, ই-পাসপোর্ট, অনলাইন জিডি, "
    "ই-রিটার্ন (আয়কর), ভূমি উন্নয়ন কর, শিক্ষা সনদ সংশোধন"
)

_SERVICE_LIST_EN = (
    "driving license, NID, e-Passport, online GD, "
    "e-Return (income tax), land development tax, "
    "education certificate correction"
)


# ---------------------------------------------------------------------
# Topic names
# ---------------------------------------------------------------------

_TOPIC_NAME = {
    "bn": {
        "fees": "ফি",
        "documents": "প্রয়োজনীয় কাগজপত্র",
        "eligibility": "যোগ্যতা",
        "processing_time": "সময়",
        "contact": "যোগাযোগের তথ্য",
        "status": "আবেদনের অবস্থা",
        "reissue": "পুনরায় ইস্যু/হারানো কার্ড",
        "account": "অ্যাকাউন্ট/পাসওয়ার্ড",
    },

    "en": {
        "fees": "the fee",
        "documents": "required documents",
        "eligibility": "eligibility",
        "processing_time": "processing time",
        "contact": "contact information",
        "status": "application status",
        "reissue": "lost/reissued card",
        "account": "account/password",
    },
}


_INTENT_TOPICS = {
    "fees": {"fees"},
    "overview": {"overview"},
    "documents": {"documents"},
    "eligibility": {"eligibility"},
    "processing_time": {"processing_time"},
    "contact": {"contact"},
    "status": {"status"},
    "reissue": {"reissue"},
    "account": {"account"},
    "collection": {"collection"},
}


# ---------------------------------------------------------------------
# Correction entity -> dataset subtopic mapping
# ---------------------------------------------------------------------

_ENTITY_TO_DOC_SUBTOPIC = {
    "father_name": "father_name",
    "mother_name": "mother_name",
    "both_parents_name": "both_parents_name",
    "name": "name",
    "date_of_birth": "date_of_birth",
    "address": "address",
}


_ENTITY_TO_FEE_SUBTOPIC = {
    "father_name": "name_dob",
    "mother_name": "name_dob",
    "both_parents_name": "name_dob",
    "name": "name_dob",
    "date_of_birth": "name_dob",
    "address": "address_other",
}


def _entity_subtopic(intent, correction_entity):
    """
    Map a detected correction entity to the corresponding dataset
    subtopic.
    """

    if not correction_entity:
        return None

    mapping = (
        _ENTITY_TO_FEE_SUBTOPIC
        if intent == "fees"
        else _ENTITY_TO_DOC_SUBTOPIC
    )

    return mapping.get(correction_entity)


# ---------------------------------------------------------------------
# Category detection
# ---------------------------------------------------------------------

_WORD = re.compile(
    r"[\w\u0980-\u09FF]+"
)


_STOPWORDS_BN = {
    "কি",
    "কী",
    "করব",
    "করতে",
    "লাগে",
    "হলে",
    "জন্য",
    "আমার",
    "আমি",
    "কিভাবে",
    "কীভাবে",
    "কত",
    "কতদিন",
    "যায়",
    "হয়",
    "কোন",
    "কোনো",
    "কাছে",
    "এই",
    "একটি",
}


_STOPWORDS_EN = {
    "i",
    "my",
    "me",
    "what",
    "should",
    "do",
    "is",
    "the",
    "a",
    "an",
    "to",
    "if",
    "and",
    "or",
    "of",
    "for",
    "in",
    "on",
    "it",
    "be",
    "will",
    "can",
    "how",
    "when",
    "where",
    "was",
    "were",
    "am",
    "are",
    "this",
    "that",
    "your",
    "you",
}


_STOPWORDS = _STOPWORDS_BN | _STOPWORDS_EN


_BN_LEADING_BOUNDARY = r"(?<![\u0980-\u09FF])"


_ITEM_CATEGORIES = {
    "psc": re.compile(
        _BN_LEADING_BOUNDARY + r"পিএসসি|\bpsc\b",
        re.IGNORECASE,
    ),

    "jsc": re.compile(
        _BN_LEADING_BOUNDARY + r"জেএসসি|\bjsc\b|\bjdc\b",
        re.IGNORECASE,
    ),

    "ssc": re.compile(
        _BN_LEADING_BOUNDARY + r"(?:এসএসসি|দাখিল)|\bssc\b|\bdakhil\b",
        re.IGNORECASE,
    ),

    "hsc": re.compile(
        _BN_LEADING_BOUNDARY + r"(?:এইচএসসি|আলিম)|\bhsc\b|\balim\b",
        re.IGNORECASE,
    ),

    "vehicle": re.compile(
        _BN_LEADING_BOUNDARY
        + r"(?:গাড়ি|মোটরসাইকেল|মোটরবাইক|বাইক|রিকশা|ট্রাক|বাস|সিএনজি)"
        r"|\bcar\b|\bbike\b|\bmotorcycle\b|\bvehicle\b|\btruck\b"
        r"|\bbus\b|\bcng\b",
        re.IGNORECASE,
    ),

    "electronics": re.compile(
        _BN_LEADING_BOUNDARY
        + r"(?:ফোন|মোবাইল|ল্যাপটপ|কম্পিউটার|ট্যাব|ক্যামেরা)"
        r"|\bphone\b|\bmobile\b|\blaptop\b|\bcomputer\b|\btablet\b"
        r"|\bcamera\b",
        re.IGNORECASE,
    ),

    "valuables": re.compile(
        _BN_LEADING_BOUNDARY
        + r"(?:গয়না|জুয়েলারি|সোনা|টাকা|মানিব্যাগ)"
        r"|\bgold\b|\bjewell?ery\b|\bmoney\b|\bcash\b|\bwallet\b|\bpurse\b",
        re.IGNORECASE,
    ),

    "documents": re.compile(
        _BN_LEADING_BOUNDARY
        + r"(?:সার্টিফিকেট|ডকুমেন্ট|কাগজপত্র)"
        r"|\bcertificate\b|\bdocuments?\b|\bpapers\b",
        re.IGNORECASE,
    ),
}


# Certificate/exam "level" categories. These are a subset of
# _ITEM_CATEGORIES. When a query names exactly one level (e.g. "SSC"),
# a candidate record whose heading ALSO names a different level (e.g.
# a record that compares SSC against HSC) is a cross-level record,
# not a clean single-level match -- even though it still contains the
# asked-about level keyword. _overlap_score penalizes that extra,
# unasked-for level so a clean single-level record is not tied/beaten
# by a cross-level "mismatch" record that happens to have more raw
# word overlap.
_LEVEL_CATEGORIES = {"psc", "jsc", "ssc", "hsc"}


_FIELD_CATEGORIES = {
    "father_name": re.compile(
        _BN_LEADING_BOUNDARY + r"(?:বাবা(?:র)?|পিতা(?:র)?)"
        r"|\bbaba(?:r)?\b|\bfather'?s?\b",
        re.IGNORECASE,
    ),

    "mother_name": re.compile(
        _BN_LEADING_BOUNDARY + r"(?:মা(?:য়ের|র)?|মাতা(?:র)?)"
        r"|\bma+(?:yer|r)?\b|\bmother'?s?\b",
        re.IGNORECASE,
    ),

    "date_of_birth": re.compile(
        _BN_LEADING_BOUNDARY + r"(?:জন্ম\s*তারিখ|জন্মতারিখ)"
        r"|\bdob\b|\bdate\s+of\s+birth\b"
        r"|\bbirth\s*date\b",
        re.IGNORECASE,
    ),

    "own_name": re.compile(
        _BN_LEADING_BOUNDARY + r"নাম|\bname\b|\bnaam\b",
        re.IGNORECASE,
    ),
}


def _detect_item_categories(text: str) -> set[str]:
    """
    Detect important item/entity categories from the raw query.
    """

    if not text:
        return set()

    found = {
        cat
        for cat, pattern in _ITEM_CATEGORIES.items()
        if pattern.search(text)
    }

    field_found = {
        cat
        for cat, pattern in _FIELD_CATEGORIES.items()
        if pattern.search(text)
        and cat != "own_name"
    }

    if (
        not field_found
        and _FIELD_CATEGORIES["own_name"].search(text)
    ):
        field_found.add("own_name")

    return found | field_found


def _detect_item_category(text: str) -> str | None:
    """
    Return one detected category.

    Kept for compatibility with any existing imports/callers.
    """

    cats = _detect_item_categories(text)

    return next(iter(cats), None)


# ---------------------------------------------------------------------
# Retrieval preference
# ---------------------------------------------------------------------

def _overlap_score(
    query_tokens,
    chunk,
    language,
    query_categories=None,
):
    """
    Lightweight deterministic score used only to order already retrieved
    evidence. It does NOT perform a new semantic search.
    """

    heading = _heading(
        chunk,
        language,
    ).lower()

    heading_tokens = (
        set(_WORD.findall(heading))
        - _STOPWORDS
    )

    score = len(
        query_tokens & heading_tokens
    )

    if query_categories:
        heading_categories = _detect_item_categories(
            heading
        )

        shared = (
            query_categories
            & heading_categories
        )

        score += 3 * len(shared)

        # Penalize any category the candidate heading introduces that
        # the query itself did not ask about (a different level, a
        # different family member, a different item type, etc). This
        # is what stops a broader/cross-category record from tying
        # with -- or beating on raw word overlap -- a record that
        # matches the query's categories exactly. It also means a
        # fully generic question (no specific level/field mentioned)
        # prefers an equally generic record over one that commits to
        # an unasked-for specific level or field.
        extra = (
            heading_categories
            - query_categories
        )

        # v2 fix: a chunk explicitly flagged is_general_overview answers
        # EVERY field/detail for its topic, so its own heading text
        # understandably names specific fields (e.g. "a name or
        # details"). That should not count against it as an
        # "unasked-for" category when the query itself names no
        # specific field -- that is exactly when a general overview
        # answer should win. Only FIELD categories are exempted here;
        # LEVEL categories (SSC vs HSC, etc) are untouched, so a
        # general overview answer for the wrong exam level is still
        # correctly penalized.
        if chunk.get("is_general_overview"):
            extra = extra - set(_FIELD_CATEGORIES.keys())

        score -= 4 * len(extra)

    return score


_LEVEL_DISPLAY = {
    "bn": {
        "psc": "পিএসসি",
        "jsc": "জেএসসি",
        "ssc": "এসএসসি",
        "hsc": "এইচএসসি",
    },
    "en": {
        "psc": "PSC",
        "jsc": "JSC",
        "ssc": "SSC",
        "hsc": "HSC",
    },
}


_FIELD_MENU_HEADER = {
    "bn": "আপনার {level} সার্টিফিকেটে ঠিক কোন তথ্যটি ভুল, তা নির্দিষ্ট করে আবার জিজ্ঞাসা করুন:",
    "en": "Please tell me specifically what is wrong on your {level} certificate, and ask again naming it:",
}


_FIELD_MENU_ITEMS = {
    "bn": [
        "নিজের নাম ভুল বা বানান ভুল",
        "বাবার নাম ভুল",
        "মায়ের নাম ভুল",
        "জন্মতারিখ ভুল",
        "রোল নম্বর, রেজিস্ট্রেশন নম্বর বা পরীক্ষার সাল ভুল",
        "সম্পূর্ণ সংশোধন প্রক্রিয়া জানতে চাই",
        "সংশোধনের জন্য কী কী ডকুমেন্ট/কাগজপত্র প্রয়োজন তা জানতে চাই",
        "সংশোধনের ফি কত তা জানতে চাই",
        "সার্টিফিকেট উত্তোলনের ফি কত এবং কীভাবে সংগ্রহ করব তা জানতে চাই",
    ],
    "en": [
        "Your own name is misspelled or wrong",
        "Your father's name is incorrect",
        "Your mother's name is incorrect",
        "Your date of birth is incorrect",
        "Your roll number, registration number, or exam year is incorrect",
        "I want the complete correction process",
        "I want to know the documents needed for correction",
        "I want to know the fee for correction",
        "I want to know the certificate collection fee and how to collect it",
    ],
}


_GENERIC_FIELD_MENU_HEADER = {
    "bn": "আপনার সার্টিফিকেট/সনদে ঠিক কোন তথ্যটি ভুল, তা নির্দিষ্ট করে আবার জিজ্ঞাসা করুন:",
    "en": "Please tell me specifically what is wrong on your certificate, and ask again naming it:",
}


def _format_field_menu(level, language):
    """
    Build the short "which field is wrong?" menu shown for an
    ambiguous certificate-correction question.

    v2: level may be None when the query named no specific exam
    level (PSC/JSC/SSC/HSC) at all -- a fully generic "I want to
    correct my certificate" question. A separate, level-free header
    (_GENERIC_FIELD_MENU_HEADER) is used in that case instead of the
    {level}-substituted template, which already ends in the word
    "certificate" -- reusing it with a generic "certificate"
    placeholder would read "your certificate certificate".
    """

    key = "bn" if language == "bn" else "en"

    if level is None:
        header = _GENERIC_FIELD_MENU_HEADER[key]
    else:
        level_name = _LEVEL_DISPLAY[key].get(
            level,
            level.upper(),
        )

        header = _FIELD_MENU_HEADER[key].format(
            level=level_name
        )

    bullets = (chr(10) + chr(10)).join(
        f"• {item}"
        for item in _FIELD_MENU_ITEMS[key]
    )

    return header + (chr(10) + chr(10)) + bullets


# v2: an explicit mention of "process"/"procedure"/"steps" (or the
# Bangla equivalents) means the user IS asking a specific question --
# give them the real answer (retrieval, possibly abstaining) instead
# of the menu, even though intent detection currently classifies this
# as the generic "overview" intent, same bucket as a query with no
# signal at all. Only a query with NEITHER a specific field NOR an
# explicit ask like this is truly ambiguous.
# "য়" below is "য" (ya) + "়" (nukta) matched either as the single
# precomposed codepoint U+09DF or as that decomposed two-codepoint
# sequence -- both render identically as "য়" but don't byte-match each
# other, and this codebase has been observed using both forms in
# different places (see this fix's own investigation notes).
_BN_YYA = "(?:য়|য়)"
_EXPLICIT_PROCESS_PATTERN = re.compile(
    r"\bprocess\b|\bprocedure\b|\bsteps?\b"
    r"|প্রক্রি" + _BN_YYA + r"া|পদ্ধতি|ধাপ",
    re.IGNORECASE,
)

# v2: queries with these intents are still "generic" for menu
# purposes -- they say *something* about correction/overview but,
# unlike "documents" or "fees" (which already have their own
# specific intents and are answered directly), don't pin down what's
# actually wrong.
_GENERIC_CORRECTION_INTENTS = {None, "", "overview", "correction"}


def _is_ambiguous_correction_query(query_analysis):
    """
    True when the query is about certificate correction but doesn't
    name a specific field (own/father's/mother's name, date of
    birth) and doesn't explicitly ask for the process -- i.e. we
    genuinely don't know what's wrong on the certificate. This
    covers two cases:
      - a level is named (PSC/JSC/SSC/HSC) with no field and no
        specific intent -- e.g. "my SSC certificate has an error"
      - no level is named at all, and the query is only broadly
        about certificate correction with no other signal -- e.g.
        "correct my certificate"
    An explicit "process"/"procedure"/"steps" ask (or, separately, an
    explicit documents/fee ask, already covered by the intent check
    above) bypasses the menu even with no level named, since the
    user has already told us what they want.
    """

    if query_analysis.likely_services != ["education_certificate_correction"]:
        return False

    if query_analysis.intent not in _GENERIC_CORRECTION_INTENTS:
        return False

    raw_query = query_analysis.raw_query or ""

    if _EXPLICIT_PROCESS_PATTERN.search(raw_query):
        return False

    cats = _detect_item_categories(raw_query)

    level_cats = cats & _LEVEL_CATEGORIES
    field_cats = cats & set(_FIELD_CATEGORIES.keys())

    return len(level_cats) <= 1 and not field_cats


_DRIVING_LICENSE_MENU_HEADER = {
    "bn": "আপনি ড্রাইভিং লাইসেন্স সম্পর্কে ঠিক কোন বিষয়ে জানতে চান, তা নির্দিষ্ট করে আবার জিজ্ঞাসা করুন:",
    "en": "Please specify which driving license topic you'd like to know about, and ask again:",
}


_DRIVING_LICENSE_MENU_ITEMS = {
    "bn": [
        "ড্রাইভিং লাইসেন্স করার সম্পূর্ণ প্রক্রিয়া জানতে চাই",
        "ড্রাইভিং লাইসেন্সের লার্নার আবেদন প্রক্রিয়া জানতে চাই",
        "ড্রাইভিং লাইসেন্সের যোগ্যতা ও বয়সের শর্ত জানতে চাই",
        "ড্রাইভিং লাইসেন্সের জন্য কি কি কাগজপত্র লাগবে জানতে চাই",
        "ড্রাইভিং লাইসেন্সের ফি কত জানতে চাই",
        "ড্রাইভিং লাইসেন্স পেতে কতদিন সময় লাগে জানতে চাই",
        "ড্রাইভিং লাইসেন্সের টেস্ট/পরীক্ষা সম্পর্কে জানতে চাই",
        "ড্রাইভিং লাইসেন্স নবায়ন প্রক্রিয়া জানতে চাই",
        "ড্রাইভিং লাইসেন্স হারিয়ে গেলে/ক্ষতিগ্রস্ত হলে কী করব জানতে চাই",
        "ড্রাইভিং লাইসেন্সের আবেদনের অবস্থা/স্ট্যাটাস জানতে চাই",
        "ড্রাইভিং লাইসেন্সের ক্যাটাগরি/ধরন (মোটরসাইকেল, হালকা যান, ভারী যান) সম্পর্কে জানতে চাই",
        "পেশাদার (প্রফেশনাল) ও অপেশাদার ড্রাইভিং লাইসেন্সের পার্থক্য জানতে চাই",
        "ড্রাইভিং লাইসেন্সের জন্য আমি আগেই আবেদন করেছি, এখন দ্রুত/তাড়াতাড়ি পরীক্ষা দিতে চাই — কী করব জানতে চাই",
        "ড্রাইভিং লাইসেন্স পরীক্ষার তারিখ কীভাবে পরিবর্তন/রিশিডিউল করা যায় জানতে চাই",
        "ড্রাইভিং লাইসেন্সে নাম পরিবর্তন/সংশোধন কীভাবে করব জানতে চাই",
        "ড্রাইভিং লাইসেন্সের তথ্য/ঠিকানা আপডেট কীভাবে করব জানতে চাই",
    ],
    "en": [
        "I want to know the complete process for getting a driving license",
        "I want to know the driving license learner application process",
        "I want to know the driving license eligibility and age requirements",
        "I want to know what documents are needed for a driving license",
        "I want to know the driving license fee",
        "I want to know how long it takes to get a driving license",
        "I want to know about the driving license test/exam",
        "I want to know the driving license renewal process",
        "I want to know what to do if my driving license is lost or damaged",
        "I want to know how to check my driving license application status",
        "I want to know the driving license categories (motorcycle, light vehicle, heavy vehicle)",
        "I want to know the difference between professional and non-professional driving licenses",
        "I have already applied for a driving license, but I want to take the driving test sooner -- what should I do?",
        "I want to know how to change or reschedule my driving test exam date",
        "I want to know how to change or correct my name on my driving license",
        "I want to know how to update my information or address on my driving license",
    ],
}


def _format_driving_license_menu(language):
    """
    Build the "which driving-license topic?" menu shown for an
    ambiguous driving-license question. Mirrors _format_field_menu's
    shape but needs no {level} substitution, since driving licenses
    have no PSC/JSC/SSC/HSC-style levels.
    """

    key = "bn" if language == "bn" else "en"

    header = _DRIVING_LICENSE_MENU_HEADER[key]

    bullets = (chr(10) + chr(10)).join(
        f"\u2022 {item}"
        for item in _DRIVING_LICENSE_MENU_ITEMS[key]
    )

    return header + (chr(10) + chr(10)) + bullets


# v1: one regex per menu sub-topic, reused from the coverage check
# that confirmed real KB content for 13 of these 16 topics (the
# remaining 3 -- category/type, expediting the exam, and name change
# -- were added as new KB records alongside this mechanism). A query
# is only truly ambiguous for driving_license if it matches NONE of
# these -- i.e. names no specific sub-topic at all, same philosophy
# as _is_ambiguous_correction_query for certificates.
_DRIVING_LICENSE_TOPIC_PATTERNS = {
    "process": re.compile(
        r"\bprocess\b|\bprocedure\b|\bsteps?\b|প্রক্রি" + _BN_YYA + r"া|ধাপ|সম্পূর্ণ",
        re.IGNORECASE,
    ),
    "learner": re.compile(r"লার্নার|learner", re.IGNORECASE),
    "eligibility": re.compile(
        r"যোগ্যতা|বয়স|eligib|\bage\b", re.IGNORECASE
    ),
    "documents": re.compile(r"কাগজপত্র|document", re.IGNORECASE),
    "fee": re.compile(r"(?:^|\s)ফি(?:\s|$|[।,.?!])|\bfee\b", re.IGNORECASE),
    "time": re.compile(
        r"কতদিন|কত\s*সময়|how long|processing time", re.IGNORECASE
    ),
    "test": re.compile(
        r"টেস্ট|পরীক্ষা|\btest\b|\bexam\b", re.IGNORECASE
    ),
    "renewal": re.compile(r"নবায়ন|renew", re.IGNORECASE),
    "lost": re.compile(
        r"হারি|ক্ষতিগ্রস্ত|lost|damaged", re.IGNORECASE
    ),
    "status": re.compile(
        r"স্ট্যাটাস|অবস্থা|status", re.IGNORECASE
    ),
    "category": re.compile(
        r"ক্যাটাগরি|ধরন|category|motorcycle|মোটরসাইকেল|হালকা|ভারী"
        r"|heavy vehicle|light vehicle",
        re.IGNORECASE,
    ),
    "professional": re.compile(
        r"পেশাদার|professional|অপেশাদার|non-professional",
        re.IGNORECASE,
    ),
    "expedite": re.compile(
        r"দ্রুত|তাড়াতাড়ি|sooner|expedite", re.IGNORECASE
    ),
    "reschedule": re.compile(
        r"রিশিডিউল|তারিখ পরিবর্তন|reschedule", re.IGNORECASE
    ),
    "name_change": re.compile(
        r"নাম পরিবর্তন|নাম সংশোধন|name change|correct.{0,10}name",
        re.IGNORECASE,
    ),
    "address_update": re.compile(
        r"ঠিকানা|তথ্য আপডেট|address update|update.{0,10}information",
        re.IGNORECASE,
    ),
}


def _is_ambiguous_driving_license_query(query_analysis):
    """
    True when the query is about driving_license but names no
    specific sub-topic at all (none of _DRIVING_LICENSE_TOPIC_PATTERNS
    match) -- e.g. a bare "driving license korte chai" with no
    further signal. Mirrors _is_ambiguous_correction_query's
    philosophy: only show the menu when we genuinely don't know what
    the user is asking about.
    """

    if query_analysis.likely_services != ["driving_license"]:
        return False

    raw_query = query_analysis.raw_query or ""

    for pattern in _DRIVING_LICENSE_TOPIC_PATTERNS.values():
        if pattern.search(raw_query):
            return False

    return True


# v1: these 3 sub-topics had no reliable existing KB coverage
# (confirmed by direct content audit) and, during testing, the
# shared retrieval/rerank pipeline cross-matched the new curated
# chunks with each other and with the generic overview chunk via
# lexical overlap. Returning the curated text directly here --
# the same technique already used for the certificate-correction
# menu -- sidesteps that ranking issue for just these 3 items
# without touching the shared retrieval/rerank code used by all
# 9 services.
_DRIVING_LICENSE_PATTERN_PRIORITY = [
    # Narrow / distinctive topics first -- these have rare, specific
    # trigger words and should win over generic catch-all patterns.
    "expedite",
    "reschedule",
    "name_change",
    "address_update",
    "lost",
    "status",
    "category",
    "professional",
    "renewal",
    "learner",
    "eligibility",
    "documents",
    "fee",
    # Generic / broad topics last -- these match on common words like
    # "পরীক্ষা" (exam) or "প্রক্রিয়া" (process) that show up incidentally
    # across many other topics' phrasing, so they should only "win" when
    # nothing more specific matched first.
    "time",
    "test",
    "process",
]

assert set(_DRIVING_LICENSE_PATTERN_PRIORITY) == set(_DRIVING_LICENSE_TOPIC_PATTERNS), (
    "_DRIVING_LICENSE_PATTERN_PRIORITY must list exactly the same keys as "
    "_DRIVING_LICENSE_TOPIC_PATTERNS (one entry each, no more, no less)."
)


_DRIVING_LICENSE_GAP_ANSWERS = {
    "process": {
        "bn": (
            "**ড্রাইভিং লাইসেন্স পাওয়ার সম্পূর্ণ প্রক্রিয়া**\n\n"
            "বাংলাদেশে বৈধভাবে মোটরযান চালানোর জন্য বাংলাদেশ সড়ক পরিবহন কর্তৃপক্ষ (BRTA) "
            "থেকে ড্রাইভিং লাইসেন্স নিতে হয়। পুরো প্রক্রিয়াটি সাধারণত কয়েকটি ধাপে সম্পন্ন হয়:\n"
            "১. যোগ্যতা যাচাই -- অপেশাদার লাইসেন্সের জন্য ন্যূনতম বয়স ১৮ বছর, পেশাদার লাইসেন্সের "
            "জন্য ২১ বছর; কমপক্ষে অষ্টম শ্রেণি বা সমমান পাস এবং শারীরিক ও মানসিকভাবে সক্ষম হতে হবে।\n"
            "২. BRTA Service Portal (bsp.brta.gov.bd)-এ নিবন্ধন করে অ্যাকাউন্ট তৈরি করুন এবং "
            "Login করুন।\n"
            "৩. Learner Driving License-এর আবেদন করুন -- ব্যক্তিগত তথ্য পূরণ, গাড়ির ক্যাটাগরি "
            "নির্বাচন, কাগজপত্র আপলোড এবং ফি পরিশোধ করে আবেদন জমা দিন।\n"
            "৪. লার্নার লাইসেন্স পাওয়ার পর সাধারণত ২-৩ মাস ড্রাইভিং প্রশিক্ষণ নিন।\n"
            "৫. নির্ধারিত দিনে BRTA পরীক্ষাকেন্দ্রে লিখিত, মৌখিক ও ব্যবহারিক -- এই তিন ধরনের "
            "পরীক্ষায় অংশ নিন।\n"
            "৬. তিনটি পরীক্ষায় উত্তীর্ণ হলে স্মার্টকার্ড ড্রাইভিং লাইসেন্সের জন্য পরবর্তী আবেদন ও "
            "ফি পরিশোধ করুন।\n"
            "৭. BRTA নির্ধারিত অফিসে গিয়ে ডিজিটাল ছবি, স্বাক্ষর ও আঙুলের ছাপ দিন।\n"
            "৮. লাইসেন্স প্রস্তুত হলে SMS-এর মাধ্যমে জানানো হবে; প্রযোজ্য ক্ষেত্রে ই-ড্রাইভিং "
            "লাইসেন্স এবং ডাকযোগে স্মার্টকার্ড পাওয়া যায়।"
        ),
        "en": (
            "**Complete Process for Getting a Driving License**\n\n"
            "To legally drive a motor vehicle in Bangladesh, you need a driving license from "
            "the Bangladesh Road Transport Authority (BRTA). The complete process usually "
            "involves these steps:\n"
            "1. Check eligibility -- minimum age 18 for non-professional, 21 for professional; "
            "at least Class Eight (or equivalent) education, and physical/mental fitness.\n"
            "2. Register and log in on the BRTA Service Portal (bsp.brta.gov.bd).\n"
            "3. Apply for a Learner Driving License -- fill in your details, select the vehicle "
            "category, upload documents, and pay the fee.\n"
            "4. After receiving the learner license, complete driving training, usually 2-3 "
            "months.\n"
            "5. Attend the written, oral, and practical driving tests at the assigned BRTA "
            "exam center.\n"
            "6. After passing all three, apply for the Smart Card license and pay the "
            "applicable fee.\n"
            "7. Visit the designated BRTA office for photograph, signature, and fingerprint "
            "biometrics.\n"
            "8. You'll be notified by SMS once the license is ready; e-driving license and "
            "postal smart-card delivery are available where applicable."
        ),
    },
    "learner": {
        "bn": (
            "**লার্নার ড্রাইভিং লাইসেন্স আবেদন প্রক্রিয়া**\n\n"
            "লার্নার ড্রাইভিং লাইসেন্স হলো মূল ড্রাইভিং লাইসেন্স পাওয়ার আগের শিক্ষানবিশ "
            "অনুমতিপত্র, যা দিয়ে নির্ধারিত নিয়মে গাড়ি চালানোর প্রশিক্ষণ নেওয়া যায়। আবেদনের নিয়ম:\n"
            "১. bsp.brta.gov.bd-এ প্রবেশ করে নিজের অ্যাকাউন্টে Login করুন।\n"
            "২. Learner Driving License আবেদন অপশন নির্বাচন করে ব্যক্তিগত তথ্য ও NID অনুযায়ী "
            "তথ্য দিন।\n"
            "৩. মোটরযানের ক্যাটাগরি নির্বাচন করুন।\n"
            "৪. ছবি, মেডিকেল সার্টিফিকেট, NID এবং শিক্ষাগত যোগ্যতার প্রমাণপত্র আপলোড করুন "
            "(বর্তমান ও NID-এর ঠিকানা আলাদা হলে ঠিকানার প্রমাণপত্রও যুক্ত করুন)।\n"
            "৫. নির্ধারিত আবেদন ফি পরিশোধ করে আবেদন জমা দিন এবং আবেদনপত্র ও রসিদ সংরক্ষণ করুন।\n"
            "লার্নার লাইসেন্সের প্রকাশিত ফি: এক ক্যাটাগরির জন্য ৫১৮ টাকা, দুটি ক্যাটাগরির জন্য "
            "৭৪৮ টাকা (অনলাইন পেমেন্ট গেটওয়ের অতিরিক্ত চার্জ প্রযোজ্য হতে পারে -- ফি প্রদানের আগে "
            "BSP-তে প্রদর্শিত চূড়ান্ত পরিমাণ যাচাই করুন)।"
        ),
        "en": (
            "**Learner Driving License Application Process**\n\n"
            "A Learner Driving License is a preliminary permit that lets you receive driving "
            "training before getting a full license. Application procedure:\n"
            "1. Log in to the BRTA Service Portal (bsp.brta.gov.bd).\n"
            "2. Select the Learner Driving License application option and enter your "
            "personal/NID details.\n"
            "3. Select the required vehicle category.\n"
            "4. Upload your photo, medical certificate, NID, and education certificate (plus "
            "address proof if your current and NID addresses differ).\n"
            "5. Pay the application fee, submit, and keep the application and payment "
            "receipt.\n"
            "Published learner license fees: Tk. 518 for one category, Tk. 748 for two "
            "categories (subject to confirmation on the live BSP portal, plus any "
            "payment-gateway charges)."
        ),
    },
    "eligibility": {
        "bn": (
            "**ড্রাইভিং লাইসেন্সের যোগ্যতা ও বয়সের শর্ত**\n\n"
            "ড্রাইভিং লাইসেন্স পেতে নির্দিষ্ট বয়স, শিক্ষাগত যোগ্যতা এবং শারীরিক/মানসিক সক্ষমতার "
            "শর্ত পূরণ করতে হয়।\n"
            "অপেশাদার (Non-Professional): ন্যূনতম বয়স ১৮ বছর; অষ্টম শ্রেণি বা সমমান পাস; "
            "শারীরিক ও মানসিকভাবে সুস্থ হতে হবে; দক্ষতা পরীক্ষায় উত্তীর্ণ হতে হবে।\n"
            "পেশাদার (Professional): সড়ক পরিবহন আইন, ২০১৮-এর ধারা ৬ অনুযায়ী ন্যূনতম বয়স "
            "২১ বছর; অষ্টম শ্রেণি বা সমমান পাস; শারীরিক ও মানসিকভাবে সক্ষম হতে হবে; দক্ষতা "
            "পরীক্ষায় উত্তীর্ণ হতে হবে।\n"
            "পেশাদার লাইসেন্সের উচ্চতর ক্যাটাগরির শর্ত -- পেশাদার হালকা: ২১ বছর (প্রাথমিক "
            "পেশাদার লাইসেন্স প্রয়োজন); পেশাদার মধ্যম: ২৩ বছর (হালকা লাইসেন্সের ৩ বছরের "
            "অভিজ্ঞতা প্রয়োজন); পেশাদার ভারী: ২৬ বছর (মধ্যম লাইসেন্সের ৩ বছরের অভিজ্ঞতা প্রয়োজন)।\n"
            "**বিশেষ দ্রষ্টব্য:** BRTA-এর কিছু অনলাইন তথ্যে পেশাদার হালকা লাইসেন্সের বয়স ২০ বছর "
            "উল্লেখ থাকলেও, সড়ক পরিবহন আইন, ২০১৮-এর ধারা ৬ অনুযায়ী আইনি ন্যূনতম বয়স ২১ বছর -- "
            "তাই আইনের শর্তকেই অগ্রাধিকার দিতে হবে।"
        ),
        "en": (
            "**Driving License Eligibility and Age Requirements**\n\n"
            "Applicants must meet age, education, and physical/mental fitness requirements.\n"
            "Non-Professional: minimum age 18; at least Class Eight (or equivalent); "
            "physically/mentally fit; must pass the driving competency test.\n"
            "Professional: minimum age 21 under Section 6 of the Road Transport Act, 2018; at "
            "least Class Eight (or equivalent); physically/mentally fit; must pass the "
            "competency test.\n"
            "Higher professional categories: Professional Light -- age 21, requires an initial "
            "professional license; Professional Medium -- age 23, requires 3 years on a Light "
            "license; Professional Heavy -- age 26, requires 3 years on a Medium license.\n"
            "**Note:** some BRTA online material lists age 20 for Professional Light, but Section "
            "6 of the Road Transport Act, 2018 sets the legal minimum at 21 -- the law takes "
            "precedence."
        ),
    },
    "documents": {
        "bn": (
            "**ড্রাইভিং লাইসেন্সের জন্য প্রয়োজনীয় কাগজপত্র**\n\n"
            "ড্রাইভিং লাইসেন্সের আবেদনে কয়েক ধরনের কাগজপত্র প্রয়োজন হয়।\n"
            "লার্নার লাইসেন্সের জন্য: NID-এর স্ক্যান কপি; সাম্প্রতিক ছবি; নিবন্ধিত চিকিৎসকের "
            "মেডিকেল সার্টিফিকেট; অষ্টম শ্রেণি বা সমমানের শিক্ষাগত সনদ; বর্তমান ঠিকানার "
            "প্রমাণপত্র (NID-এর ঠিকানা আলাদা হলে); আবেদন ও ফি পরিশোধের রসিদ।\n"
            "স্মার্টকার্ড ড্রাইভিং লাইসেন্সের জন্য: নির্ধারিত আবেদনপত্র; লার্নার লাইসেন্স ও পরীক্ষায় "
            "উত্তীর্ণ হওয়ার তথ্য; NID-এর তথ্য; মেডিকেল সার্টিফিকেট (যেখানে প্রযোজ্য); ফি "
            "পরিশোধের রসিদ; পেশাদার লাইসেন্সের ক্ষেত্রে পুলিশি তদন্ত প্রতিবেদন; BRTA চাইলে "
            "অতিরিক্ত কাগজপত্র।\n"
            "**গুরুত্বপূর্ণ:** আপলোডের আগে সব ডকুমেন্ট পরিষ্কারভাবে স্ক্যান করুন এবং নাম, জন্মতারিখ ও "
            "NID নম্বরে কোনো অসামঞ্জস্য না থাকে তা নিশ্চিত করুন।"
        ),
        "en": (
            "**Documents Required for a Driving License**\n\n"
            "Applicants generally need:\n"
            "For a Learner License: NID scan copy; recent photograph; medical certificate from "
            "a registered doctor; education certificate (Class Eight or equivalent); proof of "
            "current address (if different from NID); application and payment receipt.\n"
            "For a Smart Card License: prescribed application form; learner license and "
            "test-pass details; NID information; medical certificate where applicable; payment "
            "receipt; police verification report for professional licenses; any additional "
            "documents BRTA requests.\n"
            "**Important:** scan all documents clearly, and make sure your name, date of birth, "
            "and NID number are consistent across everything you submit."
        ),
    },
    "fee": {
        "bn": (
            "**ড্রাইভিং লাইসেন্সের ফি**\n\n"
            "ড্রাইভিং লাইসেন্সের ফি নির্ভর করে লাইসেন্সের ধরন, ক্যাটাগরি এবং সেবার ওপর। "
            "BRTA-এর ২০২৬ সালে প্রকাশিত একটি সরকারি নির্দেশনা অনুযায়ী:\n"
            "• Learner License (১ ক্যাটাগরি): ৫১৮ টাকা\n"
            "• Learner License (২ ক্যাটাগরি): ৭৪৮ টাকা\n"
            "• অপেশাদার স্মার্টকার্ড লাইসেন্স: ৪,৪৯৭ টাকা\n"
            "• পেশাদার স্মার্টকার্ড লাইসেন্স: ২,৭৭২ টাকা\n"
            "• ডাকযোগে সরবরাহ: অতিরিক্ত ৬০ টাকা\n"
            "লাইসেন্সের মেয়াদ -- অপেশাদার: ১০ বছর; পেশাদার: ৫ বছর।\n"
            "ফি পরিশোধের মাধ্যম: Visa, MasterCard, Nexus, AMEX, bKash, Rocket, Nagad।\n"
            "**উল্লেখ্য:** এগুলো প্রকাশিত সরকারি ফি, চূড়ান্ত পরিমাণ হিসেবে নয় -- অনলাইন পেমেন্ট চার্জ "
            "ও ভবিষ্যৎ ফি পরিবর্তনের কারণে BSP পোর্টালে প্রদর্শিত পরিমাণই অনুসরণ করুন।"
        ),
        "en": (
            "**Driving License Fees**\n\n"
            "Driving license fees depend on license type, category, and service. A BRTA "
            "notice published in 2026 lists:\n"
            "• Learner License (1 category): Tk. 518\n"
            "• Learner License (2 categories): Tk. 748\n"
            "• Non-Professional Smart Card: Tk. 4,497\n"
            "• Professional Smart Card: Tk. 2,772\n"
            "• Postal delivery: additional Tk. 60\n"
            "Validity -- Non-Professional: 10 years; Professional: 5 years.\n"
            "Payment methods: Visa, MasterCard, Nexus, AMEX, bKash, Rocket, Nagad.\n"
            "**Note:** these are published government figures, not a guarantee for every case -- "
            "verify the final amount shown in the BSP portal before paying, as online payment "
            "charges and future fee changes may apply."
        ),
    },
    "time": {
        "bn": (
            "**ড্রাইভিং লাইসেন্স পেতে কত সময় লাগে**\n\n"
            "ড্রাইভিং লাইসেন্স পেতে একটি নির্দিষ্ট সময় সবার জন্য প্রযোজ্য নয় -- এটি আবেদন "
            "যাচাই, প্রশিক্ষণ, পরীক্ষার তারিখ, ফলাফল এবং স্মার্টকার্ড প্রিন্টিংয়ের ওপর নির্ভর করে।\n"
            "• Learner আবেদন যাচাই -- আবেদন ও অফিসের প্রক্রিয়ার ওপর নির্ভরশীল\n"
            "• ড্রাইভিং প্রশিক্ষণ -- সাধারণত ২-৩ মাস\n"
            "• পরীক্ষার জন্য অপেক্ষা -- BRTA-এর নির্ধারিত সময়সূচি অনুযায়ী\n"
            "• পরীক্ষার ফলাফল -- পরীক্ষার পর BRTA-এর প্রক্রিয়া অনুযায়ী\n"
            "• স্মার্টকার্ড প্রস্তুত -- প্রিন্টিং ও বিতরণ প্রক্রিয়ার ওপর নির্ভরশীল\n"
            "BRTA-এর একটি সরকারি নাগরিক সনদে ই-ড্রাইভিং লাইসেন্সের জন্য এক কার্যদিবস এবং "
            "ডাকযোগে স্মার্টকার্ড সরবরাহের জন্য ১৫-২০ কর্মদিবসের কথা বলা হয়েছে, তবে এটি "
            "নির্দিষ্ট সেবার শর্তসাপেক্ষ -- পুরো নতুন লাইসেন্স পাওয়ার সময় নয়। তাই সম্পূর্ণ "
            "প্রক্রিয়ার জন্য একটি নির্দিষ্ট দিন বা মাসের নিশ্চয়তা দেওয়া যায় না।"
        ),
        "en": (
            "**Time Required to Get a Driving License**\n\n"
            "There's no single fixed timeline -- it depends on application verification, "
            "training, exam scheduling, results, and smart card production.\n"
            "• Learner application verification -- depends on the application and office "
            "process\n"
            "• Driving training -- usually 2-3 months\n"
            "• Waiting for the exam -- per BRTA's schedule\n"
            "• Exam results -- per BRTA's process after the test\n"
            "• Smart card production -- depends on printing/delivery\n"
            "A BRTA citizen charter mentions one working day for the e-driving license and "
            "15-20 working days for postal smart-card delivery, but that applies to specific "
            "services, not the full new-license timeline. So no single guaranteed completion "
            "period exists for the whole process."
        ),
    },
    "test": {
        "bn": (
            "**ড্রাইভিং লাইসেন্সের পরীক্ষা (টেস্ট)**\n\n"
            "ড্রাইভিং লাইসেন্স পেতে BRTA-এর নির্ধারিত দক্ষতা যাচাই পরীক্ষায় অংশ নিতে হয়, যাতে "
            "সাধারণত তিনটি অংশ থাকে:\n"
            "১. লিখিত পরীক্ষা -- ট্রাফিক সিগন্যাল ও চিহ্ন, গাড়ি চালানোর নিরাপত্তা, ওভারটেকিংয়ের "
            "নিয়ম, গাড়ির ব্রেক/লাইট, দুর্ঘটনায় করণীয়, এবং ট্রাফিক আইন সম্পর্কে প্রশ্ন।\n"
            "২. মৌখিক পরীক্ষা -- পরীক্ষক বিভিন্ন প্রশ্নে ট্রাফিক আইন ও গাড়ি চালানোর জ্ঞান যাচাই "
            "করেন (যেমন: লাল বাতির অর্থ, জেব্রা ক্রসিং, সিটবেল্ট, অ্যাম্বুলেন্সকে রাস্তা দেওয়া)।\n"
            "৩. ব্যবহারিক পরীক্ষা -- গাড়ি স্টার্ট/থামানো, স্টিয়ারিং নিয়ন্ত্রণ, সামনে-পেছনে চালানো, "
            "পার্কিং, বাঁক নেওয়া এবং নিরাপদে ট্রাফিক নিয়ম মেনে চালানো।\n"
            "পরীক্ষার দিন সঙ্গে রাখুন: Learner License (মূল বা গ্রহণযোগ্য ডিজিটাল কপি), "
            "প্রয়োজনীয় পরিচয়পত্র, নির্দেশনায় চাওয়া অন্যান্য কাগজপত্র এবং লিখিত পরীক্ষার জন্য "
            "কলম। পরীক্ষার তারিখ, সময় ও কেন্দ্র BRTA থেকে জানানো হয়।"
        ),
        "en": (
            "**Driving License Test/Exam**\n\n"
            "Applicants must pass BRTA's driving competency test, which usually has three "
            "parts:\n"
            "1. Written test -- traffic signals/signs, road safety, overtaking rules, vehicle "
            "brakes/lights, accident response, and traffic laws.\n"
            "2. Oral test -- questions checking knowledge of traffic laws and road safety (e.g. "
            "meaning of a red light, why zebra crossings matter, seatbelts, giving way to "
            "ambulances).\n"
            "3. Practical test -- starting/stopping, steering control, forward/reverse "
            "driving, parking, turning, and following traffic rules safely.\n"
            "Bring on exam day: your Learner License (original or accepted digital copy), "
            "required ID, any other documents named in the exam notice, and a pen for the "
            "written test. The date, time, and center are communicated by BRTA."
        ),
    },
    "renewal": {
        "bn": (
            "**ড্রাইভিং লাইসেন্স নবায়ন প্রক্রিয়া**\n\n"
            "ড্রাইভিং লাইসেন্সের মেয়াদ শেষ হলে BRTA থেকে নবায়ন করতে হয়। নবায়নের নিয়ম:\n"
            "১. BRTA Service Portal-এ Login করুন।\n"
            "২. Driving License Renewal অপশন নির্বাচন করুন।\n"
            "৩. লাইসেন্স নম্বর ও প্রয়োজনীয় তথ্য দিন এবং কাগজপত্র আপলোড করুন।\n"
            "৪. নির্ধারিত নবায়ন ফি পরিশোধ করুন।\n"
            "৫. প্রয়োজন অনুযায়ী BRTA অফিসে গিয়ে বায়োমেট্রিক তথ্য দিন।\n"
            "৬. পেশাদার লাইসেন্সের ক্ষেত্রে পুনরায় ব্যবহারিক দক্ষতা পরীক্ষায় উত্তীর্ণ হতে হবে।\n"
            "৭. প্রক্রিয়া সম্পন্ন হলে নবায়নকৃত লাইসেন্স সংগ্রহ করুন।\n"
            "প্রয়োজনীয় কাগজপত্র: পুরোনো ড্রাইভিং লাইসেন্স, NID, মেডিকেল সার্টিফিকেট (যেখানে "
            "প্রয়োজন), ফি পরিশোধের রসিদ, নির্ধারিত আবেদনপত্র, এবং পেশাদার লাইসেন্সের ক্ষেত্রে "
            "প্রযোজ্য অতিরিক্ত কাগজপত্র।\n"
            "**গুরুত্বপূর্ণ:** মেয়াদ শেষ হওয়ার পর নবায়ন করলে বিলম্ব ফি বা জরিমানা প্রযোজ্য হতে পারে, "
            "যা বর্তমান সরকারি ফি-তালিকা অনুযায়ী নির্ধারিত হবে।"
        ),
        "en": (
            "**Driving License Renewal Process**\n\n"
            "A driving license must be renewed once it expires. Renewal procedure:\n"
            "1. Log in to the BRTA Service Portal.\n"
            "2. Select Driving License Renewal.\n"
            "3. Enter your license number/details and upload the required documents.\n"
            "4. Pay the applicable renewal fee.\n"
            "5. Visit the BRTA office for biometric verification, if required.\n"
            "6. Professional license holders must pass the practical competency test again.\n"
            "7. Collect the renewed license once processing is complete.\n"
            "Required documents: existing license, NID, medical certificate (where "
            "applicable), payment receipt, prescribed application form, and additional "
            "documents for professional licenses.\n"
            "**Important:** renewing after expiry may involve a late fee or penalty, based on the "
            "current fee schedule."
        ),
    },
    "lost": {
        "bn": (
            "**ড্রাইভিং লাইসেন্স হারিয়ে গেলে বা ক্ষতিগ্রস্ত হলে করণীয়**\n\n"
            "ড্রাইভিং লাইসেন্স হারিয়ে গেলে বা নষ্ট হয়ে গেলে BRTA-এর কাছে Duplicate Driving "
            "License-এর আবেদন করতে হয়।\n"
            "লাইসেন্স হারিয়ে গেলে: ১. নিকটস্থ থানায় গিয়ে সাধারণ ডায়েরি (GD) করুন। ২. GD-এর কপি "
            "সংগ্রহ করুন। ৩. প্রয়োজন অনুযায়ী ট্রাফিক ক্লিয়ারেন্স সংগ্রহ করুন। ৪. BRTA Service "
            "Portal বা সংশ্লিষ্ট সার্কেল অফিসে যোগাযোগ করে Duplicate Driving License-এর আবেদন "
            "করুন। ৫. কাগজপত্র জমা দিয়ে ফি পরিশোধ করুন। ৬. যাচাই শেষে ডুপ্লিকেট লাইসেন্স সংগ্রহ "
            "করুন।\n"
            "লাইসেন্স ক্ষতিগ্রস্ত হলে: ক্ষতিগ্রস্ত লাইসেন্সের অবশিষ্ট অংশ জমা দিন, নির্ধারিত "
            "আবেদনপত্র পূরণ করুন, পরিচয়পত্র দিন এবং ফি পরিশোধ করুন।\n"
            "প্রয়োজনীয় কাগজপত্র: নির্ধারিত আবেদনপত্র, NID-এর কপি, হারিয়ে গেলে GD কপি ও ট্রাফিক "
            "ক্লিয়ারেন্স, ক্ষতিগ্রস্ত হলে মূল লাইসেন্সের অবশিষ্ট অংশ, ফি প্রদানের রসিদ, এবং "
            "প্রয়োজনে ছবি।"
        ),
        "en": (
            "**If Your Driving License Is Lost or Damaged**\n\n"
            "If your license is lost or damaged, apply to BRTA for a Duplicate Driving "
            "License.\n"
            "If lost: 1. File a General Diary (GD) at the nearest police station. 2. Collect "
            "a copy of the GD. 3. Obtain traffic clearance if required. 4. Apply for a "
            "duplicate license via the BRTA portal or relevant circle office. 5. Submit "
            "documents and pay the fee. 6. Collect the duplicate license after "
            "verification.\n"
            "If damaged: submit the remaining portion of the original license, complete the "
            "prescribed form, provide ID, and pay the fee.\n"
            "Required documents: prescribed application form, NID copy, GD copy and traffic "
            "clearance (if lost), remaining portion of the original license (if damaged), "
            "payment receipt, and photo if needed."
        ),
    },
    "status": {
        "bn": (
            "**ড্রাইভিং লাইসেন্স আবেদনের অবস্থা (স্ট্যাটাস) যাচাই**\n\n"
            "ড্রাইভিং লাইসেন্সের আবেদনের বর্তমান অবস্থা BRTA Service Portal-এর মাধ্যমে যাচাই "
            "করা যায়।\n"
            "১. bsp.brta.gov.bd-এ প্রবেশ করুন।\n"
            "২. নিজের নিবন্ধিত অ্যাকাউন্টে Login করুন।\n"
            "৩. Dashboard বা সংশ্লিষ্ট আবেদন/লাইসেন্স সেকশনে যান।\n"
            "৪. Submitted Applications থেকে নিজের আবেদনটি খুঁজুন এবং বর্তমান অবস্থা দেখুন।\n"
            "**যা যাচাই করতে পারবেন:** আবেদন জমা হয়েছে কি না, যাচাইয়ের পর্যায়ে আছে কি না, পেমেন্ট "
            "সম্পন্ন হয়েছে কি না, পরীক্ষার নির্দেশনা দেওয়া হয়েছে কি না, বায়োমেট্রিক বাকি আছে কি "
            "না, এবং লাইসেন্স প্রস্তুত হয়েছে কি না।\n"
            "**স্ট্যাটাস আপডেট না হলে:** আবেদন নম্বর ও পেমেন্ট রসিদ সংরক্ষণ করুন, BSP অ্যাকাউন্টের "
            "তথ্য যাচাই করুন, সংশ্লিষ্ট BRTA সার্কেল অফিসে যোগাযোগ করুন, অথবা BRTA কল সেন্টার "
            "১৬৩০৭-এ যোগাযোগ করুন।"
        ),
        "en": (
            "**Checking Your Driving License Application Status**\n\n"
            "Check your driving license application status via the BRTA Service Portal.\n"
            "1. Visit bsp.brta.gov.bd.\n"
            "2. Log in to your registered account.\n"
            "3. Open the Dashboard or the application/license section.\n"
            "4. Find your application under Submitted Applications and check its status.\n"
            "**You can verify:** whether it was submitted, whether verification is pending, "
            "whether payment is complete, whether an exam instruction was issued, whether "
            "biometrics are pending, and whether the license is ready.\n"
            "**If the status doesn't update:** keep your application number and payment receipt, "
            "verify your BSP account details, contact the relevant BRTA circle office, or "
            "call the BRTA helpline at 16307."
        ),
    },
    "category": {
        "bn": (
            "**ড্রাইভিং লাইসেন্সের ক্যাটাগরি**\n\n"
            "বাংলাদেশে ড্রাইভিং লাইসেন্স বিভিন্ন ধরনের মোটরযান চালানোর অনুমতি অনুযায়ী ভাগ করা "
            "হয়। প্রধান ক্যাটাগরি:\n"
            "• মোটরসাইকেল -- দুই চাকার মোটরযান চালানোর জন্য\n"
            "• হালকা মোটরযান (Light) -- সাধারণত ব্যক্তিগত গাড়ি, জিপ ও নির্ধারিত ওজনসীমার "
            "অন্যান্য হালকা যান\n"
            "• মধ্যম মোটরযান (Medium) -- BRTA-এর শ্রেণিবিভাগ অনুযায়ী প্রায় ২,৫০০ থেকে ৬,৫০০ "
            "কেজি ওজনের যান\n"
            "• ভারী মোটরযান (Heavy) -- ৬,৫০০ কেজির বেশি ওজনের ভারী ট্রাক ও অন্যান্য যান\n"
            "• বিশেষ ধরনের মোটরযান -- বিশেষ কাজের জন্য তৈরি যান, BRTA-এর নিয়ম অনুযায়ী "
            "নির্ধারিত\n"
            "একজন আবেদনকারী একাধিক ক্যাটাগরির জন্য আবেদন করতে পারেন, তবে প্রতিটির জন্য প্রযোজ্য "
            "যোগ্যতা, পরীক্ষা ও অনুমোদন পূরণ করতে হবে।"
        ),
        "en": (
            "**Driving License Categories**\n\n"
            "Driving licenses in Bangladesh are classified by vehicle type:\n"
            "• Motorcycle -- for two-wheeled vehicles\n"
            "• Light Motor Vehicle -- private cars, jeeps, and other light vehicles\n"
            "• Medium Motor Vehicle -- roughly 2,500-6,500 kg under BRTA's classification\n"
            "• Heavy Motor Vehicle -- over 6,500 kg (trucks, etc.)\n"
            "• Special Purpose Vehicle -- specially designed vehicles, subject to BRTA "
            "approval\n"
            "You can apply for more than one category, provided you meet each category's own "
            "requirements and exams."
        ),
    },
    "professional": {
        "bn": (
            "**পেশাদার বনাম অপেশাদার ড্রাইভিং লাইসেন্স**\n\n"
            "বাংলাদেশে ড্রাইভিং লাইসেন্স প্রধানত দুই ধরনের:\n"
            "**অপেশাদার (Non-Professional)** -- ব্যক্তিগত প্রয়োজনে (নিজের গাড়ি/মোটরসাইকেল, "
            "পারিবারিক ব্যবহার) গাড়ি চালানোর জন্য। ন্যূনতম বয়স ১৮ বছর, মেয়াদ ১০ বছর।\n"
            "**পেশাদার (Professional)** -- জীবিকা বা পেশাগত দায়িত্বে (বাস/ট্রাক চালক, নিয়োগকর্তার "
            "অধীনে চালক) গাড়ি চালানোর জন্য। আইনি ন্যূনতম বয়স ২১ বছর, মেয়াদ ৫ বছর, এবং দক্ষতা "
            "যাচাই ও অন্যান্য অতিরিক্ত শর্ত পূরণ করতে হয়।\n"
            "দুটোরই দক্ষতা পরীক্ষা প্রয়োজন, তবে পেশাদার লাইসেন্স নবায়নে ব্যবহারিক দক্ষতা পরীক্ষা "
            "আবার দিতে হয়, অপেশাদারের ক্ষেত্রে তা প্রযোজ্য নয়।"
        ),
        "en": (
            "**Professional vs Non-Professional Driving License**\n\n"
            "Bangladesh has two main license types:\n"
            "**Non-Professional** -- for personal driving (own car/motorcycle, family use). "
            "Minimum age 18, validity 10 years.\n"
            "**Professional** -- for occupational driving (bus/truck drivers, employed drivers). "
            "Legal minimum age 21, validity 5 years, and additional competency requirements "
            "apply.\n"
            "Both require a competency test, but renewing a Professional license requires "
            "passing the practical test again, unlike Non-Professional renewal."
        ),
    },
    "expedite": {
        "bn": (
            "**দ্রুত/তাড়াতাড়ি পরীক্ষা দেওয়ার সুযোগ**\n\n"
            "যদি আপনি ইতিমধ্যে Learner Driving License-এর আবেদন করে থাকেন কিন্তু পরীক্ষার "
            "তারিখ পেতে দেরি হচ্ছে, তাহলে দ্রুত পরীক্ষার সুযোগ জানতে সংশ্লিষ্ট BRTA সার্কেল "
            "অফিসে যোগাযোগ করতে হবে।\n"
            "১. BSP অ্যাকাউন্টে Login করে আবেদনের বর্তমান অবস্থা যাচাই করুন এবং Learner "
            "License ইস্যু হয়েছে কি না নিশ্চিত করুন।\n"
            "২. আবেদন নম্বর, Learner License ও পেমেন্ট রসিদ সংগ্রহ করুন।\n"
            "৩. আপনার আবেদন যে BRTA সার্কেলের অধীনে, সেই অফিসে যোগাযোগ করুন এবং দ্রুত পরীক্ষার "
            "সুযোগ বা আগে কোনো স্লট খালি আছে কি না জিজ্ঞাসা করুন।\n"
            "৪. BRTA থেকে নতুন তারিখ বা নির্দেশনা পেলে সেটি অনুসরণ করুন।\n"
            "**গুরুত্বপূর্ণ:** BRTA-এর প্রকাশিত নিয়মে সবার জন্য নিশ্চিত কোনো Express Driving Test "
            "সুবিধার তথ্য পাওয়া যায়নি -- এটি নির্ভর করে অফিসের অনুমোদন ও আসন খালি থাকার ওপর। "
            "দ্রুত পরীক্ষার জন্য কোনো অননুমোদিত ব্যক্তি বা দালালকে টাকা দেবেন না।"
        ),
        "en": (
            "**Taking the Driving Test Sooner**\n\n"
            "If you've already applied for a Learner License but the exam date is taking "
            "long, contact your relevant BRTA circle office to ask about an earlier slot.\n"
            "1. Log in to your BSP account and confirm your Learner License has been "
            "issued.\n"
            "2. Keep your application number, Learner License, and payment receipt ready.\n"
            "3. Contact the BRTA circle office handling your application and ask whether an "
            "earlier exam slot is available.\n"
            "4. Follow any new date or instructions BRTA gives you.\n"
            "**Important:** BRTA's published rules don't guarantee an express exam service for "
            "everyone -- it depends on office approval and slot availability. Never pay "
            "unauthorized individuals or middlemen for a faster exam."
        ),
    },
    "reschedule": {
        "bn": (
            "**পরীক্ষার তারিখ পরিবর্তন/রিশিডিউল**\n\n"
            "নির্ধারিত দিনে পরীক্ষায় অংশ নেওয়া সম্ভব না হলে তারিখ পরিবর্তনের জন্য সংশ্লিষ্ট "
            "BRTA সার্কেল অফিসে যোগাযোগ করতে হয়।\n"
            "১. Learner License ও পরীক্ষার তারিখের তথ্য সংগ্রহ করুন।\n"
            "২. BSP অ্যাকাউন্টে Login করে অনলাইনে তারিখ পরিবর্তনের অপশন আছে কি না দেখুন।\n"
            "৩. অনলাইনে সুবিধা না থাকলে সংশ্লিষ্ট BRTA সার্কেল অফিসে যোগাযোগ করে কারণ ব্যাখ্যা "
            "করুন এবং প্রয়োজনে লিখিত আবেদন জমা দিন।\n"
            "৪. আবেদন অনুমোদিত হলে নতুন পরীক্ষার তারিখ সংগ্রহ করুন।\n"
            "**যা লাগতে পারে:** নাম, Learner License নম্বর, আবেদন/রেফারেন্স নম্বর, পূর্বনির্ধারিত "
            "তারিখ, মোবাইল নম্বর, পরিবর্তনের কারণ, এবং প্রয়োজনীয় প্রমাণপত্র।\n"
            "**গুরুত্বপূর্ণ:** সবার জন্য একটি নির্দিষ্ট অনলাইন Reschedule পদ্ধতি নিশ্চিত করা যায়নি, "
            "তাই তারিখ পরিবর্তনের আগে সার্কেল অফিসের অনুমোদন নেওয়া জরুরি। নতুন তারিখ নিশ্চিত না "
            "হওয়া পর্যন্ত পুরোনো তারিখ বাতিল হয়েছে ধরে নেবেন না।"
        ),
        "en": (
            "**Rescheduling Your Driving Test Exam Date**\n\n"
            "If you can't attend your scheduled exam, contact your relevant BRTA circle "
            "office to request rescheduling.\n"
            "1. Gather your Learner License and exam details.\n"
            "2. Log in to the BSP portal and check for an online rescheduling option.\n"
            "3. If unavailable online, contact the circle office, explain the reason, and "
            "submit a written application if required.\n"
            "4. Wait for approval, then collect the revised schedule.\n"
            "**You may need:** name, Learner License number, application/reference number, the "
            "previously scheduled date, contact number, reason for rescheduling, and "
            "supporting documents.\n"
            "**Important:** there's no confirmed universal online rescheduling system -- get "
            "official confirmation from your circle office before assuming the old date is "
            "cancelled."
        ),
    },
    "name_change": {
        "bn": (
            "**ড্রাইভিং লাইসেন্সে নাম পরিবর্তন বা সংশোধন**\n\n"
            "ড্রাইভিং লাইসেন্সে নামের বানান ভুল থাকলে বা আইনগতভাবে নাম পরিবর্তন হলে BRTA-এর "
            "মাধ্যমে তথ্য সংশোধনের আবেদন করতে হয়। দুটি আলাদা পরিস্থিতি:\n"
            "ক. বানান/টাইপিং ভুল সংশোধন -- সঠিক নামের প্রমাণ হিসেবে NID ও প্রয়োজনীয় পরিচয়পত্র "
            "জমা দিতে হবে।\n"
            "খ. আইনগত নাম পরিবর্তন (পুরোনো নাম বদলে নতুন নাম, বিবাহ বা অন্য আইনগত কারণ) -- নাম "
            "পরিবর্তনের বৈধ প্রমাণপত্র প্রয়োজন হতে পারে।\n"
            "আবেদনের নিয়ম: ১. BRTA Service Portal-এ Login করুন। ২. তথ্য/লাইসেন্স সংশোধনের "
            "সুবিধা থাকলে সেটি নির্বাচন করুন, না থাকলে Form-8(খ) ব্যবহার করে সংশ্লিষ্ট BRTA "
            "সার্কেল অফিসে আবেদন করুন। ৩. বর্তমান ও সংশোধিত নাম উল্লেখ করে প্রমাণপত্র সংযুক্ত "
            "করুন। ৪. প্রযোজ্য ফি পরিশোধ করুন। ৫. BRTA-এর যাচাই শেষে সংশোধিত তথ্য সংগ্রহ করুন।\n"
            "**প্রয়োজনীয় কাগজপত্র:** বর্তমান ড্রাইভিং লাইসেন্স, NID কপি, নাম পরিবর্তনের বৈধ প্রমাণপত্র, "
            "শিক্ষাগত সনদ/পাসপোর্ট (যেখানে প্রয়োজন), আবেদনপত্র, ফি পরিশোধের রসিদ।\n"
            "**গুরুত্বপূর্ণ:** মূল ভুল যদি NID-তে থাকে, তাহলে আগে নির্বাচন কমিশনের NID তথ্য সংশোধন "
            "করে নেওয়া প্রয়োজন হতে পারে।"
        ),
        "en": (
            "**Changing or Correcting Your Name on a Driving License**\n\n"
            "If your name is misspelled or you've legally changed it, request an information "
            "correction from BRTA. Two situations:\n"
            "A. Spelling/typing correction -- submit your NID and other ID documents proving "
            "the correct spelling.\n"
            "B. Legal name change (previous name changed, marriage, or other legal reason) -- "
            "supporting legal documents may be required.\n"
            "Procedure: 1. Log in to the BRTA Service Portal. 2. Use the online correction "
            "option if available, or Form 8(Kha) at your BRTA circle office if not. 3. State "
            "your existing and corrected name, with supporting documents. 4. Pay the "
            "applicable fee. 5. Collect the corrected information after BRTA verification.\n"
            "**Required documents:** existing license, NID copy, legal name-change documents "
            "(where applicable), education certificate/passport (where necessary), "
            "application form, payment receipt.\n"
            "**Important:** if the original error is in your NID, you may need to correct that "
            "first with the Election Commission."
        ),
    },
    "address_update": {
        "bn": (
            "**ড্রাইভিং লাইসেন্সে ঠিকানা/তথ্য আপডেট**\n\n"
            "ড্রাইভিং লাইসেন্সে বর্তমান ঠিকানা বা অন্য তথ্য পরিবর্তন করতে হলে BRTA-এর কাছে "
            "তথ্য সংশোধন/ঠিকানা পরিবর্তনের আবেদন করতে হয়। সড়ক পরিবহন আইন, ২০১৮-এর ধারা ৬ "
            "অনুযায়ী ঠিকানা পরিবর্তনের তিন মাসের মধ্যে কর্তৃপক্ষকে জানাতে হয়।\n"
            "১. BRTA Service Portal-এ Login করুন।\n"
            "২. Information Correction/ঠিকানা পরিবর্তন সেবা নির্বাচন করুন; অনলাইনে না থাকলে "
            "Form-8(খ) বা প্রযোজ্য Form-5 ব্যবহার করুন।\n"
            "৩. বর্তমান লাইসেন্সের তথ্য ও পুরোনো-নতুন ঠিকানা উল্লেখ করুন।\n"
            "৪. নতুন ঠিকানার প্রমাণপত্র সংযুক্ত করে ফি পরিশোধ করুন।\n"
            "৫. প্রয়োজনে সংশ্লিষ্ট BRTA সার্কেল অফিসে আবেদন জমা দিন; যাচাই শেষে ঠিকানা আপডেট "
            "হবে।\n"
            "**প্রয়োজনীয় কাগজপত্র:** বর্তমান লাইসেন্স, NID কপি, নতুন ঠিকানার প্রমাণপত্র (বিদ্যুৎ/গ্যাস/"
            "পানি/টেলিফোন বিল), নাগরিকত্ব/বসবাসের প্রমাণপত্র (যেখানে প্রযোজ্য), আবেদনপত্র, ফি "
            "পরিশোধের রসিদ।\n"
            "Form-8(খ)-তে ঠিকানা ছাড়াও নাম, পিতার নাম, মাতার নাম, স্বামী/স্ত্রীর নাম, জন্মতারিখ "
            "ও রক্তের গ্রুপ সংশোধনের জন্যও নির্দিষ্ট ঘর রয়েছে।"
        ),
        "en": (
            "**Updating Your Address/Information on a Driving License**\n\n"
            "To change your address or other personal details on a driving license, apply to "
            "BRTA for an information/address correction. Under Section 6 of the Road "
            "Transport Act, 2018, you must notify BRTA within three months of an address "
            "change.\n"
            "1. Log in to the BRTA Service Portal.\n"
            "2. Select the Information Correction service if available online, or use Form "
            "8(Kha)/Form 5 if not.\n"
            "3. Provide your current license details and old/new address.\n"
            "4. Attach proof of the new address and pay the applicable fee.\n"
            "5. Submit at the relevant circle office if required; the address updates after "
            "verification.\n"
            "**Required documents:** existing license, NID copy, proof of new address (utility "
            "bill), citizenship/residence proof where applicable, application form, payment "
            "receipt.\n"
            "Form 8(Kha) also has dedicated sections for correcting name, father's name, "
            "mother's name, spouse's name, date of birth, and blood group."
        ),
    },
}


def _is_driving_license_gap_query(query_analysis):
    """
    Returns the gap key ("category" / "expedite" / "name_change")
    when the query clearly asks about one of the 3 menu sub-topics
    that had no reliable existing KB coverage. Returns None otherwise.
    """

    if query_analysis.likely_services != ["driving_license"]:
        return None

    raw_query = query_analysis.raw_query or ""

    for key in _DRIVING_LICENSE_PATTERN_PRIORITY:
        if _DRIVING_LICENSE_TOPIC_PATTERNS[key].search(raw_query):
            return key

    return None


def _nid_faq_direct_result(query_analysis, language):
    """NID/Voter questions are answered from the 100-question NID FAQ
    (data/nid_faq/nid_faq_100.json) via the intent matcher in
    app/retrieval/nid_faq.py -- see that module for how Bangla / English /
    Banglish phrasings are mapped to one of the 100 questions.

    app/pipeline.py already runs the matcher before retrieval; this keeps
    callers that use answer_direct() directly (tests, scripts) on the same
    behaviour. Only complete replies are returned here (answer, multi-intent,
    partial, topic menu, all-questions list). A clarification is left to the
    pipeline, which first lets the regular KB retrieval try to answer."""
    res = nid_faq.respond(query_analysis.raw_query or "", query_analysis.likely_services,
                          query_analysis.language, answer_language=language)
    if res is None or res["kind"] == "clarify":
        return None
    return {
        "answer": res["answer"],
        "grounded": True,
        "confidence": res["confidence"],
        "citations": [],
        "citation_validation": None,
        "abstained": False,
        "nid_faq": {"kind": res["kind"], "faq_ids": res["faq_ids"]},
    }


def _gd_faq_direct_result(query_analysis, language):
    """Online GD questions are answered from the 120-question Online GD FAQ
    (data/online_gd_faq/gd_faq_120.json) via app/retrieval/gd_faq.py. Same
    contract as _nid_faq_direct_result (complete replies only)."""
    res = gd_faq.respond(query_analysis.raw_query or "", query_analysis.likely_services,
                         query_analysis.language, answer_language=language)
    if res is None or res["kind"] == "clarify":
        return None
    return {
        "answer": res["answer"],
        "grounded": res["kind"] in ("answer", "multi", "partial"),
        "confidence": res["confidence"],
        "citations": [],
        "citation_validation": None,
        "abstained": False,
        "gd_faq": {"kind": res["kind"], "faq_ids": res["faq_ids"]},
    }


def _tax_faq_direct_result(query_analysis, language):
    """Questions that name income tax itself are answered from the 100-question Income
    Tax FAQ (data/income_tax_faq/tax_faq_100.json) via app/retrieval/tax_faq.py. Same
    contract as _edu_faq_direct_result: complete replies only ("need_info" -- an exact
    tax figure needs details the user hasn't given -- is one)."""
    res = tax_faq.respond(query_analysis.raw_query or "", query_analysis.likely_services,
                          query_analysis.language, answer_language=language)
    if res is None or res["kind"] not in ("answer", "multi", "partial", "need_info"):
        return None
    return {
        "answer": res["answer"],
        "grounded": True,
        "confidence": res["confidence"],
        "citations": [],
        "citation_validation": None,
        "abstained": False,
        "tax_faq": {"kind": res["kind"], "faq_ids": res["faq_ids"]},
    }


def _passport_faq_direct_result(query_analysis, language):
    """Questions that name a passport are answered from the 100-question Passport FAQ
    (data/passport_faq/passport_faq_100.json) via app/retrieval/passport_faq.py.
    Complete replies only (same contract as _tax_faq_direct_result)."""
    res = passport_faq.respond(query_analysis.raw_query or "", query_analysis.likely_services,
                               query_analysis.language, answer_language=language)
    if res is None or res["kind"] not in ("answer", "multi", "partial"):
        return None
    return {"answer": res["answer"], "grounded": True, "confidence": res["confidence"], "citations": [],
            "citation_validation": None, "abstained": False,
            "passport_faq": {"kind": res["kind"], "faq_ids": res["faq_ids"]}}


def _land_faq_direct_result(query_analysis, language):
    """Land questions are answered from the 50-question Land Services FAQ
    (data/land_faq/land_faq_50.json) via app/retrieval/land_faq.py. Complete replies only."""
    res = land_faq.respond(query_analysis.raw_query or "", query_analysis.likely_services,
                           query_analysis.language, answer_language=language)
    if res is None or res["kind"] not in ("answer", "multi", "partial"):
        return None
    return {"answer": res["answer"], "grounded": True, "confidence": res["confidence"], "citations": [],
            "citation_validation": None, "abstained": False,
            "land_faq": {"kind": res["kind"], "faq_ids": res["faq_ids"]}}


def _edu_faq_direct_result(query_analysis, language):
    """Education certificate questions are answered from the 105-question
    Education FAQ (data/education_faq/edu_faq_105.json) via
    app/retrieval/edu_faq.py. Same contract as _nid_faq_direct_result:
    complete replies only -- a clarification, or an education question with no
    specific topic, is left to the existing flow (the "which detail is wrong?"
    certificate menu below)."""
    res = edu_faq.respond(query_analysis.raw_query or "", query_analysis.likely_services,
                          query_analysis.language, answer_language=language)
    if res is None or res["kind"] == "clarify":
        return None
    if res.get("kb_record"):
        # answered by an existing knowledge-base record -- the pipeline shows it with its
        # citation (app/pipeline.py); here, keep the regular retrieval path for it
        return None
    return {
        "answer": res["answer"],
        "grounded": True,
        "confidence": res["confidence"],
        "citations": [],
        "citation_validation": None,
        "abstained": False,
        "edu_faq": {"kind": res["kind"], "faq_ids": res["faq_ids"]},
    }


def _dl_faq_direct_result(query_analysis, language):
    """Driving-license questions are answered from the 100-question
    driving-license FAQ (data/driving_license_faq/dl_faq_100.json) via the
    intent matcher in app/retrieval/dl_faq.py. Same contract as
    _nid_faq_direct_result: complete replies only; a clarification is left
    to the pipeline, which first lets the regular KB retrieval try."""
    res = dl_faq.respond(query_analysis.raw_query or "", query_analysis.likely_services,
                         query_analysis.language, answer_language=language)
    if res is None or res["kind"] == "clarify":
        return None
    return {
        "answer": res["answer"],
        "grounded": res["kind"] in ("answer", "multi", "partial"),
        "confidence": res["confidence"],
        "citations": [],
        "citation_validation": None,
        "abstained": False,
        "dl_faq": {"kind": res["kind"], "faq_ids": res["faq_ids"]},
    }



def _prefer_intent(
    evidence_chunks,
    intent,
    raw_query="",
    language="bn",
    correction_entity=None,
    extra_intents=None,
):
    """
    Prefer records matching:

    1. correction entity/subtopic
    2. detected intent/topic
    3. query-word/category overlap

    Existing retrieval results are only reordered here.
    No new records are created.
    """

    query_tokens = (
        set(
            _WORD.findall(
                (raw_query or "").lower()
            )
        )
        - _STOPWORDS
    )

    query_categories = _detect_item_categories(
        raw_query or ""
    )

    def by_overlap(chunks):
        return sorted(
            chunks,
            key=lambda e: -_overlap_score(
                query_tokens,
                e[0],
                language,
                query_categories,
            ),
        )

    # ---------------------------------------------------------------
    # Prefer correction-specific subtopic
    # ---------------------------------------------------------------

    wanted_sub = _entity_subtopic(
        intent,
        correction_entity,
    )

    if wanted_sub:
        entity_match = [
            e
            for e in evidence_chunks
            if e[0].get("subtopic") == wanted_sub
        ]

        if entity_match:
            rest = [
                e
                for e in evidence_chunks
                if e[0].get("subtopic") != wanted_sub
            ]

            return entity_match + _prefer_intent(
                rest,
                intent,
                raw_query,
                language,
                correction_entity=None,
            )

    # ---------------------------------------------------------------
    # Prefer requested topic
    # ---------------------------------------------------------------

    wanted = set(
        _INTENT_TOPICS.get(
            intent or ""
        )
        or set()
    )

    # v9 fix: compound-intent queries (e.g. "fee AND how to collect")
    # widen the preferred-topic set to cover every matched intent,
    # not just the single highest-priority one, so a record for each
    # half of the question survives this preference pass.
    for _extra in (extra_intents or []):
        wanted |= set(
            _INTENT_TOPICS.get(_extra, set())
        )

    if not wanted:
        return (
            by_overlap(
                list(evidence_chunks)
            )
            if (
                query_tokens
                or query_categories
            )
            else list(evidence_chunks)
        )

    match = [
        e
        for e in evidence_chunks
        if e[0].get("topic") in wanted
    ]

    if match:
        rest = [
            e
            for e in evidence_chunks
            if e[0].get("topic") not in wanted
        ]

        return (
            by_overlap(match)
            + rest
        )

    # ---------------------------------------------------------------
    # If requested topic was not found, prefer overview
    # ---------------------------------------------------------------

    overview = [
        e
        for e in evidence_chunks
        if e[0].get("topic") == "overview"
    ]

    if overview:
        rest = [
            e
            for e in evidence_chunks
            if e[0].get("topic") != "overview"
        ]

        return (
            by_overlap(overview)
            + rest
        )

    return list(evidence_chunks)


# ---------------------------------------------------------------------
# Record text / heading
# ---------------------------------------------------------------------

def _record_text(
    chunk: dict,
    language: str,
) -> tuple[str, bool]:
    """
    Return the answer in the requested language.

    Returns:
        text
        other_lang
    """

    if language == "bn":
        primary = "content_bn"
        other = "content_en"
    else:
        primary = "content_en"
        other = "content_bn"

    text = (
        chunk.get(primary)
        or ""
    ).strip()

    if text:
        return (
            _clean_answer_text(text),
            False,
        )

    return (
        _clean_answer_text(
            (
                chunk.get(other)
                or ""
            ).strip()
        ),
        True,
    )


def _heading(
    chunk: dict,
    language: str,
) -> str:
    """
    Get the stored question/title in the requested language.
    """

    if language == "bn":
        primary = "_orig_question_bn"
        other = "_orig_question_en"
    else:
        primary = "_orig_question_en"
        other = "_orig_question_bn"

    return (
        chunk.get(primary)
        or chunk.get(other)
        or chunk.get("source_title")
        or ""
    )


# ---------------------------------------------------------------------
# Select best records
# ---------------------------------------------------------------------

def _select(
    evidence_chunks,
    language,
    max_records=None,
    ensure_topics=None,
):
    """
    Select unique non-empty records.

    MAX_RECORDS=1 means only the best record is shown, unless
    max_records/ensure_topics are given (compound-intent queries --
    see the compound_intents handling in answer_direct below), in
    which case up to max_records records are kept, trying first to
    cover each topic set in ensure_topics.
    """

    limit = max_records if max_records is not None else MAX_RECORDS

    chosen = []
    seen = set()

    def _try_add(chunk, decision):
        text, other_lang = _record_text(
            chunk,
            language,
        )

        if not text:
            return False

        # Prevent duplicate answer text.
        key = re.sub(
            r"\s+",
            " ",
            text,
        )

        if key in seen:
            return False

        seen.add(key)

        chosen.append(
            (
                chunk,
                decision,
                text,
                other_lang,
            )
        )

        return True

    # Compound-intent queries: try to secure one record per
    # requested topic set first, so neither half of a "fee AND
    # collection"-style question gets starved by the other.
    if ensure_topics:
        for topic_set in ensure_topics:
            if len(chosen) >= limit:
                break
            for chunk, decision in evidence_chunks:
                if chunk.get("topic") in topic_set:
                    if _try_add(chunk, decision):
                        break

    for chunk, decision in evidence_chunks:

        if len(chosen) >= limit:
            break

        _try_add(chunk, decision)

    return chosen


# ---------------------------------------------------------------------
# Safe display formatting
# ---------------------------------------------------------------------

def _structure_paragraph(text: str) -> str:
    """
    Safely structure a normal multi-sentence paragraph.

    IMPORTANT:
    - This only changes presentation.
    - It does not add new factual information.
    - It does not rewrite the stored sentences.
    - Existing numbered/bullet lists are handled elsewhere.
    - Single-sentence answers remain unchanged.

    Example:

        "First do A. Then do B. Finally do C."

    becomes:

        "• First do A.

        • Then do B.

        • Finally do C."
    """

    if not text:
        return ""

    text = text.strip()

    # Already numbered -> leave unchanged.
    if re.search(
        r"(?:^|\n)\s*(?:\d+|[\u09E6-\u09EF]+)[.)]\s+",
        text,
    ):
        return text

    # Already bullet structured -> leave unchanged.
    if re.search(
        r"(?:^|\n)\s*[-*•]\s+",
        text,
    ):
        return text

    # Split only at sentence-ending punctuation.
    # Supports both Bangla and English.
    sentences = re.split(
        r"(?<=[।!?])\s+|(?<=[.!?])\s+",
        text,
    )

    sentences = [
        sentence.strip()
        for sentence in sentences
        if sentence.strip()
    ]

    # Do not force a list for a single sentence.
    if len(sentences) <= 1:
        return text

    # Multiple sentences -> display them as bullets.
    return "\n\n".join(
        f"• {sentence}"
        for sentence in sentences
    )


def _format_body(text: str) -> str:
    """
    Format stored text for display without changing its factual meaning.

    Rules:

    - Existing numbered lists remain numbered.
    - Existing bullet lists become clean bullets.
    - Normal multi-sentence paragraphs become bullets.
    - Single-sentence answers remain unchanged.
    - No new facts are generated.
    - No sentences are semantically rewritten.

    v2 fix: consecutive numbered-list lines are now joined with a
    single newline (one continuous list) instead of a blank line.
    Previously every line -- numbered-list items included -- was
    rejoined with a blank line, so a long numbered list (e.g. a
    20-step process) ended up with each step isolated by a blank
    line. Some markdown renderers treat a blank line as starting a
    brand-new list and reset numbering to "1." for every such
    isolated single-item list. Short 2-3 step lists happened not to
    expose this visibly before. Bullets and plain paragraphs keep
    their existing blank-line spacing exactly as before.
    """

    if not text:
        return ""

    text = _clean_answer_text(text)

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    formatted = []  # list of (text, is_numbered_item) tuples

    for line in lines:

        # -----------------------------------------------------------
        # Existing numbered lists
        # -----------------------------------------------------------

        if re.match(
            r"^(?:\d+|[\u09E6-\u09EF]+)[.)]\s+",
            line,
        ):
            formatted.append((line, True))
            continue

        # -----------------------------------------------------------
        # Existing bullet lists
        # -----------------------------------------------------------

        if re.match(
            r"^[-*•]\s+",
            line,
        ):
            formatted.append(
                (
                    "• "
                    + re.sub(
                        r"^[-*•]\s+",
                        "",
                        line,
                    ),
                    False,
                )
            )
            continue

        # -----------------------------------------------------------
        # Normal paragraph -> structured bullets
        # -----------------------------------------------------------

        formatted.append(
            (_structure_paragraph(line), False)
        )

    pieces = []
    for i, (piece_text, is_numbered) in enumerate(formatted):
        if i > 0:
            prev_is_numbered = formatted[i - 1][1]
            pieces.append(
                "\n" if (is_numbered and prev_is_numbered) else "\n\n"
            )
        pieces.append(piece_text)

    return "".join(pieces)


def _format_record_block(
    chunk,
    text,
    other_lang,
    number,
    language,
    clip=False,
):
    """
    Build one display block from one stored record.
    """

    L = _LABELS[
        "bn"
        if language == "bn"
        else "en"
    ]

    heading = _heading(
        chunk,
        language,
    ).strip()

    if clip:
        body = _clip(
            text,
            MAX_SECONDARY_CHARS,
            L["clipped"],
        )
    else:
        body = text

    body = _format_body(body)

    parts = []

    # ---------------------------------------------------------------
    # Stored question / heading
    # ---------------------------------------------------------------

    if heading:
        parts.append(
            f"**{heading}**"
        )

    # ---------------------------------------------------------------
    # Stored answer
    # ---------------------------------------------------------------

    if body:
        parts.append(body)

    # ---------------------------------------------------------------
    # Source
    # ---------------------------------------------------------------

    parts.append(
        f"{L['source']} [E{number}]"
    )

    # ---------------------------------------------------------------
    # Language fallback note
    # ---------------------------------------------------------------

    if other_lang:
        parts.append(
            L["other_lang_only"]
        )

    # ---------------------------------------------------------------
    # Stale information warning
    # ---------------------------------------------------------------

    if chunk.get("is_stale"):
        parts.append(
            L["stale"]
        )

    # ---------------------------------------------------------------
    # Published date
    # ---------------------------------------------------------------

    if chunk.get("published_date"):
        parts.append(
            f"{L['date']} "
            f"{chunk['published_date']}"
        )

    return "\n\n".join(parts)


def _format_answer_blocks(
    chosen,
    language,
):
    """
    Format selected records.

    Normally only one record is shown because MAX_RECORDS=1.
    """

    if not chosen:
        return ""

    blocks = []

    first_chunk, _decision, first_text, first_other = chosen[0]

    blocks.append(
        _format_record_block(
            first_chunk,
            first_text,
            first_other,
            number=1,
            language=language,
            clip=False,
        )
    )

    # Kept for compatibility if MAX_RECORDS is increased later.
    if len(chosen) > 1:

        L = _LABELS[
            "bn"
            if language == "bn"
            else "en"
        ]

        related_parts = [
            L["related"]
        ]

        for n, (
            chunk,
            _decision,
            text,
            other_lang,
        ) in enumerate(
            chosen[1:],
            start=2,
        ):
            related_parts.append(
                _format_record_block(
                    chunk,
                    text,
                    other_lang,
                    number=n,
                    language=language,
                    clip=True,
                )
            )

        blocks.append(
            "\n\n".join(
                related_parts
            )
        )

    return "\n\n".join(blocks)


# ---------------------------------------------------------------------
# Main direct answer function
# ---------------------------------------------------------------------

def answer_direct(
    evidence_chunks,
    query_analysis,
    language: str = "bn",
    retrieval_scores: dict | None = None,
    fused_scores: dict | None = None,
) -> dict:
    """
    Main stored-text answer generator.

    Flow:

        Query
          ↓
        Retrieved evidence
          ↓
        Intent preference
          ↓
        Best record
          ↓
        Clean formatting
          ↓
        Source / verification
          ↓
        Final answer

    No LLM is used here.
    """

    L = _LABELS[
        "bn"
        if language == "bn"
        else "en"
    ]

    topic_names = _TOPIC_NAME[
        "bn"
        if language == "bn"
        else "en"
    ]

    # ---------------------------------------------------------------
    # 0. NID/Voter ID early check -- must run BEFORE the service
    #    ambiguity check below, because several real NID phrasings
    #    (e.g. "how to apply online", "minimum age and eligibility",
    #    "voting area", "voter list") don't contain a literal
    #    NID/voter keyword, so likely_services resolves to an empty
    #    list and would otherwise be abstained by Step 1 before this
    #    function's own NID topic-pattern matching ever runs.
    # ---------------------------------------------------------------

    _land_all = land_faq.respond_all_questions(query_analysis.raw_query or "", query_analysis.language, language)
    if _land_all is not None:
        return {"answer": _land_all["answer"], "grounded": False, "confidence": 1.0, "citations": [],
                "citation_validation": None, "abstained": False}

    _dl_all = dl_faq.respond_all_questions(query_analysis.raw_query or "", query_analysis.language, language)
    if _dl_all is not None:
        return {"answer": _dl_all["answer"], "grounded": False, "confidence": 1.0, "citations": [],
                "citation_validation": None, "abstained": False}

    _gd_all = gd_faq.respond_all_questions(query_analysis.raw_query or "", query_analysis.language, language)
    if _gd_all is not None:
        return {"answer": _gd_all["answer"], "grounded": False, "confidence": 1.0, "citations": [],
                "citation_validation": None, "abstained": False}

    _edu_all = edu_faq.respond_all_questions(query_analysis.raw_query or "", query_analysis.language, language)
    if _edu_all is not None:
        return {"answer": _edu_all["answer"], "grounded": False, "confidence": 1.0, "citations": [],
                "citation_validation": None, "abstained": False}

    _tax_all = tax_faq.respond_all_questions(query_analysis.raw_query or "", query_analysis.language, language)
    if _tax_all is not None:
        return {"answer": _tax_all["answer"], "grounded": False, "confidence": 1.0, "citations": [],
                "citation_validation": None, "abstained": False}

    _passport_all = passport_faq.respond_all_questions(query_analysis.raw_query or "", query_analysis.language, language)
    if _passport_all is not None:
        return {"answer": _passport_all["answer"], "grounded": False, "confidence": 1.0, "citations": [],
                "citation_validation": None, "abstained": False}

    # Education Certificate FAQ first (see app/pipeline.py run() for the order) -- after
    # the Income Tax FAQ for questions that name income tax itself.
    _raw = query_analysis.raw_query or ""
    _gd_first = gd_faq.mentions_gd(_raw)
    if not _gd_first and not tax_faq.defers_to_driving_license(_raw, query_analysis.likely_services)             and not tax_faq.defers_to_education(_raw):
        _tax = _tax_faq_direct_result(query_analysis, language)
        if _tax is not None:
            return _tax
    if not _gd_first and not passport_faq.defers_to_driving_license(_raw, query_analysis.likely_services):
        _pp = _passport_faq_direct_result(query_analysis, language)
        if _pp is not None:
            return _pp
    if not _gd_first and land_faq.mentions_land(_raw, query_analysis.language):
        _ld = _land_faq_direct_result(query_analysis, language)
        if _ld is not None:
            return _ld
    if not dl_faq.mentions_driving_license(_raw, query_analysis.likely_services):
        _edu = _edu_faq_direct_result(query_analysis, language)
        if _edu is not None and (not _gd_first or (_edu["edu_faq"]["kind"] == "answer"
                                                   and edu_faq.answer_covers_gd(_edu["edu_faq"]["faq_ids"][0]))):
            return _edu

    # Online GD first when the question names GD (see app/pipeline.py run()).
    if _gd_first:
        _gd = _gd_faq_direct_result(query_analysis, language)
        if _gd is not None:
            return _gd

    _dl = _dl_faq_direct_result(query_analysis, language)
    if _dl is not None:
        return _dl

    # A driving-license question that merely mentions an NID ("can I apply
    # for a driving license without an NID?") is not an NID question.
    if not dl_faq.mentions_driving_license(_raw, query_analysis.likely_services):
        _nid = _nid_faq_direct_result(query_analysis, language)
        if _nid is not None:
            return _nid
        if not _gd_first:
            _gd = _gd_faq_direct_result(query_analysis, language)
            if _gd is not None:
                return _gd

    # ---------------------------------------------------------------
    # 1. Service ambiguity check
    # ---------------------------------------------------------------

    if len(
        query_analysis.likely_services
    ) != 1:

        service_list = (
            _SERVICE_LIST_BN
            if language == "bn"
            else _SERVICE_LIST_EN
        )

        return {
            "answer": (
                L["which_service"]
                + service_list
                + "."
            ),
            "grounded": False,
            "confidence": 0.05,
            "citations": [],
            "citation_validation": None,
            "abstained": True,
        }

    # ---------------------------------------------------------------
    # 2. Confidence / abstention check
    # ---------------------------------------------------------------

    assessment = assess(
        evidence_chunks,
        query_analysis,
        retrieval_scores=retrieval_scores,
        fused_scores=fused_scores,
    )

    if assessment.should_abstain:

        return {
            "answer": L["no_info"],
            "grounded": False,
            "confidence": assessment.confidence,
            "citations": [],
            "citation_validation": None,
            "abstained": True,
        }

    # ---------------------------------------------------------------
    # 2b. Ambiguous correction query (level and/or field not named,
    # and no explicit process ask -- see _is_ambiguous_correction_query)
    # ---------------------------------------------------------------

    if _is_ambiguous_correction_query(query_analysis):

        level_cats = (
            _detect_item_categories(
                query_analysis.raw_query or ""
            )
            & _LEVEL_CATEGORIES
        )

        level = next(iter(level_cats)) if level_cats else None

        return {
            "answer": _format_field_menu(
                level,
                language,
            ),
            "grounded": True,
            "confidence": assessment.confidence,
            "citations": [],
            "citation_validation": None,
            "abstained": False,
            # lets the pipeline's relevance gate tell this KB-side menu from FAQ replies
            "kb_menu": "certificate_field",
        }

    # ---------------------------------------------------------------
    # (The former steps 2c/2d -- the 16-item driving-license menu and
    # the one-regex-per-topic driving-license answers -- are replaced by
    # the 100-question driving-license FAQ matcher in step 0; see
    # _dl_faq_direct_result. Their 16 answers are still served, from
    # data/driving_license_faq/dl_faq_100.json.)
    # ---------------------------------------------------------------

    # 3. Prefer intent/entity-specific evidence
    # ---------------------------------------------------------------

    preferred_chunks = _prefer_intent(
        evidence_chunks,
        query_analysis.intent,
        raw_query=query_analysis.raw_query,
        language=language,
        correction_entity=getattr(
            query_analysis,
            "correction_entity",
            None,
        ),
        extra_intents=getattr(
            query_analysis,
            "compound_intents",
            None,
        ),
    )

    # ---------------------------------------------------------------
    # 4. Select only the best record (or one per matched intent,
    # for compound-intent queries -- see compound_intents above)
    # ---------------------------------------------------------------

    _compound_intents = getattr(
        query_analysis,
        "compound_intents",
        None,
    )

    chosen = _select(
        preferred_chunks,
        language,
        max_records=(2 if _compound_intents else None),
        ensure_topics=(
            [
                _INTENT_TOPICS[i]
                for i in _compound_intents
                if i in _INTENT_TOPICS
            ]
            if _compound_intents
            else None
        ),
    )

    if not chosen:

        return {
            "answer": L["no_info"],
            "grounded": False,
            "confidence": assessment.confidence,
            "citations": [],
            "citation_validation": None,
            "abstained": True,
        }

    # ---------------------------------------------------------------
    # 5. Format answer
    # ---------------------------------------------------------------

    answer = _format_answer_blocks(
        chosen,
        language,
    )

    # ---------------------------------------------------------------
    # 6. Topic-missing note
    # ---------------------------------------------------------------

    intent = query_analysis.intent

    # v9 fix: for compound-intent queries (see compound_intents /
    # Step 4 above), the single top-level `intent` may have no
    # matching topic among the chosen records even though a
    # *different* matched intent's record already covers related
    # ground (e.g. a "collection" record that also describes paying
    # a fee). Showing "looks like about {topic}, but nothing found"
    # right under an answer that already touches on it is actively
    # misleading, so skip this note whenever the query was treated
    # as compound.
    if (
        not _compound_intents
        and intent in topic_names
        and not any(
            c.get("topic")
            in _INTENT_TOPICS[intent]
            for c, *_ in chosen
        )
    ):

        answer += (
            "\n\n"
            + L["note_label"]
            + " "
            + L["no_topic"].format(
                topic=topic_names[intent]
            )
        )

    # ---------------------------------------------------------------
    # 7. Verification caveat
    # ---------------------------------------------------------------

    shown_evidence = [
        (c, d)
        for c, d, _text, _other_lang
        in chosen
    ]

    answer = apply_verification_caveat(
        answer,
        shown_evidence,
        language,
    )

    # ---------------------------------------------------------------
    # 8. Build citations
    # ---------------------------------------------------------------

    citations = build_citations(
        shown_evidence
    )

    # ---------------------------------------------------------------
    # 9. Final response
    # ---------------------------------------------------------------

    return {
        "answer": answer,
        "grounded": assessment.grounded,
        "confidence": assessment.confidence,
        "citations": [
            c.__dict__
            for c in citations
        ],
        "citation_validation": None,
        "abstained": False,
        "shown_chunk_ids": [
            c["chunk_id"]
            for c, *_ in chosen
        ],
    }


def answer_from_record(chunk, decision, language):
    """Show ONE stored knowledge-base record exactly the way the regular
    retrieval path shows it (stored question as heading, formatted answer,
    "Source: [E1]", verification caveat, citation). Used when an FAQ intent is
    answered by an existing record instead of its own text (Education FAQ:
    the certificate-correction complete-process record)."""
    text, other_lang = _record_text(chunk, language)
    chosen = [(chunk, decision, text, other_lang)]
    answer = _format_answer_blocks(chosen, language)
    answer = apply_verification_caveat(answer, [(chunk, decision)], language)
    citations = build_citations([(chunk, decision)])
    return {
        "answer": answer,
        "grounded": True,
        "confidence": 0.9,
        "citations": [c.__dict__ for c in citations],
        "citation_validation": None,
        "abstained": False,
        "shown_chunk_ids": [chunk["chunk_id"]],
    }


# ---------------------------------------------------------------------
# Backward-compatible Bangla wrapper
# ---------------------------------------------------------------------

def answer_direct_bn(
    evidence_chunks,
    query_analysis,
    retrieval_scores: dict | None = None,
    fused_scores: dict | None = None,
) -> dict:
    """
    Backward-compatible Bangla entry point.
    """

    return answer_direct(
        evidence_chunks,
        query_analysis,
        language="bn",
        retrieval_scores=retrieval_scores,
        fused_scores=fused_scores,
    )