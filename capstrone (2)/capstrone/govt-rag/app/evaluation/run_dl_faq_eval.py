# -*- coding: utf-8 -*-
"""Evaluate the driving-license FAQ intent matcher (app/retrieval/dl_faq.py).

    python -m app.evaluation.run_dl_faq_eval                 # char n-gram semantic layer (offline)
    python -m app.evaluation.run_dl_faq_eval --embedding     # real bge-m3 semantic layer
    python -m app.evaluation.run_dl_faq_eval --blind         # also run the untuned blind set
    python -m app.evaluation.run_dl_faq_eval --show-errors

Outcome per positive query:
  correct     answered (alone, or first part of a partial/multi answer) with the expected FAQ
  wrong       answered with a DIFFERENT FAQ                   <- the dangerous case
  clarified   asked a clarification question that lists the expected FAQ (safe, costs a turn)
  unmatched   anything else (menu, clarification without it, not handled)
"""
import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from app.retrieval.dl_faq import DlFaqMatcher  # noqa: E402
from app.retrieval.query_understanding import analyze_query  # noqa: E402
from tests.dl_faq_eval_set import (  # noqa: E402
    AMBIGUOUS, CONFUSABLE, MULTI, NEGATIVE_DL_OUT_OF_SCOPE, NEGATIVE_NON_DL, NO_DL_CONTEXT, PARAPHRASES,
)

ANSWER_KINDS = ("answer", "partial", "multi")
TAG_NAMES = {"orig_en": "original English", "orig_bn": "original Bangla", "en": "English paraphrase",
             "bn": "Bangla paraphrase", "bl": "Banglish", "inf": "informal / short", "typo": "spelling mistakes"}


def run_query(m, q):
    qa = analyze_query(q)
    return m.match(q, qa.likely_services, qa.language)


def outcome(res, expected):
    if res.kind in ANSWER_KINDS:
        return "correct" if res.faq_ids and res.faq_ids[0] == expected else "wrong"
    if res.kind == "clarify" and expected in res.faq_ids:
        return "clarified"
    return "unmatched"


def pct(a, b):
    return f"{100.0 * a / b:5.1f}%" if b else "  n/a"


def evaluate(m):
    by_tag, errors = defaultdict(Counter), []
    no_ctx = {q for q in NO_DL_CONTEXT}
    for fid, f in m.faqs.items():
        cases = [("orig_en", f["question_en"]), ("orig_bn", f["question_bn"])] + PARAPHRASES.get(fid, [])
        for tag, q in cases:
            if q in no_ctx:
                continue   # scored separately below
            res = run_query(m, q)
            o = outcome(res, fid)
            by_tag[tag][o] += 1
            if o != "correct":
                errors.append((tag, fid, o, res.kind, res.faq_ids, q, res.reason))
    conf = Counter()
    for q, exp in CONFUSABLE:
        res = run_query(m, q)
        o = outcome(res, exp)
        conf[o] += 1
        if o != "correct":
            errors.append(("confusable", exp, o, res.kind, res.faq_ids, q, res.reason))
    multi = Counter()
    for q, exp in MULTI:
        res = run_query(m, q)
        ok = res.kind == "multi" and res.faq_ids == exp
        multi["correct" if ok else "wrong"] += 1
        if not ok:
            errors.append(("multi", exp, "wrong", res.kind, res.faq_ids, q, res.reason))
    other = Counter()
    for q in AMBIGUOUS:
        res = run_query(m, q)
        ok = res.kind in ("clarify", "menu")
        other["ambiguous_ok" if ok else "ambiguous_answered"] += 1
        if not ok:
            errors.append(("ambiguous", None, "answered", res.kind, res.faq_ids, q, res.reason))
    for q in NO_DL_CONTEXT:
        res = run_query(m, q)
        ok = res.kind is None
        other["no_context_left_alone" if ok else "no_context_claimed"] += 1
        if not ok:
            errors.append(("no_dl_context", None, "claimed", res.kind, res.faq_ids, q, res.reason))
    for group, qs in (("non_dl", NEGATIVE_NON_DL), ("dl_out_of_scope", NEGATIVE_DL_OUT_OF_SCOPE)):
        for q in qs:
            res = run_query(m, q)
            fp = res.kind in ANSWER_KINDS
            other[f"{group}_false_positive" if fp else f"{group}_ok"] += 1
            if fp:
                errors.append((f"negative:{group}", None, "false_positive", res.kind, res.faq_ids, q, res.reason))
    return by_tag, conf, multi, other, errors


