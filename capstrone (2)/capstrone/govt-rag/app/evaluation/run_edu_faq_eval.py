# -*- coding: utf-8 -*-
"""Evaluation report for the Education Certificate FAQ matcher.

    python -m app.evaluation.run_edu_faq_eval            # matcher only (char n-gram semantic layer)
    python -m app.evaluation.run_edu_faq_eval --pipeline # also run every query through app.pipeline.run

Counts are printed exactly as measured; nothing is adjusted.
"""
import argparse
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from app.retrieval import edu_faq  # noqa: E402
from app.retrieval.query_understanding import analyze_query  # noqa: E402
from tests.edu_faq_eval_set import (  # noqa: E402
    AMBIGUOUS, CONFUSABLE, DUPLICATES, MIXED, MULTI, NEGATIVE_OTHER, NO_EDU_CONTEXT, PARAPHRASES, TYPOS,
)

ANSWER = ("answer", "multi", "partial")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pipeline", action="store_true")
    args = ap.parse_args()
    m = edu_faq.get_matcher()
    canon = lambda i: m.duplicate_of.get(i, i)

    def ask(q):
        qa = analyze_query(q)
        return edu_faq.respond(q, qa.likely_services, qa.language)

    # 1. canonical questions
    canon_ok = Counter()
    canon_n = Counter()
    canon_fail = []
    for fid, f in m.faqs.items():
        for lang in ("en", "bn"):
            if lang == "bn" and not f["question_bn_same_meaning"]:
                continue
            q = f["question_" + lang]
            if q in NO_EDU_CONTEXT:
                continue
            r = ask(q)
            canon_n[lang] += 1
            ok = r is not None and r["kind"] == "answer" and canon(r["faq_ids"][0]) == canon(fid) and r["language"] == lang
            canon_ok[lang] += ok
            if not ok:
                canon_fail.append((fid, lang, q, r and (r["kind"], r["faq_ids"], r["language"])))
    print("== canonical bank questions (no-education-context ones excluded) ==")
    for lang in ("en", "bn"):
        print(f"  {lang}: {canon_ok[lang]}/{canon_n[lang]}")
    for x in canon_fail:
        print("   FAIL", x)

    # 2. new phrasings
    stats = {t: Counter() for t in ("en", "bn", "bl")}
    wrong, missed = [], []
    for fid, cases in PARAPHRASES.items():
        for tag, q in cases:
            r = ask(q)
            s = stats[tag]
            s["n"] += 1
            exp_lang = "en" if tag == "en" else "bn"
            if r is not None and r["kind"] in ANSWER:
                if canon(r["faq_ids"][0]) == canon(fid):
                    s["correct"] += 1
                    s["lang_ok"] += r["language"] == exp_lang
                else:
                    s["wrong"] += 1
                    wrong.append((fid, tag, q, r["kind"], r["faq_ids"]))
            else:
                s["not_answered"] += 1
                missed.append((fid, tag, q, r and r["kind"], r and r["faq_ids"]))
    print("\n== new phrasings (not stored in the dataset) ==")
    tot = Counter()
    for tag, s in stats.items():
        tot.update(s)
        print(f"  {tag:2}: {s['correct']}/{s['n']} correct, {s['wrong']} wrong, {s['not_answered']} not answered (clarify / fallback); "
              f"reply language right {s['lang_ok']}/{s['correct']}")
    print(f"  all: {tot['correct']}/{tot['n']} correct ({100 * tot['correct'] / tot['n']:.1f}%), {tot['wrong']} wrong")
    for x in wrong:
        print("   WRONG", x)
    for x in missed:
        print("   not answered", x)

    def block(title, items, check):
        ok = 0
        bad = []
        for item in items:
            good, detail = check(item)
            ok += good
            if not good:
                bad.append(detail)
        print(f"\n== {title}: {ok}/{len(items)} ==")
        for b in bad:
            print("   FAIL", b)

    def exact(item):
        q, exp = item
        r = ask(q)
        return (r is not None and r["kind"] == "answer" and canon(r["faq_ids"][0]) == canon(exp)), (q, exp, r and (r["kind"], r["faq_ids"]))

    block("mixed Bangla-English (answer + Bangla reply)", MIXED,
          lambda it: (lambda r: ((r is not None and r["kind"] == "answer" and r["faq_ids"][0] == it[1] and r["language"] == "bn"),
                                 (it, r and (r["kind"], r["faq_ids"], r["language"]))))(ask(it[0])))
    block("typos", TYPOS, exact)
    block("look-alike questions", CONFUSABLE, exact)
    block("multi-intent", MULTI, lambda it: (lambda r: ((r is not None and r["kind"] == "multi" and r["faq_ids"] == it[1]),
                                                        (it, r and (r["kind"], r["faq_ids"]))))(ask(it[0])))
    block("ambiguous -> no confident answer", AMBIGUOUS,
          lambda q: (lambda r: (r is None or r["kind"] not in ANSWER, (q, r and (r["kind"], r["faq_ids"]))))(ask(q)))
    block("other services / unrelated -> no Education answer", NEGATIVE_OTHER,
          lambda q: (lambda r: (r is None or r["kind"] not in ANSWER, (q, r and (r["kind"], r["faq_ids"]))))(ask(q)))

    if args.pipeline:
        from app.pipeline import build_context, run
        ctx = build_context(use_settings=False)
        n = ok = 0
        bad = []
        for fid, cases in PARAPHRASES.items():
            for tag, q in cases:
                n += 1
                r = run(q, ctx)
                e = r.get("edu_faq")
                good = bool(e) and e["kind"] in ANSWER and canon(e["faq_ids"][0]) == canon(fid) \
                    and r["answer_language"] == ("en" if tag == "en" else "bn")
                ok += good
                if not good:
                    who = next((k for k in ("edu_faq", "nid_faq", "dl_faq", "gd_faq") if k in r), "knowledge base")
                    bad.append((fid, tag, q, who, r.get(who, {}).get("faq_ids") if who != "knowledge base" else None))
        print(f"\n== new phrasings through app.pipeline.run: {ok}/{n} ==")
        for b in bad:
            print("   ", b)
        neg_bad = [q for q in NEGATIVE_OTHER + NO_EDU_CONTEXT if "edu_faq" in run(q, ctx)]
        print(f"== other-service queries answered by Education in the pipeline: {len(neg_bad)} == {neg_bad}")


if __name__ == "__main__":
    main()
