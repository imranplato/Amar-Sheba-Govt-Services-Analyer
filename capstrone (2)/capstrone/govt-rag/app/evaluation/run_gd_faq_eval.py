# -*- coding: utf-8 -*-
"""Evaluate the Online GD FAQ intent matcher (app/retrieval/gd_faq.py).

    python -m app.evaluation.run_gd_faq_eval                # char n-gram semantic layer (offline)
    python -m app.evaluation.run_gd_faq_eval --embedding    # real bge-m3 semantic layer
    python -m app.evaluation.run_gd_faq_eval --blind --show-errors

Outcomes as in run_dl_faq_eval.py: correct / wrong (answered with a different
FAQ -- the dangerous case) / clarified (clarification lists the right FAQ) /
unmatched (menu, other clarification, not handled).
"""
import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from app.evaluation.run_dl_faq_eval import ANSWER_KINDS, TAG_NAMES, outcome, pct, run_query  # noqa: E402
from app.retrieval import gd_faq  # noqa: E402
from app.retrieval.gd_faq import GdFaqMatcher  # noqa: E402
from app.retrieval.query_understanding import analyze_query  # noqa: E402
from tests.gd_faq_eval_set import (  # noqa: E402
    AMBIGUOUS, CONFUSABLE, EMERGENCY, MULTI, NEGATIVE_OTHER, NO_GD_CONTEXT, PARAPHRASES,
)


def evaluate(m):
    by_tag, errors = defaultdict(Counter), []
    no_ctx = set(NO_GD_CONTEXT)
    for fid, f in m.faqs.items():
        cases = [("orig_en", f["question_en"]), ("orig_bn", f["question_bn"])] + PARAPHRASES.get(fid, [])
        for tag, q in cases:
            if q in no_ctx:
                continue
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
    for q, exp in EMERGENCY:
        qa = analyze_query(q)
        r = gd_faq.respond(q, qa.likely_services, qa.language)
        guided = r is not None and ("999" in r["answer"] or "৯৯৯" in r["answer"])
        right = exp is None or (r is not None and r["faq_ids"][:1] == [exp])
        ok = guided and right
        other["emergency_ok" if ok else "emergency_missed"] += 1
        if not ok:
            errors.append(("emergency", exp, "missed", r and r["kind"], r and r["faq_ids"], q, r and r["reason"]))
    for q in NO_GD_CONTEXT:
        res = run_query(m, q)
        ok = res.kind is None
        other["no_context_left_alone" if ok else "no_context_claimed"] += 1
        if not ok:
            errors.append(("no_gd_context", None, "claimed", res.kind, res.faq_ids, q, res.reason))
    for q in NEGATIVE_OTHER:
        res = run_query(m, q)
        fp = res.kind in ANSWER_KINDS
        other["negative_false_positive" if fp else "negative_ok"] += 1
        if fp:
            errors.append(("negative", None, "false_positive", res.kind, res.faq_ids, q, res.reason))
    return by_tag, conf, multi, other, errors


def report(mode, by_tag, conf, multi, other, errors, show_errors):
    print(f"\n=== Online GD FAQ matcher evaluation (semantic layer: {mode}) ===")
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
    print(f"ambiguous queries:   {other['ambiguous_ok']}/{len(AMBIGUOUS)} got a clarification/menu")
    print(f"emergencies:         {other['emergency_ok']}/{len(EMERGENCY)} carried the 999 guidance")
    print(f"no-GD-context bank questions: {other['no_context_left_alone']}/{len(NO_GD_CONTEXT)} left to the pipeline")
    print(f"false positives:     {other['negative_false_positive']}/{len(NEGATIVE_OTHER)} other-service queries answered")
    if show_errors:
        print("\n--- non-correct cases ---")
        for e in errors:
            print(e)
    return {"mode": mode, "by_tag": {k: dict(v) for k, v in by_tag.items()}, "total": dict(total),
            "confusable": dict(conf), "multi": dict(multi), "other": dict(other), "n_errors": len(errors)}


def evaluate_blind(m, show_errors):
    from tests.gd_faq_blind_set import BLIND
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
    ap.add_argument("--embedding", action="store_true")
    ap.add_argument("--blind", action="store_true")
    ap.add_argument("--show-errors", action="store_true")
    ap.add_argument("--json")
    args = ap.parse_args()
    m = GdFaqMatcher()
    if args.embedding:
        from app.config import settings
        from app.embeddings.embedder import get_embedder
        m.attach_embedder(get_embedder("sentence_transformers", model_name=settings.embedding_model))
        gd_faq.get_matcher().attach_embedder(m._emb.embedder)
    summary = report(m.semantic_mode, *evaluate(m), show_errors=args.show_errors)
    if args.blind:
        summary["blind"] = evaluate_blind(m, args.show_errors)
    if args.json:
        Path(args.json).write_text(json.dumps(summary, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