def report(mode, by_tag, conf, multi, other, errors, show_errors):
    print(f"\n=== Driving-license FAQ matcher evaluation (semantic layer: {mode}) ===")
    print(f"{'group':22s} {'n':>4s} {'correct':>8s} {'wrong':>8s} {'clarify':>8s} {'unmatch':>8s}")
    total = Counter()
    for tag, name in TAG_NAMES.items():
        c = by_tag[tag]
        n = sum(c.values())
        total += c
        print(f"{name:22s} {n:4d} {pct(c['correct'], n):>8s} {pct(c['wrong'], n):>8s} "
              f"{pct(c['clarified'], n):>8s} {pct(c['unmatched'], n):>8s}")
    n = sum(total.values())
    print(f"{'ALL positive queries':22s} {n:4d} {pct(total['correct'], n):>8s} {pct(total['wrong'], n):>8s} "
          f"{pct(total['clarified'], n):>8s} {pct(total['unmatched'], n):>8s}")
    print(f"   (counts: correct {total['correct']}, wrong {total['wrong']}, clarified {total['clarified']}, "
          f"unmatched {total['unmatched']})")
    nc = sum(conf.values())
    print(f"\nlookalike questions: {conf['correct']}/{nc} correct, {conf['wrong']} wrong, "
          f"{conf['clarified']} clarified, {conf['unmatched']} unmatched")
    print(f"multi-intent:        {multi['correct']}/{sum(multi.values())} exactly right")
    print(f"ambiguous queries:   {other['ambiguous_ok']}/{len(AMBIGUOUS)} got a clarification/menu "
          f"({other['ambiguous_answered']} answered)")
    print(f"no-DL-context bank questions (Q37-39 wording): {other['no_context_left_alone']}/{len(NO_DL_CONTEXT)} left to the pipeline")
    print(f"false positives:     other services {other['non_dl_false_positive']}/{len(NEGATIVE_NON_DL)}; "
          f"out-of-scope DL {other['dl_out_of_scope_false_positive']}/{len(NEGATIVE_DL_OUT_OF_SCOPE)}")
    if show_errors:
        print("\n--- non-correct cases ---")
        for e in errors:
            print(e)
    return {"mode": mode, "by_tag": {k: dict(v) for k, v in by_tag.items()}, "total": dict(total),
            "confusable": dict(conf), "multi": dict(multi), "other": dict(other), "n_errors": len(errors)}


def evaluate_blind(m, show_errors):
    from tests.dl_faq_blind_set import BLIND
    by_lang, errors = defaultdict(Counter), []
    for lang, q, fid in BLIND:
        res = run_query(m, q)
        o = outcome(res, fid)
        by_lang[lang][o] += 1
        if o != "correct":
            errors.append((lang, fid, o, res.kind, res.faq_ids, q, res.reason))
    print(f"\n=== BLIND set (semantic layer: {m.semantic_mode}) ===")
    total = Counter()
    for lang, name in (("en", "English"), ("bn", "Bangla"), ("bl", "Banglish"), ("mixed", "mixed")):
        c = by_lang[lang]
        n = sum(c.values())
        total += c
        print(f"{name:10s} {n:4d}  correct {pct(c['correct'], n)}  wrong {pct(c['wrong'], n)}  "
              f"clarify {pct(c['clarified'], n)}  unmatched {pct(c['unmatched'], n)}")
    n = sum(total.values())
    print(f"{'ALL':10s} {n:4d}  correct {pct(total['correct'], n)}  wrong {pct(total['wrong'], n)}  "
          f"clarify {pct(total['clarified'], n)}  unmatched {pct(total['unmatched'], n)}")
    if show_errors:
        print("\n--- blind non-correct cases ---")
        for e in errors:
            print(e)
    return {k: dict(v) for k, v in by_lang.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--embedding", action="store_true", help="use the real bge-m3 embedder for the semantic layer")
    ap.add_argument("--blind", action="store_true", help="also evaluate the untuned blind set")
    ap.add_argument("--show-errors", action="store_true")
    ap.add_argument("--json", help="write the summary to this path")
    args = ap.parse_args()
    m = DlFaqMatcher()
    if args.embedding:
        from app.config import settings
        from app.embeddings.embedder import get_embedder
        m.attach_embedder(get_embedder("sentence_transformers", model_name=settings.embedding_model))
    summary = report(m.semantic_mode, *evaluate(m), show_errors=args.show_errors)
    if args.blind:
        summary["blind"] = evaluate_blind(m, args.show_errors)
    if args.json:
        Path(args.json).write_text(json.dumps(summary, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
