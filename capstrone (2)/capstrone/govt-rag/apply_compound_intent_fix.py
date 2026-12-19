# -*- coding: utf-8 -*-
import io
import shutil

QU_PATH = "app/retrieval/query_understanding.py"
DIRECT_PATH = "app/generation/direct.py"


def load(path):
    with io.open(path, "r", encoding="utf-8") as f:
        return f.read()


def save(path, text):
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def apply_edit(text, old, new, label):
    count = text.count(old)
    if count != 1:
        raise SystemExit(
            "FAILED edit '%s': expected exactly 1 match, found %d. "
            "Stopping here so nothing is half-patched -- no file was "
            "written by this run." % (label, count)
        )
    return text.replace(old, new, 1)


def main():
    shutil.copyfile(QU_PATH, QU_PATH + ".backup_before_compound_intent_fix.py")
    shutil.copyfile(DIRECT_PATH, DIRECT_PATH + ".backup_before_compound_intent_fix.py")

    # =================================================================
    # app/retrieval/query_understanding.py
    # =================================================================
    qu = load(QU_PATH)

    # --- Edit A: add "collection" intent keyword list + conjunction regex ---
    qu = apply_edit(
        qu,
        '    "account": ["password", "login", "log in", "পাসওয়ার্ড", "লগইন", "account", "অ্যাকাউন্ট"],\n}',
        '    "account": ["password", "login", "log in", "পাসওয়ার্ড", "লগইন", "account", "অ্যাকাউন্ট"],\n'
        '    # v9 fix (found in real testing): "সার্টিফিকেট উত্তোলনের ফি কত এবং\n'
        '    # কীভাবে সংগ্রহ করব?" (collection fee AND how to collect) only\n'
        '    # matched the generic "overview" keyword ("কীভাবে"), which\n'
        '    # _GENERIC_INTENTS then deprioritizes -- "collection" was never\n'
        '    # recognized as its own specific intent at all. Narrow,\n'
        '    # high-precision keyword set (same reasoning as the\n'
        '    # BANGLISH_MARKERS comment above: a missed match here just falls\n'
        '    # back to the old overview/correction behavior, which is safe).\n'
        '    "collection": ["collect", "collection", "pick up", "picking up",\n'
        '                   "সংগ্রহ", "উত্তোলন", "withdraw", "withdrawal",\n'
        '                   "সংগ্রহ করব", "উত্তোলন করব"],\n'
        '}\n\n'
        '# v9 fix: explicit-conjunction detector for compound-intent queries\n'
        '# (see the compound_intents block in analyze_query() below).\n'
        '# Deliberately narrow -- only a real conjunction word, never just\n'
        '# two keyword lists happening to both match.\n'
        '_COMPOUND_CONJUNCTION_RE = re.compile(\n'
        '    r"(?:^|\\s)(এবং|ও)(?:\\s|$)|\\band\\b",\n'
        '    re.IGNORECASE,\n'
        ')',
        "A: add collection intent + conjunction regex",
    )

    # --- Edit B: add compound_intents field to QueryAnalysis ---------
    qu = apply_edit(
        qu,
        '    correction_entity: str | None = None\n'
        '\n'
        '\n'
        'def detect_language(text: str) -> str:',
        '    correction_entity: str | None = None\n'
        '    # v9: queries that join two distinct specific intents with an\n'
        '    # explicit conjunction (এবং/ও/and), e.g. "ফি কত এবং কীভাবে\n'
        '    # সংগ্রহ করব?" (fee AND how to collect). Empty for every\n'
        '    # ordinary single-intent query -- only populated by the narrow\n'
        '    # conjunction check in analyze_query() below, so existing\n'
        '    # single-intent behavior is unchanged whenever this is empty.\n'
        '    compound_intents: list[str] = field(default_factory=list)\n'
        '\n'
        '\n'
        'def detect_language(text: str) -> str:',
        "B: add compound_intents field",
    )

    # --- Edit C: compute compound_intents in analyze_query -----------
    qu = apply_edit(
        qu,
        '    _GENERIC_INTENTS = {"overview", "correction"}\n'
        '    all_matched_intents = [intent for intent, kws in INTENT_KEYWORDS.items() if _has_any(q_lower, kws)]\n'
        '    specific_intents = [i for i in all_matched_intents if i not in _GENERIC_INTENTS]\n'
        '    matched_intent = specific_intents[0] if specific_intents else (all_matched_intents[0] if all_matched_intents else None)',
        '    _GENERIC_INTENTS = {"overview", "correction"}\n'
        '    all_matched_intents = [intent for intent, kws in INTENT_KEYWORDS.items() if _has_any(q_lower, kws)]\n'
        '    specific_intents = [i for i in all_matched_intents if i not in _GENERIC_INTENTS]\n'
        '    matched_intent = specific_intents[0] if specific_intents else (all_matched_intents[0] if all_matched_intents else None)\n'
        '\n'
        '    # v9 fix (found in real testing): a question can genuinely ask\n'
        '    # about two distinct things at once, e.g. "সার্টিফিকেটের ফি কত\n'
        '    # এবং কীভাবে সংগ্রহ করব?" (fee AND collection process). Picking a\n'
        '    # single intent above silently drops one half of the answer\n'
        '    # downstream (direct.py\'s MAX_RECORDS cap). Only treat a query as\n'
        '    # compound when there is an EXPLICIT conjunction joining 2+\n'
        '    # already-matched specific intents -- never just because two\n'
        '    # keyword lists happened to both match, which would wrongly flag\n'
        '    # plenty of ordinary single-topic questions as compound (same\n'
        '    # "don\'t over-classify when uncertain" rule this module already\n'
        '    # follows elsewhere, e.g. the v8b fix above).\n'
        '    compound_intents = []\n'
        '    if len(specific_intents) >= 2 and _COMPOUND_CONJUNCTION_RE.search(q_lower):\n'
        '        compound_intents = specific_intents[:2]',
        "C: compute compound_intents",
    )

    # --- Edit D: pass compound_intents into QueryAnalysis return -----
    qu = apply_edit(
        qu,
        '    return QueryAnalysis(raw_query=query, language=language, likely_services=matched_services,\n'
        '                          intent=matched_intent, is_ambiguous=is_ambiguous,\n'
        '                          correction_entity=correction_entity if matched_services == ["nid_correction"] else None)',
        '    return QueryAnalysis(raw_query=query, language=language, likely_services=matched_services,\n'
        '                          intent=matched_intent, is_ambiguous=is_ambiguous,\n'
        '                          correction_entity=correction_entity if matched_services == ["nid_correction"] else None,\n'
        '                          compound_intents=compound_intents)',
        "D: pass compound_intents to QueryAnalysis",
    )

    save(QU_PATH, qu)
    print("Patched", QU_PATH, "-- 4 edits applied.")

    # =================================================================
    # app/generation/direct.py
    # =================================================================
    direct = load(DIRECT_PATH)

    # --- Edit E: add "collection" topic to _INTENT_TOPICS ------------
    direct = apply_edit(
        direct,
        '_INTENT_TOPICS = {\n'
        '    "fees": {"fees"},\n'
        '    "overview": {"overview"},\n'
        '    "documents": {"documents"},\n'
        '    "eligibility": {"eligibility"},\n'
        '    "processing_time": {"processing_time"},\n'
        '    "contact": {"contact"},\n'
        '    "status": {"status"},\n'
        '    "reissue": {"reissue"},\n'
        '    "account": {"account"},\n'
        '}',
        '_INTENT_TOPICS = {\n'
        '    "fees": {"fees"},\n'
        '    "overview": {"overview"},\n'
        '    "documents": {"documents"},\n'
        '    "eligibility": {"eligibility"},\n'
        '    "processing_time": {"processing_time"},\n'
        '    "contact": {"contact"},\n'
        '    "status": {"status"},\n'
        '    "reissue": {"reissue"},\n'
        '    "account": {"account"},\n'
        '    "collection": {"collection"},\n'
        '}',
        "E: add collection topic",
    )

    # --- Edit F: _prefer_intent signature -- add extra_intents -------
    direct = apply_edit(
        direct,
        'def _prefer_intent(\n'
        '    evidence_chunks,\n'
        '    intent,\n'
        '    raw_query="",\n'
        '    language="bn",\n'
        '    correction_entity=None,\n'
        '):',
        'def _prefer_intent(\n'
        '    evidence_chunks,\n'
        '    intent,\n'
        '    raw_query="",\n'
        '    language="bn",\n'
        '    correction_entity=None,\n'
        '    extra_intents=None,\n'
        '):',
        "F: _prefer_intent signature",
    )

    # --- Edit G: widen "wanted" with extra_intents --------------------
    direct = apply_edit(
        direct,
        '    wanted = _INTENT_TOPICS.get(\n'
        '        intent or ""\n'
        '    )\n'
        '\n'
        '    if not wanted:',
        '    wanted = set(\n'
        '        _INTENT_TOPICS.get(\n'
        '            intent or ""\n'
        '        )\n'
        '        or set()\n'
        '    )\n'
        '\n'
        '    # v9 fix: compound-intent queries (e.g. "fee AND how to collect")\n'
        '    # widen the preferred-topic set to cover every matched intent,\n'
        '    # not just the single highest-priority one, so a record for each\n'
        '    # half of the question survives this preference pass.\n'
        '    for _extra in (extra_intents or []):\n'
        '        wanted |= set(\n'
        '            _INTENT_TOPICS.get(_extra, set())\n'
        '        )\n'
        '\n'
        '    if not wanted:',
        "G: widen wanted with extra_intents",
    )

    # --- Edit H/I: _select -- add max_records / ensure_topics ---------
    direct = apply_edit(
        direct,
        'def _select(\n'
        '    evidence_chunks,\n'
        '    language,\n'
        '):\n'
        '    """\n'
        '    Select unique non-empty records.\n'
        '\n'
        '    MAX_RECORDS=1 means only the best record is shown.\n'
        '    """\n'
        '\n'
        '    chosen = []\n'
        '    seen = set()\n'
        '\n'
        '    for chunk, decision in evidence_chunks:\n'
        '\n'
        '        text, other_lang = _record_text(\n'
        '            chunk,\n'
        '            language,\n'
        '        )\n'
        '\n'
        '        if not text:\n'
        '            continue\n'
        '\n'
        '        # Prevent duplicate answer text.\n'
        '        key = re.sub(\n'
        '            r"\\s+",\n'
        '            " ",\n'
        '            text,\n'
        '        )\n'
        '\n'
        '        if key in seen:\n'
        '            continue\n'
        '\n'
        '        seen.add(key)\n'
        '\n'
        '        chosen.append(\n'
        '            (\n'
        '                chunk,\n'
        '                decision,\n'
        '                text,\n'
        '                other_lang,\n'
        '            )\n'
        '        )\n'
        '\n'
        '        if len(chosen) >= MAX_RECORDS:\n'
        '            break\n'
        '\n'
        '    return chosen',
        'def _select(\n'
        '    evidence_chunks,\n'
        '    language,\n'
        '    max_records=None,\n'
        '    ensure_topics=None,\n'
        '):\n'
        '    """\n'
        '    Select unique non-empty records.\n'
        '\n'
        '    MAX_RECORDS=1 means only the best record is shown, unless\n'
        '    max_records/ensure_topics are given (compound-intent queries --\n'
        '    see the compound_intents handling in answer_direct below), in\n'
        '    which case up to max_records records are kept, trying first to\n'
        '    cover each topic set in ensure_topics.\n'
        '    """\n'
        '\n'
        '    limit = max_records if max_records is not None else MAX_RECORDS\n'
        '\n'
        '    chosen = []\n'
        '    seen = set()\n'
        '\n'
        '    def _try_add(chunk, decision):\n'
        '        text, other_lang = _record_text(\n'
        '            chunk,\n'
        '            language,\n'
        '        )\n'
        '\n'
        '        if not text:\n'
        '            return False\n'
        '\n'
        '        # Prevent duplicate answer text.\n'
        '        key = re.sub(\n'
        '            r"\\s+",\n'
        '            " ",\n'
        '            text,\n'
        '        )\n'
        '\n'
        '        if key in seen:\n'
        '            return False\n'
        '\n'
        '        seen.add(key)\n'
        '\n'
        '        chosen.append(\n'
        '            (\n'
        '                chunk,\n'
        '                decision,\n'
        '                text,\n'
        '                other_lang,\n'
        '            )\n'
        '        )\n'
        '\n'
        '        return True\n'
        '\n'
        '    # Compound-intent queries: try to secure one record per\n'
        '    # requested topic set first, so neither half of a "fee AND\n'
        '    # collection"-style question gets starved by the other.\n'
        '    if ensure_topics:\n'
        '        for topic_set in ensure_topics:\n'
        '            if len(chosen) >= limit:\n'
        '                break\n'
        '            for chunk, decision in evidence_chunks:\n'
        '                if chunk.get("topic") in topic_set:\n'
        '                    if _try_add(chunk, decision):\n'
        '                        break\n'
        '\n'
        '    for chunk, decision in evidence_chunks:\n'
        '\n'
        '        if len(chosen) >= limit:\n'
        '            break\n'
        '\n'
        '        _try_add(chunk, decision)\n'
        '\n'
        '    return chosen',
        "H/I: _select max_records + ensure_topics",
    )

    # --- Edit J: call site -- pass extra_intents into _prefer_intent --
    direct = apply_edit(
        direct,
        '    preferred_chunks = _prefer_intent(\n'
        '        evidence_chunks,\n'
        '        query_analysis.intent,\n'
        '        raw_query=query_analysis.raw_query,\n'
        '        language=language,\n'
        '        correction_entity=getattr(\n'
        '            query_analysis,\n'
        '            "correction_entity",\n'
        '            None,\n'
        '        ),\n'
        '    )',
        '    preferred_chunks = _prefer_intent(\n'
        '        evidence_chunks,\n'
        '        query_analysis.intent,\n'
        '        raw_query=query_analysis.raw_query,\n'
        '        language=language,\n'
        '        correction_entity=getattr(\n'
        '            query_analysis,\n'
        '            "correction_entity",\n'
        '            None,\n'
        '        ),\n'
        '        extra_intents=getattr(\n'
        '            query_analysis,\n'
        '            "compound_intents",\n'
        '            None,\n'
        '        ),\n'
        '    )',
        "J: pass extra_intents at call site",
    )

    # --- Edit K: call site -- pass max_records/ensure_topics into _select --
    direct = apply_edit(
        direct,
        '    # ---------------------------------------------------------------\n'
        '    # 4. Select only the best record\n'
        '    # ---------------------------------------------------------------\n'
        '\n'
        '    chosen = _select(\n'
        '        preferred_chunks,\n'
        '        language,\n'
        '    )',
        '    # ---------------------------------------------------------------\n'
        '    # 4. Select only the best record (or one per matched intent,\n'
        '    # for compound-intent queries -- see compound_intents above)\n'
        '    # ---------------------------------------------------------------\n'
        '\n'
        '    _compound_intents = getattr(\n'
        '        query_analysis,\n'
        '        "compound_intents",\n'
        '        None,\n'
        '    )\n'
        '\n'
        '    chosen = _select(\n'
        '        preferred_chunks,\n'
        '        language,\n'
        '        max_records=(2 if _compound_intents else None),\n'
        '        ensure_topics=(\n'
        '            [\n'
        '                _INTENT_TOPICS[i]\n'
        '                for i in _compound_intents\n'
        '                if i in _INTENT_TOPICS\n'
        '            ]\n'
        '            if _compound_intents\n'
        '            else None\n'
        '        ),\n'
        '    )',
        "K: pass max_records/ensure_topics at call site",
    )

    save(DIRECT_PATH, direct)
    print("Patched", DIRECT_PATH, "-- 6 edits applied.")

    print("\nAll edits applied successfully. Backups saved as:")
    print(" ", QU_PATH + ".backup_before_compound_intent_fix.py")
    print(" ", DIRECT_PATH + ".backup_before_compound_intent_fix.py")


if __name__ == "__main__":
    main()